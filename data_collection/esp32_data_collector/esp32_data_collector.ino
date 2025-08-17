// ESP32 Ultrasonic Gesture Data Collector
// Collects distance data for training gesture recognition models

#include "config.h"

// Data collection variables
int sampleCount = 0;
float distanceBuffer[SAMPLES_PER_GESTURE];
bool collecting = false;
int currentGesture = GESTURE_WAVE;

void setup() {
  Serial.begin(115200);
  
  // Initialize sensor pins
  pinMode(TRIG_PIN, OUTPUT);
  pinMode(ECHO_PIN, INPUT);
  pinMode(LED_PIN, OUTPUT);
  
  // LED startup indicator
  digitalWrite(LED_PIN, HIGH);
  delay(500);
  digitalWrite(LED_PIN, LOW);
  
  Serial.println("Data Collector Ready");
  Serial.println("Commands: w=Wave, u=Up, d=Down, n=None, s=Start");
}

void loop() {
  // Check for serial commands
  if (Serial.available()) {
    char command = Serial.read();
    
    // Set gesture type based on command
    if (command == 'w') currentGesture = GESTURE_WAVE;
    else if (command == 'u') currentGesture = GESTURE_SWIPE_UP;
    else if (command == 'd') currentGesture = GESTURE_SWIPE_DOWN;
    else if (command == 'n') currentGesture = GESTURE_NONE;
    else if (command == 's') startCollection();
  }
  
  // Collect data if in collection mode
  if (collecting) {
    collectSample();
  }
}

void startCollection() {
  Serial.println("Starting in 3 seconds...");
  delay(3000);
  
  // Begin data collection
  collecting = true;
  sampleCount = 0;
  digitalWrite(LED_PIN, HIGH);  // LED on during collection
  Serial.println("Collecting - do gesture now!");
}

void collectSample() {
  static unsigned long lastSample = 0;
  
  // Sample at fixed intervals
  if (millis() - lastSample >= SAMPLE_RATE_MS) {
    float distance = readDistance();
    
    if (distance > 0) {
      distanceBuffer[sampleCount] = distance;
      sampleCount++;
      lastSample = millis();
      
      // Check if we have enough samples
      if (sampleCount >= SAMPLES_PER_GESTURE) {
        sendData();
        collecting = false;
        digitalWrite(LED_PIN, LOW);  // LED off when done
        Serial.println("Collection complete!");
      }
    }
  }
}

// Read distance from HC-SR04 ultrasonic sensor
float readDistance() {
  digitalWrite(TRIG_PIN, LOW);
  delayMicroseconds(2);
  digitalWrite(TRIG_PIN, HIGH);
  delayMicroseconds(10);
  digitalWrite(TRIG_PIN, LOW);
  
  long duration = pulseIn(ECHO_PIN, HIGH);
  return (duration * 0.034) / 2;  // Convert to centimeters
}

// Send collected data as JSON over serial
void sendData() {
  Serial.print("{\"gesture\":");
  Serial.print(currentGesture);
  Serial.print(",\"samples\":[");
  
  for (int i = 0; i < SAMPLES_PER_GESTURE; i++) {
    Serial.print(distanceBuffer[i], 2);
    if (i < SAMPLES_PER_GESTURE - 1) Serial.print(",");
  }
  
  Serial.println("]}");
}
