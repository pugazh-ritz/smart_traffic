"""
Signal Node with Vehicle Detection
For Laptop 1 (Signal A) - Use camera/video for real vehicle detection
"""

import socketio
import time
import cv2
import numpy as np
import os
from pathlib import Path

# Configuration
ADMIN_URL = os.getenv('ADMIN_URL', 'http://localhost:5000')
SIGNAL_ID = os.getenv('SIGNAL_ID', 'A')
VIDEO_SOURCE_RAW = os.getenv('VIDEO_SOURCE', '0')
VIDEO_SOURCE = int(VIDEO_SOURCE_RAW) if VIDEO_SOURCE_RAW.isdigit() else VIDEO_SOURCE_RAW
SHOW_PREVIEW = os.getenv('SHOW_PREVIEW', 'false').lower() == 'true'
LOW_TO_MEDIUM_THRESHOLD = int(os.getenv('LOW_TO_MEDIUM_THRESHOLD', '10'))
MEDIUM_TO_HIGH_THRESHOLD = int(os.getenv('MEDIUM_TO_HIGH_THRESHOLD', '15'))
FRAMES_PER_CYCLE = int(os.getenv('FRAMES_PER_CYCLE', '8'))
PARSED_FRAME_OUTPUT_DIR = os.getenv('PARSED_FRAME_OUTPUT_DIR', '')
PARSED_FRAME_SAVE_EVERY_N = int(os.getenv('PARSED_FRAME_SAVE_EVERY_N', '1'))
ACCELERATION_MODE = os.getenv('ACCELERATION_MODE', 'auto').lower()  # auto | cuda | opencl | cpu
A_AUTO_GREEN_AFTER_SEC = int(os.getenv('A_AUTO_GREEN_AFTER_SEC', '30'))
A_GREEN_HOLD_SEC = int(os.getenv('A_GREEN_HOLD_SEC', '12'))

sio = socketio.Client()
current_state = 'RED'
b_green_at_ms = None
a_green_at_ms = None
a_return_to_red_at_ms = None
current_mode = 'ADAPTIVE'
first_green_wave_release_done = False

