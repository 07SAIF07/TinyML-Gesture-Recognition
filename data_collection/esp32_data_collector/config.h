// Configuration for ESP32 Gesture Data Collector

// Hardware pin assignments
#define TRIG_PIN 5         // HC-SR04 trigger pin
#define ECHO_PIN 18        // HC-SR04 echo pin  
#define LED_PIN 2          // Status LED pin

// Data collection settings
#define SAMPLE_RATE_MS 50         // Sample every 50ms (20Hz)
#define SAMPLES_PER_GESTURE 40    // Number of samples per gesture

// Gesture type definitions
#define GESTURE_WAVE 0
#define GESTURE_SWIPE_UP 1
#define GESTURE_SWIPE_DOWN 2
#define GESTURE_NONE 3
