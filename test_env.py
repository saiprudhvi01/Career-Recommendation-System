import sys
import numpy as np
import sklearn
import pickle

print(f"Python version: {sys.version}")
print(f"NumPy version: {np.__version__}")
print(f"scikit-learn version: {sklearn.__version__}")

try:
    print("\nTrying to load scaler...")
    with open('Models/scaler.pkl', 'rb') as f:
        scaler = pickle.load(f)
    print("Successfully loaded scaler!")
    
    print("\nTrying to load model...")
    with open('Models/model.pkl', 'rb') as f:
        model = pickle.load(f)
    print("Successfully loaded model!")
    
    print("\nAll dependencies loaded successfully!")
    print("You can now run 'python app.py' to start the application.")
    
except Exception as e:
    print(f"\nError: {str(e)}")
    print("\nPlease check the error message above and ensure all dependencies are installed correctly.")