class VehicleDetector:
    """Simple vehicle detection using background subtraction"""

    def __init__(self, video_source):
        self.video_source = video_source
        self.is_file_source = isinstance(video_source, str)
        self.fail_count = 0
        self.cap = self._open_capture()
        self.bg_subtractor = cv2.createBackgroundSubtractorMOG2(
            history=300,
            varThreshold=32,
            detectShadows=True
        )
        self.kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
        self.warmup_frames = 10
        self.frame_index = 0
        self.latest_annotated_frame = None
        self.save_counter = 0
        self.acceleration_mode = 'cpu'
        self.cuda_enabled = False
        self.opencl_enabled = False
        self.cuda_bg_subtractor = None
        self.cuda_close_filter = None
        self.cuda_open_filter = None
        self._configure_acceleration()
        self.parsed_frame_path = None
        if PARSED_FRAME_OUTPUT_DIR:
            output_dir = Path(PARSED_FRAME_OUTPUT_DIR)
            output_dir.mkdir(parents=True, exist_ok=True)
            self.parsed_frame_path = output_dir / f'{SIGNAL_ID}.jpg'

    def _open_capture(self):
        """Open camera/video with robust backend fallback."""
        def _set_hw_accel(cap_obj):
            try:
                if hasattr(cv2, 'CAP_PROP_HW_ACCELERATION') and hasattr(cv2, 'VIDEO_ACCELERATION_ANY'):
                    cap_obj.set(cv2.CAP_PROP_HW_ACCELERATION, cv2.VIDEO_ACCELERATION_ANY)
            except Exception:
                pass

        if self.is_file_source:
            # Prefer FFMPEG for file decoding on Windows (MSMF often fails on some codecs).
            cap = cv2.VideoCapture(self.video_source, cv2.CAP_FFMPEG)
            if cap.isOpened():
                _set_hw_accel(cap)
                return cap
            cap = cv2.VideoCapture(self.video_source)
            if cap.isOpened():
                _set_hw_accel(cap)
                return cap
            raise RuntimeError(f'Unable to open video file: {self.video_source}')

        # Webcam mode fallback.
        cap = cv2.VideoCapture(self.video_source, cv2.CAP_DSHOW)
        if cap.isOpened():
            _set_hw_accel(cap)
            return cap
        cap = cv2.VideoCapture(self.video_source)
        if cap.isOpened():
            _set_hw_accel(cap)
            return cap
        raise RuntimeError(f'Unable to open camera source: {self.video_source}')

    def _configure_acceleration(self):
        """Enable best available acceleration path."""
        requested = ACCELERATION_MODE

        def try_cuda():
            if not hasattr(cv2, 'cuda'):
                return False
            try:
                device_count = cv2.cuda.getCudaEnabledDeviceCount()
                if device_count < 1:
                    return False
                cv2.cuda.setDevice(0)
                self.cuda_bg_subtractor = cv2.cuda.createBackgroundSubtractorMOG2(
                    history=300,
                    varThreshold=32,
                    detectShadows=True
                )
                self.cuda_close_filter = cv2.cuda.createMorphologyFilter(
                    cv2.MORPH_CLOSE, cv2.CV_8UC1, self.kernel
                )
                self.cuda_open_filter = cv2.cuda.createMorphologyFilter(
                    cv2.MORPH_OPEN, cv2.CV_8UC1, self.kernel
                )
                self.cuda_enabled = True
                self.acceleration_mode = 'cuda'
                return True
            except Exception:
                self.cuda_enabled = False
                self.cuda_bg_subtractor = None
                self.cuda_close_filter = None
                self.cuda_open_filter = None
                return False

        def try_opencl():
            try:
                if not hasattr(cv2, 'ocl'):
                    return False
                if not cv2.ocl.haveOpenCL():
                    return False
                cv2.ocl.setUseOpenCL(True)
                if not cv2.ocl.useOpenCL():
                    return False
                self.opencl_enabled = True
                self.acceleration_mode = 'opencl'
                return True
            except Exception:
                self.opencl_enabled = False
                return False

        if requested == 'cuda':
            if not try_cuda():
                self.acceleration_mode = 'cpu'
        elif requested == 'opencl':
            if not try_opencl():
                self.acceleration_mode = 'cpu'
        elif requested == 'cpu':
            self.acceleration_mode = 'cpu'
        else:
            if not try_cuda():
                if not try_opencl():
                    self.acceleration_mode = 'cpu'

        print(f'[Signal {SIGNAL_ID}] Acceleration mode: {self.acceleration_mode.upper()}')

    def _process_frame_cpu(self, frame):
        fg_mask = self.bg_subtractor.apply(frame)
        _, fg_mask = cv2.threshold(fg_mask, 250, 255, cv2.THRESH_BINARY)
        fg_mask = cv2.morphologyEx(fg_mask, cv2.MORPH_CLOSE, self.kernel)
        fg_mask = cv2.morphologyEx(fg_mask, cv2.MORPH_OPEN, self.kernel)
        return fg_mask

    def _process_frame_opencl(self, frame):
        uframe = cv2.UMat(frame)
        fg_mask = self.bg_subtractor.apply(uframe)
        _, fg_mask = cv2.threshold(fg_mask, 250, 255, cv2.THRESH_BINARY)
        fg_mask = cv2.morphologyEx(fg_mask, cv2.MORPH_CLOSE, self.kernel)
        fg_mask = cv2.morphologyEx(fg_mask, cv2.MORPH_OPEN, self.kernel)
        return fg_mask.get()

    def _process_frame_cuda(self, frame):
        gpu_frame = cv2.cuda_GpuMat()
        gpu_frame.upload(frame)
        gpu_mask = self.cuda_bg_subtractor.apply(gpu_frame)
        _, gpu_mask = cv2.cuda.threshold(gpu_mask, 250, 255, cv2.THRESH_BINARY)
        gpu_mask = self.cuda_close_filter.apply(gpu_mask)
        gpu_mask = self.cuda_open_filter.apply(gpu_mask)
        return gpu_mask.download()

    def _recover_capture(self):
        """Attempt to recover the capture pipeline after repeated frame failures."""
        try:
            self.cap.release()
        except Exception:
            pass
        time.sleep(0.2)
        self.cap = self._open_capture()
        self.fail_count = 0

    def detect_vehicles(self):
        """Count vehicles using a short frame burst and return peak count."""
        peak_vehicle_count = 0
        preview_frame = None

        for _ in range(max(1, FRAMES_PER_CYCLE)):
            ret, frame = self.cap.read()
            if not ret:
                self.fail_count += 1

                if self.is_file_source:
                    self.cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
                    ret, frame = self.cap.read()
                    if ret:
                        self.fail_count = 0
                    elif self.fail_count >= 3:
                        print(f'[Signal {SIGNAL_ID}] Frame grab failed repeatedly. Reopening video source...')
                        self._recover_capture()
                        continue
                    else:
                        continue
                elif self.fail_count >= 3:
                    print(f'[Signal {SIGNAL_ID}] Camera frame grab failed repeatedly. Reopening camera source...')
                    self._recover_capture()
                    continue
                else:
                    continue

            if frame is None:
                continue

            self.fail_count = 0
            self.frame_index += 1

            # Resize for faster processing
            frame = cv2.resize(frame, (640, 480))

            # Foreground extraction with selected acceleration path.
            if self.acceleration_mode == 'cuda' and self.cuda_enabled:
                try:
                    fg_mask = self._process_frame_cuda(frame)
                except Exception:
                    # If CUDA fails at runtime, degrade gracefully.
                    self.acceleration_mode = 'cpu'
                    self.cuda_enabled = False
                    print(f'[Signal {SIGNAL_ID}] CUDA path failed, falling back to CPU.')
                    fg_mask = self._process_frame_cpu(frame)
            elif self.acceleration_mode == 'opencl' and self.opencl_enabled:
                try:
                    fg_mask = self._process_frame_opencl(frame)
                except Exception:
                    self.acceleration_mode = 'cpu'
                    self.opencl_enabled = False
                    print(f'[Signal {SIGNAL_ID}] OpenCL path failed, falling back to CPU.')
                    fg_mask = self._process_frame_cpu(frame)
            else:
                fg_mask = self._process_frame_cpu(frame)

            # Find contours (vehicles)
            contours, _ = cv2.findContours(
                fg_mask,
                cv2.RETR_EXTERNAL,
                cv2.CHAIN_APPROX_SIMPLE
            )

            vehicle_count = 0
            for contour in contours:
                area = cv2.contourArea(contour)
                if 150 < area < 120000:
                    vehicle_count += 1
                    x, y, w, h = cv2.boundingRect(contour)
                    cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 255, 0), 2)

            if vehicle_count > peak_vehicle_count:
                peak_vehicle_count = vehicle_count
                preview_frame = frame

        if preview_frame is not None:
            self.latest_annotated_frame = preview_frame.copy()

        if SHOW_PREVIEW and preview_frame is not None:
            cv2.putText(preview_frame, f'Vehicles: {peak_vehicle_count}', (10, 30),
                        cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
            cv2.imshow(f'Signal {SIGNAL_ID} - Detection', preview_frame)
            cv2.waitKey(1)

        if self.frame_index <= self.warmup_frames:
            return 0

        return peak_vehicle_count

    def save_parsed_frame(self, vehicle_count, density):
        """Persist latest annotated frame for web preview."""
        if self.parsed_frame_path is None or self.latest_annotated_frame is None:
            return

        self.save_counter += 1
        if self.save_counter % max(1, PARSED_FRAME_SAVE_EVERY_N) != 0:
            return

        frame = self.latest_annotated_frame.copy()
        cv2.putText(frame, f'Signal {SIGNAL_ID}', (10, 28),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.9, (255, 255, 255), 2)
        cv2.putText(frame, f'Vehicles: {vehicle_count}', (10, 58),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 255, 0), 2)
        cv2.putText(frame, f'Density: {density}', (10, 88),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 200, 255), 2)
        cv2.putText(frame, time.strftime('%H:%M:%S'), (10, 118),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)

        cv2.imwrite(str(self.parsed_frame_path), frame)
    
    def calculate_density(self, vehicle_count):
        """Calculate traffic density level"""
        if vehicle_count < LOW_TO_MEDIUM_THRESHOLD:
            return 'LOW'
        elif vehicle_count < MEDIUM_TO_HIGH_THRESHOLD:
            return 'MEDIUM'
        else:
            return 'HIGH'
    
    def release(self):
        """Cleanup resources"""
        self.cap.release()
        cv2.destroyAllWindows()

