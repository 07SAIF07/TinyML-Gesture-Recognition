"""
TensorFlow Lite Model Converter
Converts trained Keras models to TensorFlow Lite format for ESP32 deployment
"""
import tensorflow as tf
from pathlib import Path
import os

def convert_to_tflite(model_path, output_path, quantize=True):
    """Convert Keras model to TensorFlow Lite format"""
    print(f"Loading model from {model_path}")
    model = tf.keras.models.load_model(model_path)
    
    # Create TensorFlow Lite converter
    converter = tf.lite.TFLiteConverter.from_keras_model(model)
    
    # Apply quantization to reduce model size
    if quantize:
        converter.optimizations = [tf.lite.Optimize.DEFAULT]
        print("Using quantization for smaller model size")
    
    # Convert model
    tflite_model = converter.convert()
    
    # Save TensorFlow Lite model
    os.makedirs(output_path, exist_ok=True)
    output_file = Path(output_path) / "gesture_model.tflite"
    
    with open(output_file, 'wb') as f:
        f.write(tflite_model)
    
    print(f"TensorFlow Lite model saved to {output_file}")
    print(f"Model size: {len(tflite_model)} bytes")
    
    return output_file

def convert_to_header(tflite_path, output_path):
    """Convert TensorFlow Lite model to C header file for Arduino"""
    with open(tflite_path, 'rb') as f:
        tflite_model = f.read()
    
    # Create C header file content
    header_content = """#ifndef GESTURE_MODEL_H
#define GESTURE_MODEL_H

const unsigned char gesture_model_tflite[] = {
"""
    
    # Add model data as byte array
    for i, byte in enumerate(tflite_model):
        if i % 16 == 0:
            header_content += "\n  "
        header_content += f"0x{byte:02x}, "
    
    header_content = header_content.rstrip(", ")
    header_content += f"""
}};

const int gesture_model_tflite_len = {len(tflite_model)};

#endif // GESTURE_MODEL_H
"""
    
    # Save header file
    header_file = Path(output_path) / "gesture_model.h"
    with open(header_file, 'w') as f:
        f.write(header_content)
    
    print(f"Header file saved to {header_file}")
    return header_file

def main():
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument('--model', default='models/gesture_model.h5', help='Input model path')
    parser.add_argument('--output', default='../esp32_inference', help='Output directory')
    args = parser.parse_args()
    
    print("Converting model to TensorFlow Lite...")
    tflite_path = convert_to_tflite(args.model, args.output)
    
    print("Converting to C header file...")
    convert_to_header(tflite_path, args.output)
    
    print("Conversion complete!")

if __name__ == "__main__":
    main()
