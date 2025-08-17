"""
TinyGesture Main - Complete workflow runner
"""

import os
import subprocess
import sys
from pathlib import Path

def collect_data():
    """Start data collection"""
    print("=== Step 1: Data Collection ===")
    port = input("COM port (default COM3): ") or "COM3"
    print(f"Starting data collection on {port}")
    print("Follow ESP32 instructions to collect gesture samples...")
    
    os.chdir("data_collection/raspberry_pi_receiver")
    subprocess.run([sys.executable, "data_receiver.py", "--port", port])
    os.chdir("../..")

def train_model():
    """Train and convert model"""
    print("\n=== Step 2: Model Training ===")
    
    # Check if data exists
    if not Path("data_collection/dataset").exists() or not list(Path("data_collection/dataset").glob("*.csv")):
        print("No training data found")
        return False
    
    print("Training neural network...")
    os.chdir("model_training")
    result1 = subprocess.run([sys.executable, "train_model.py", "--data", "../data_collection/dataset"])
    
    if result1.returncode == 0:
        print("Converting to TensorFlow Lite...")
        result2 = subprocess.run([sys.executable, "model_converter.py", "--model", "models/gesture_model.h5", "--output", "../esp32_inference/gesture_classifier"])
        os.chdir("..")
        
        if result2.returncode == 0:
            print("Model training completed successfully!")
            return True
        else:
            print("Model conversion failed")
            return False
    else:
        print("Training failed")
        os.chdir("..")
        return False

def deploy_esp32():
    """Deploy to ESP32"""
    print("\n=== Step 3: ESP32 Deployment ===")
    
    model_file = Path("esp32_inference/gesture_classifier/gesture_model.h")
    if not model_file.exists():
        print("Model file not found. Training must complete successfully first.")
        return False
    
    print("Model ready for ESP32!")
    print("Next steps:")
    print("1. Open Arduino IDE")
    print("2. Install TensorFlowLite_ESP32 library")
    print("3. Open esp32_inference/gesture_classifier/gesture_classifier.ino")
    print("4. Upload to ESP32")
    print("5. Test with hand gestures 10-15cm from sensor")
    return True

def run_complete_workflow():
    """Run the complete TinyGesture workflow"""
    print("🤖 TinyGesture Complete Workflow")
    print("================================")
    
    # Step 1: Data Collection
    collect_data()
    
    # Step 2: Training
    if train_model():
        # Step 3: Deployment info
        deploy_esp32()
        print("\n🎉 Workflow completed! Your gesture recognition system is ready!")
    else:
        print("\n❌ Workflow failed during training.")

def show_menu():
    """Show simple menu"""
    while True:
        print("\nTinyGesture")
        print("1. Run complete workflow")
        print("2. Collect data only")
        print("3. Train model only")
        print("4. Show deployment info")
        print("0. Exit")
        
        choice = input("Choice: ")
        
        if choice == "0":
            break
        elif choice == "1":
            run_complete_workflow()
        elif choice == "2":
            collect_data()
        elif choice == "3":
            train_model()
        elif choice == "4":
            deploy_esp32()

def main():
    if len(sys.argv) > 1 and sys.argv[1] == "--auto":
        run_complete_workflow()
        return
    
    show_menu()

if __name__ == "__main__":
    main()
