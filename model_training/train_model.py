"""
TensorFlow Gesture Recognition Model Training
Trains a neural network to classify ultrasonic sensor gesture data
"""
import tensorflow as tf
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from pathlib import Path
import os

class GestureClassifier:
    def __init__(self):
        self.model = None
        
    def load_data(self, data_path):
        """Load gesture data from CSV files"""
        csv_files = list(Path(data_path).glob('*.csv'))
        all_data = []
        
        for file in csv_files:
            df = pd.read_csv(file)
            all_data.append(df)
        
        data = pd.concat(all_data, ignore_index=True)
        
        # Extract features (40 distance samples) and labels
        X = data[[f'sample_{i:02d}' for i in range(40)]].values
        y = data['gesture_id'].values
        
        return X, y
    
    def build_model(self):
        """Create a simple neural network model"""
        self.model = tf.keras.Sequential([
            tf.keras.layers.Dense(64, activation='relu', input_shape=(40,)),
            tf.keras.layers.Dropout(0.2),
            tf.keras.layers.Dense(32, activation='relu'),
            tf.keras.layers.Dropout(0.2),
            tf.keras.layers.Dense(4, activation='softmax')  # 4 gesture classes
        ])
        
        self.model.compile(
            optimizer='adam',
            loss='sparse_categorical_crossentropy',
            metrics=['accuracy']
        )
    
    def train(self, X, y, epochs=50):
        """Train the model"""
        # Split data into train/test sets
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
        
        # Train the model
        self.history = self.model.fit(
            X_train, y_train,
            epochs=epochs,
            batch_size=32,
            validation_data=(X_test, y_test),
            verbose=1
        )
        
        return X_test, y_test
    
    def save_model(self, output_path):
        """Save the trained model"""
        os.makedirs(output_path, exist_ok=True)
        self.model.save(f"{output_path}/gesture_model.h5")
        print(f"Model saved to {output_path}/gesture_model.h5")

def main():
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument('--data', default='../data_collection/dataset', help='Data directory')
    parser.add_argument('--output', default='models', help='Output directory')
    parser.add_argument('--epochs', type=int, default=50, help='Training epochs')
    args = parser.parse_args()
    
    classifier = GestureClassifier()
    
    print("Loading data...")
    X, y = classifier.load_data(args.data)
    print(f"Loaded {len(X)} samples")
    
    print("Building model...")
    classifier.build_model()
    
    print("Training model...")
    X_test, y_test = classifier.train(X, y, args.epochs)
    
    print("Evaluating model...")
    test_loss, test_acc = classifier.model.evaluate(X_test, y_test, verbose=0)
    print(f"Test accuracy: {test_acc:.3f}")
    
    print("Saving model...")
    classifier.save_model(args.output)
    
    print("Training complete!")

if __name__ == "__main__":
    main()
