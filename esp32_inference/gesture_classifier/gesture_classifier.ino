/*
 * ESP32 Real-time Gesture Classifier
 * Uses TensorFlow Lite Micro to classify gestures from ultrasonic sensor data
 */
#include <TensorFlowLite_ESP32.h>
#include "tensorflow/lite/micro/all_ops_resolver.h"
#include "tensorflow/lite/micro/micro_error_reporter.h"
#include "tensorflow/lite/micro/micro_interpreter.h"
#include "tensorflow/lite/schema/schema_generated.h"
#include "model_data.h"
#include "config.h"

// TensorFlow Lite components
tflite::MicroErrorReporter tflErrorReporter;
tflite::AllOpsResolver tflOpsResolver;
const tflite::Model* tflModel = nullptr;
tflite::MicroInterpreter* tflInterpreter = nullptr;
TfLiteTensor* tflInputTensor = nullptr;
TfLiteTensor* tflOutputTensor = nullptr;

// Memory buffer for TensorFlow Lite (8KB)
constexpr int kTensorArenaSize = 8 * 1024;
uint8_t tensor_arena[kTensorArenaSize];

// Data collection buffer for inference
float sensor_data[SEQUENCE_LENGTH];
int data_index = 0;

// Gesture names for display
const char* gesture_names[] = {"wave", "swipe_up", "swipe_down", "none"};

void setup() {
  Serial.begin(115200);
  
  // Initialize sensor and LED pins
  pinMode(TRIG_PIN, OUTPUT);
  pinMode(ECHO_PIN, INPUT);
  pinMode(LED_PIN, OUTPUT);
  
  // Initialize TensorFlow Lite
  setupTensorFlow();
  
  Serial.println("ESP32 Gesture Classifier Ready");
}

void loop() {
  // Read distance from ultrasonic sensor
  float distance = readUltrasonicSensor();
  
  // Add to circular buffer
  sensor_data[data_index] = distance;
  data_index = (data_index + 1) % SEQUENCE_LENGTH;
  
  // Run inference when buffer is full (every 40 samples)
  if (data_index == 0) {
    int gesture = classifyGesture();
    
    // Only respond to non-"none" gestures
    if (gesture != 3) { 
      Serial.print("Detected: ");
      Serial.println(gesture_names[gesture]);
      blinkLED(gesture + 1);  // Blink LED number of times
    }
  }
  
  delay(SAMPLE_INTERVAL_MS);
}

void setupTensorFlow() {
  // Load the model from model_data.h
  tflModel = tflite::GetModel(gesture_model_tflite);
  
  // Create interpreter with memory buffer
  static tflite::MicroInterpreter static_interpreter(
    tflModel, tflOpsResolver, tensor_arena, kTensorArenaSize, &tflErrorReporter);
  tflInterpreter = &static_interpreter;
  
  // Allocate memory for tensors
  tflInterpreter->AllocateTensors();
  
  // Get pointers to input and output tensors
  tflInputTensor = tflInterpreter->input(0);
  tflOutputTensor = tflInterpreter->output(0);
}

float readUltrasonicSensor() {
  // Send trigger pulse
  digitalWrite(TRIG_PIN, LOW);
  delayMicroseconds(2);
  digitalWrite(TRIG_PIN, HIGH);
  delayMicroseconds(10);
  digitalWrite(TRIG_PIN, LOW);
  
  // Measure echo duration and convert to distance
  long duration = pulseIn(ECHO_PIN, HIGH);
  float distance = duration * 0.034 / 2;
  
  // Constrain to reasonable range
  return constrain(distance, 2.0, 400.0);
}

int classifyGesture() {
  // Copy sensor data to model input tensor
  for (int i = 0; i < SEQUENCE_LENGTH; i++) {
    tflInputTensor->data.f[i] = sensor_data[i];
  }
  
  // Run inference
  TfLiteStatus invoke_status = tflInterpreter->Invoke();
  if (invoke_status != kTfLiteOk) {
    return 3; // Return "none" on error
  }
  
  // Find class with highest confidence
  float max_score = -1.0;
  int predicted_class = 3;
  
  for (int i = 0; i < 4; i++) {
    float score = tflOutputTensor->data.f[i];
    if (score > max_score) {
      max_score = score;
      predicted_class = i;
    }
  }
  
  // Only return prediction if confidence is high enough
  if (max_score > 0.7) {
    return predicted_class;
  }
  
  return 3; // Return "none" if not confident
}

void blinkLED(int times) {
  // Blink LED to indicate detected gesture
  for (int i = 0; i < times; i++) {
    digitalWrite(LED_PIN, HIGH);
    delay(200);
    digitalWrite(LED_PIN, LOW);
    delay(200);
  }
}
