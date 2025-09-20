# ml/utils.py
import os
import joblib
import numpy as np
from django.conf import settings
import pandas as pd
from sklearn.impute import SimpleImputer

# Path to your ML model
MODEL_PATH = os.path.join(settings.BASE_DIR, "ml/ml_models/student_risk_model.pkl")

# Load model and imputer once when the server starts
try:
    with open(MODEL_PATH, 'rb') as f:
        model_data = joblib.load(f)
        model = model_data['model']      # <-- Correctly access the model from the dictionary
        imputer = model_data['imputer']  # <-- Correctly access the imputer
except FileNotFoundError:
    print(f"Error: Model file not found at {MODEL_PATH}")
    model = None
    imputer = None
except KeyError:
    print("Error: The pickle file is missing the 'model' or 'imputer' key.")
    model = None
    imputer = None
except Exception as e:
    print(f"Error loading model from pickle file: {str(e)}")
    model = None
    imputer = None


def predict_risk(input_dict):
    if model is None or imputer is None:
        return {"error": "Prediction model or imputer is not available."}

    df = pd.DataFrame([input_dict])

    df_imputed = imputer.transform(df) 
    
    prediction = model.predict(df_imputed)
    
    return int(prediction[0])