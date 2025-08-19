# TinyGesture - TinyML Gesture Recognition

A simple yet powerful gesture recognition system using ESP32, ultrasonic sensor, and TensorFlow Lite Micro. 

## 🎯 What it does

This project recognizes hand gestures in real-time using:
- **4 gesture types**: Wave, Swipe Up, Swipe Down, None
- **HC-SR04 ultrasonic sensor** to measure hand distance patterns
- **TensorFlow Lite Micro** running on ESP32 for edge AI inference
- **LED feedback** to indicate detected gestures
- **Serial communication** for data collection and debugging

## ⚡ Quick Workflow

1. **Run `python main.py`** → Choose "Run complete workflow"
2. **Follows 3 automatic steps:**
   - **Collect data** → ESP32 gathers gesture samples  
   - **Train model** → Creates neural network + TF Lite conversion
   - **Deploy guide** → Shows ESP32 upload instructions
3. **Upload to ESP32** → Real-time gesture recognition ready!

## 🛠️ Hardware Requirements

### Essential Components
- **ESP32 development board** (any variant)
- **HC-SR04 ultrasonic sensor**
- **LED** (any color)
- **220Ω resistor** (for LED current limiting)
- **Breadboard** and **jumper wires**



## 🔌 Wiring Diagram

```
ESP32        HC-SR04        Purpose
-----        -------        -------
GPIO 5   →   Trig           Trigger pulse
GPIO 18  →   Echo           Echo measurement
3.3V     →   VCC            Power supply
GND      →   GND            Ground

ESP32        LED            Purpose
-----        ---            -------
GPIO 2   →   LED+ (via 220Ω) Status indicator
GND      →   LED-           Ground
```

## 🚀 Quick Start Guide

### 🎯 **Easy Mode (Recommended)**

Simply run the main orchestrator:

```bash
python main.py
```

This shows a simple menu:
```
TinyGesture
1. Run complete workflow  # Does everything: collect → train → deploy guide
2. Collect data only      # Just data collection
3. Train model only       # Just training + conversion  
4. Show deployment info   # ESP32 upload instructions
0. Exit
```

**Recommended:** Choose option 1 for the complete automated workflow!

### 🔧 **Auto Mode**

```bash
python main.py --auto
```

Runs the complete workflow automatically (collect → train → deploy guide).

### 📋 **Manual Mode (Advanced Users)**

#### Step 1: Collect Training Data

**Easy way:** Use `python main.py` → Option 1

**Manual way:**

1. **Setup Python environment**:
   ```bash
   cd data_collection/raspberry_pi_receiver
   pip install -r requirements.txt
   ```

2. **Upload data collector to ESP32**:
   - Open `data_collection/esp32_data_collector/esp32_data_collector.ino` in Arduino IDE
   - Select your ESP32 board and port
   - Upload the sketch

3. **Collect gesture samples**:
   ```bash
   python data_receiver.py --port COM3  # Change COM3 to your ESP32 port
   ```
   
4. **Record gestures**:
   - Send commands via Serial Monitor: `w` (wave), `u` (up), `d` (down), `n` (none)
   - Press `s` to start recording each gesture
   - Collect ~50 samples per gesture type

#### Step 2: Train the Model

**Easy way:** Use `python main.py` → Option 2

**Manual way:**

1. **Setup training environment**:
   ```bash
   cd model_training
   pip install -r requirements.txt
   ```

2. **Train the neural network**:
   ```bash
   python train_model.py --data ../data_collection/dataset --epochs 50
   ```

3. **Convert to TensorFlow Lite**:
   ```bash
   python model_converter.py --model models/gesture_model.h5
   ```

#### Step 3: Deploy to ESP32

**Easy way:** Use `python main.py` → Option 3 (shows deployment steps)

**Manual way:**

1. **Copy model file**:
   - Copy generated `gesture_model.h` to `esp32_inference/gesture_classifier/`

2. **Install TensorFlow Lite library**:
   - In Arduino IDE: Tools → Manage Libraries
   - Search and install "TensorFlowLite_ESP32"

3. **Upload inference code**:
   - Open `esp32_inference/gesture_classifier/gesture_classifier.ino`
   - Upload to ESP32

4. **Test your system**:
   - Open Serial Monitor (115200 baud)
   - Perform gestures 10-15cm from the sensor
   - Watch LED patterns and serial output

## 📊 Expected Results

| Gesture | LED Pattern | Serial Output |
|---------|-------------|---------------|
| **Wave** | 1 blink | "Detected: wave" |
| **Swipe Up** | 2 blinks | "Detected: swipe_up" |
| **Swipe Down** | 3 blinks | "Detected: swipe_down" |
| **None** | Off | (no output) |

## 📁 Project Structure

```
TinyGesture/
├── main.py                      # 🎯 Workflow orchestrator (run this!)
├── data_collection/
│   ├── esp32_data_collector/     # Arduino code for data collection
│   └── raspberry_pi_receiver/    # Python script to receive data
├── model_training/
│   ├── train_model.py           # Neural network training
│   └── model_converter.py       # TensorFlow Lite conversion
├── esp32_inference/
│   └── gesture_classifier/      # Real-time inference on ESP32
├── README.md                    # This file
└── requirements.txt             # Python dependencies
```

## 🔧 Configuration

### Hardware Settings
- **Sample rate**: 20Hz (50ms intervals)
- **Sequence length**: 40 samples (2 seconds of data)
- **Distance range**: 2-400cm
- **Confidence threshold**: 70%

### Model Architecture
- **Input**: 40 distance measurements
- **Hidden layers**: 64 → 32 neurons (ReLU activation)
- **Output**: 4 classes (softmax)
- **Model size**: <32KB (suitable for ESP32)

## 🐛 Troubleshooting

### Common Issues

**ESP32 not detected**:
- Check USB cable and drivers
- Try different COM ports
- Press BOOT button while uploading

**Poor gesture recognition**:
- Collect more training data (100+ samples per gesture)
- Ensure consistent gesture performance
- Adjust distance (10-15cm works best)

**TensorFlow Lite errors**:
- Verify library installation
- Check model file is present
- Ensure adequate memory (use ESP32, not ESP8266)

**Serial connection issues**:
- Verify correct port in Python script
- Check baud rate (115200)
- Close other applications using the port

## 🎓 Learning Objectives

This project teaches:
- **TinyML concepts**: Running ML models on microcontrollers
- **Data collection**: Gathering sensor data for training
- **Neural networks**: Building and training classification models
- **Model optimization**: Converting to TensorFlow Lite format
- **Edge AI**: Real-time inference on resource-constrained devices
- **Embedded programming**: Arduino/ESP32 development

## 🔄 Next Steps

### Improvements you can make:
- Add more gesture types
- Use accelerometer/gyroscope sensors
- Implement gesture sequences
- Add WiFi connectivity for remote monitoring
- Create a mobile app interface
- Experiment with different neural network architectures

## 📚 Dependencies

### Python Requirements
- `tensorflow>=2.13.0`
- `numpy`
- `pandas` 
- `scikit-learn`
- `pyserial`

### Arduino Libraries
- `TensorFlowLite_ESP32` 


## 🤝 Contributing

This is an educational project! Feel free to:
- Fork and experiment
- Report issues
- Suggest improvements
- Share your results