# Socket.IO event handlers
@sio.on('connect')
def on_connect():
    print(f'\n✓ Connected to admin server: {ADMIN_URL}')
    sio.emit('signal:connect', {'signalId': SIGNAL_ID})

@sio.on('connected')
def on_registered(data):
    print(f'✓ Registered as Signal {SIGNAL_ID}')
    print(f'  Message: {data["message"]}')
    print('\nStarting vehicle detection...\n')

@sio.on('mode:update')
def on_mode_update(data):
    global current_state, b_green_at_ms, a_green_at_ms, a_return_to_red_at_ms, current_mode, first_green_wave_release_done
    current_mode = data["mode"]
    print(f'\n[Mode Change] System mode: {current_mode}')
    if current_mode == 'GREEN_WAVE':
        if SIGNAL_ID == 'A':
            if not first_green_wave_release_done:
                # Bootstrap behavior: first GREEN release happens after 30 seconds.
                if a_green_at_ms is None:
                    a_green_at_ms = int(time.time() * 1000) + 30000
                current_state = 'RED'
                remaining = max(0, (a_green_at_ms - int(time.time() * 1000)) // 1000)
                print(f'[Signal {SIGNAL_ID}] First GREEN_WAVE release scheduled in {remaining}s.')
            else:
                current_state = 'GREEN'
                a_green_at_ms = None
                a_return_to_red_at_ms = None
            b_green_at_ms = None
            if first_green_wave_release_done:
                print(f'[Signal {SIGNAL_ID}] GREEN_WAVE active. Releasing traffic now.')
        elif SIGNAL_ID == 'B':
            eta = data.get('coordination', {}).get('etaToJunctionBSeconds') or data.get('offsetSeconds')
            try:
                eta = int(eta)
            except Exception:
                eta = None
            current_state = 'RED'
            if eta and eta > 0:
                b_green_at_ms = int(time.time() * 1000) + (eta * 1000)
                print(f'[Signal {SIGNAL_ID}] Waiting {eta}s to turn GREEN for incoming platoon.')
            else:
                b_green_at_ms = None
    else:
        # In ADAPTIVE/manual, clear pending wave timer and allow local state control.
        b_green_at_ms = None
        # Keep A's independent red->green cycle alive across modes.
        if SIGNAL_ID == 'A':
            if current_state == 'GREEN':
                a_return_to_red_at_ms = int(time.time() * 1000) + (A_GREEN_HOLD_SEC * 1000)
            elif a_green_at_ms is None:
                a_green_at_ms = int(time.time() * 1000) + (A_AUTO_GREEN_AFTER_SEC * 1000)
        current_state = 'RED'

@sio.on('manual:override')
def on_manual_override(data):
    global current_state, b_green_at_ms, a_green_at_ms, a_return_to_red_at_ms, first_green_wave_release_done
    if data['signalId'] == SIGNAL_ID:
        new_state = data.get('state', current_state)
        print(f'\n[Manual Override] Signal {SIGNAL_ID} -> {new_state}')
        current_state = new_state
        if SIGNAL_ID == 'B' and current_state == 'GREEN':
            b_green_at_ms = None
        if SIGNAL_ID == 'A' and current_state == 'GREEN':
            a_green_at_ms = None
            a_return_to_red_at_ms = int(time.time() * 1000) + (A_GREEN_HOLD_SEC * 1000)
            first_green_wave_release_done = True
@sio.on('strategy:change')
def on_strategy_change(data):
    print(f'\n[Strategy Change] {data["strategy"]}')
    print(f'  Reason: {data.get("reason", "N/A")}')
    if 'timings' in data and SIGNAL_ID in data['timings']:
        print(f'  Timings: {data["timings"][SIGNAL_ID]}')

@sio.on('disconnect')
def on_disconnect():
    print('\n✗ Disconnected from admin server')

def main():
    global current_state, b_green_at_ms, a_green_at_ms, a_return_to_red_at_ms, current_mode, first_green_wave_release_done
    print('╔════════════════════════════════════════════════════╗')
    print(f'║     Traffic Signal {SIGNAL_ID} - Vehicle Detection      ║')
    print('╚════════════════════════════════════════════════════╝\n')
    
    try:
        # Initialize detector
        print(f'Initializing camera/video source: {VIDEO_SOURCE}')
        detector = VehicleDetector(VIDEO_SOURCE)
        print(f'✓ Camera initialized\n')
        
        # Connect to admin
        print(f'Connecting to admin server at {ADMIN_URL}...')
        sio.connect(ADMIN_URL)
        
        # Main detection loop
        while True:
            # Ensure A has a running red->green schedule even without new mode updates.
            if SIGNAL_ID == 'A' and current_state == 'RED' and a_green_at_ms is None:
                a_green_at_ms = int(time.time() * 1000) + (A_AUTO_GREEN_AFTER_SEC * 1000)

            # Detect vehicles
            vehicle_count = detector.detect_vehicles()
            density = detector.calculate_density(vehicle_count)
            detector.save_parsed_frame(vehicle_count, density)

            now_ms = int(time.time() * 1000)
            if SIGNAL_ID == 'A' and a_green_at_ms and now_ms >= a_green_at_ms:
                current_state = 'GREEN'
                a_green_at_ms = None
                first_green_wave_release_done = True
                a_return_to_red_at_ms = int(time.time() * 1000) + (A_GREEN_HOLD_SEC * 1000)
                print(f'[Signal {SIGNAL_ID}] Auto schedule hit. Turning GREEN now.')
            if SIGNAL_ID == 'A' and current_state == 'GREEN' and a_return_to_red_at_ms and now_ms >= a_return_to_red_at_ms:
                # In GREEN_WAVE keep A green unless explicitly changed by mode/override.
                if current_mode != 'GREEN_WAVE':
                    current_state = 'RED'
                    a_return_to_red_at_ms = None
                    a_green_at_ms = int(time.time() * 1000) + (A_AUTO_GREEN_AFTER_SEC * 1000)
                    print(f'[Signal {SIGNAL_ID}] Green hold complete. Returning to RED.')
            if SIGNAL_ID == 'B' and b_green_at_ms and now_ms >= b_green_at_ms:
                current_state = 'GREEN'
                b_green_at_ms = None
                print(f'[Signal {SIGNAL_ID}] ETA reached. Turning GREEN now.')

            # Approximate road speed from observed density for ETA estimation.
            if density == 'LOW':
                avg_speed = 46
            elif density == 'MEDIUM':
                avg_speed = 35
            else:
                avg_speed = 24
            
            # Send update to admin
            data = {
                'signalId': SIGNAL_ID,
                'vehicleCount': vehicle_count,
                'density': density,
                'currentState': current_state,
                'avgSpeed': avg_speed,
                'timestamp': now_ms
            }
            
            sio.emit('signal:update', data)
            
            # Console output
            timestamp = time.strftime('%H:%M:%S')
            print(f'[{timestamp}] Signal {SIGNAL_ID} → Vehicles: {vehicle_count} | Density: {density} | State: {current_state} | AvgSpeed: {avg_speed}')
            
            # Update every 3 seconds
            time.sleep(3)
            
    except KeyboardInterrupt:
        print(f'\n\nShutting down Signal {SIGNAL_ID}...')
        
    except Exception as e:
        print(f'\n✗ Error: {e}')
        
    finally:
        detector.release()
        sio.disconnect()
        print(f'Signal {SIGNAL_ID} stopped.')

if __name__ == '__main__':
    main()
