
# import os
# import joblib
# import numpy as np
# from django.conf import settings
# import pandas as pd

# # Path to your ML model
# MODEL_PATH = os.path.join(settings.BASE_DIR, "ml/ml_models/student_risk_model.pkl")

# # Load the model only once when the server starts
# try:
#     model = joblib.load(MODEL_PATH)
# except FileNotFoundError:
#     print(f"Error: Model file not found at {MODEL_PATH}")
#     model = None

# def predict_risk(input_dict):
#     """
#     input_dict: dictionary with optional keys 
#     (attendance, marks, assignments, fees)
#     Missing values become np.nan
#     """
#     if model is None:
#         return {"error": "Prediction model is not available."} # Return a more informative error

#     # Create a dictionary with the correct feature names that the model expects
#     features_for_model = {
#         'attendance_percentage': input_dict.get("attendance", np.nan),
#         'test_score': input_dict.get("marks", np.nan),
#         'assignments_submitted': input_dict.get("assignments", np.nan),
#         'fees_pending_status': input_dict.get("fees", np.nan),
#     }

#     # Convert the dictionary to a pandas DataFrame for consistent input to the model
#     df = pd.DataFrame([features_for_model])

#     # Make the prediction
#     prediction = model.predict(df)
    
#     # Return the first (and only) prediction as an integer
#     return int(prediction[0])


# ml/utils.py
import os
import joblib
import numpy as np
from django.conf import settings
import pandas as pd

# Path to your ML model
MODEL_PATH = os.path.join(settings.BASE_DIR, "ml/ml_models/student_risk_model.pkl")

try:
    model = joblib.load(MODEL_PATH)
except FileNotFoundError:
    print(f"Error: Model file not found at {MODEL_PATH}")
    model = None

def predict_risk(input_dict):
    if model is None:
        return {"error": "Prediction model is not available."}

    # The input_dict keys now must match the model's feature names
    df = pd.DataFrame([input_dict])

    # ---- ADD THIS LINE FOR DEBUGGING ----
    print("DataFrame being sent to the model for prediction:")
    print(df)
    # -------------------------------------

    prediction = model.predict(df)
    
    return int(prediction[0])