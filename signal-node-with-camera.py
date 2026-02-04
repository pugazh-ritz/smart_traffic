"""
Signal Node with Vehicle Detection
For Laptop 1 (Signal A) - Use camera/video for real vehicle detection
"""

import socketio
import time
import cv2
import numpy as np

# Configuration
ADMIN_URL = 'http://192.168.1.100:5000'  # CHANGE THIS to admin laptop IP
SIGNAL_ID = 'A'  # Change to 'B' for Laptop 2

# Video source: 0 for webcam, or path to video file
VIDEO_SOURCE = 0  # Use webcam
# VIDEO_SOURCE = 'traffic_video.mp4'  # Or use video file

sio = socketio.Client()

class VehicleDetector:
    """Simple vehicle detection using background subtraction"""
    
    def __init__(self, video_source):
        self.cap = cv2.VideoCapture(video_source)
        self.bg_subtractor = cv2.createBackgroundSubtractorMOG2(
            history=500,
            varThreshold=50,
            detectShadows=True
        )
        
    def detect_vehicles(self):
        """Count vehicles in current frame"""
        ret, frame = self.cap.read()
        if not ret:
            # Loop video if using file
            self.cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
            return 0
            
        # Resize for faster processing
        frame = cv2.resize(frame, (640, 480))
        
        # Apply background subtraction
        fg_mask = self.bg_subtractor.apply(frame)
        
        # Remove shadows
        _, fg_mask = cv2.threshold(fg_mask, 250, 255, cv2.THRESH_BINARY)
        
        # Morphological operations to clean up
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
        fg_mask = cv2.morphologyEx(fg_mask, cv2.MORPH_CLOSE, kernel)
        fg_mask = cv2.morphologyEx(fg_mask, cv2.MORPH_OPEN, kernel)
        
        # Find contours (vehicles)
        contours, _ = cv2.findContours(
            fg_mask,
            cv2.RETR_EXTERNAL,
            cv2.CHAIN_APPROX_SIMPLE
        )
        
        # Count vehicles (filter by size)
        vehicle_count = 0
        for contour in contours:
            area = cv2.contourArea(contour)
            if 500 < area < 50000:  # Filter noise and huge objects
                vehicle_count += 1
                
                # Draw bounding box (optional visualization)
                x, y, w, h = cv2.boundingRect(contour)
                cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 255, 0), 2)
        
        # Display frame with detection (optional)
        cv2.putText(frame, f'Vehicles: {vehicle_count}', (10, 30),
                    cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
        cv2.imshow(f'Signal {SIGNAL_ID} - Detection', frame)
        cv2.waitKey(1)
        
        return vehicle_count
    
    def calculate_density(self, vehicle_count):
        """Calculate traffic density level"""
        if vehicle_count < 15:
            return 'LOW'
        elif vehicle_count < 30:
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
    print(f'\n[Mode Change] System mode: {data["mode"]}')

@sio.on('manual:override')
def on_manual_override(data):
    if data['signalId'] == SIGNAL_ID:
        print(f'\n[Manual Override] Signal {SIGNAL_ID} → {data["state"]}')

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
    print('╔════════════════════════════════════════════════════╗')
    print(f'║     Traffic Signal {SIGNAL_ID} - Vehicle Detection      ║')
    print('╚════════════════════════════════════════════════════╝\n')
    
    try:
        # Initialize detector
        print(f'Initializing camera/video source...')
        detector = VehicleDetector(VIDEO_SOURCE)
        print(f'✓ Camera initialized\n')
        
        # Connect to admin
        print(f'Connecting to admin server at {ADMIN_URL}...')
        sio.connect(ADMIN_URL)
        
        # Main detection loop
        while True:
            # Detect vehicles
            vehicle_count = detector.detect_vehicles()
            density = detector.calculate_density(vehicle_count)
            
            # Send update to admin
            data = {
                'signalId': SIGNAL_ID,
                'vehicleCount': vehicle_count,
                'density': density,
                'currentState': 'RED',  # This would come from actual signal hardware
                'timestamp': int(time.time() * 1000)
            }
            
            sio.emit('signal:update', data)
            
            # Console output
            timestamp = time.strftime('%H:%M:%S')
            print(f'[{timestamp}] Signal {SIGNAL_ID} → Vehicles: {vehicle_count} | Density: {density}')
            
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
