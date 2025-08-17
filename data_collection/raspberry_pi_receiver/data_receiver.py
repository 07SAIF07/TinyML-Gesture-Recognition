"""
ESP32 Gesture Data Receiver
Receives ultrasonic sensor data from ESP32 and saves to CSV files
"""
import serial
import json
import pandas as pd
from datetime import datetime
from pathlib import Path

class DataReceiver:
    def __init__(self, port='COM3', output_dir='dataset'):
        self.port = port
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
        self.data = []  # Store collected samples
        
    def connect(self):
        """Connect to ESP32 via serial port"""
        try:
            self.serial_conn = serial.Serial(self.port, 115200, timeout=1)
            print(f"Connected to {self.port}")
            return True
        except:
            print(f"Failed to connect to {self.port}")
            return False
    
    def collect_data(self):
        """Main data collection loop"""
        print("Collecting data... Press Ctrl+C to stop")
        
        try:
            while True:
                if self.serial_conn.in_waiting > 0:
                    line = self.serial_conn.readline().decode('utf-8').strip()
                    
                    # Parse JSON data from ESP32
                    if line.startswith('{'):
                        try:
                            data = json.loads(line)
                            if 'gesture' in data and 'samples' in data:
                                self.process_gesture(data)
                        except:
                            pass
                    else:
                        # Print debug messages from ESP32
                        print(f"ESP32: {line}")
                        
        except KeyboardInterrupt:
            self.save_data()
    
    def process_gesture(self, data):
        """Process received gesture data"""
        gesture_names = ['wave', 'swipe_up', 'swipe_down', 'none']
        gesture_id = data['gesture']
        samples = data['samples']
        
        # Create record with gesture info and samples
        record = {
            'gesture_id': gesture_id,
            'gesture_name': gesture_names[gesture_id],
        }
        
        # Add individual sample columns
        for i, sample in enumerate(samples):
            record[f'sample_{i:02d}'] = sample
            
        self.data.append(record)
        
        print(f"Collected {gesture_names[gesture_id]} gesture ({len(self.data)} total)")
    
    def save_data(self):
        """Save collected data to CSV file"""
        if self.data:
            df = pd.DataFrame(self.data)
            filename = f"gesture_data_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
            filepath = self.output_dir / filename
            df.to_csv(filepath, index=False)
            print(f"Saved {len(df)} samples to {filepath}")

def main():
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument('--port', default='COM3', help='Serial port')
    parser.add_argument('--output', default='dataset', help='Output directory')
    args = parser.parse_args()
    
    receiver = DataReceiver(args.port, args.output)
    
    if receiver.connect():
        receiver.collect_data()
    else:
        print("Connection failed")

if __name__ == "__main__":
    main()
