import joblib
import numpy as np

# Load trained model and scaler
model = joblib.load("saved_model/model.pkl")
scaler = joblib.load("saved_model/scaler.pkl")


def predict_result(
    study_hours,
    attendance,
    previous_marks,
    assignments_done,
    sleep_hours,
):
    """
    Predict whether a student will PASS or FAIL.

    Returns:
        result (str): PASS or FAIL
        confidence (float): Confidence percentage
    """

    import pandas as pd
    input_data = pd.DataFrame([[
        study_hours,
        attendance,
        previous_marks,
        assignments_done,
        sleep_hours,
    ]], columns=["Hours_Study", "Attendance", "Previous_Marks", "Assignments_Done", "Sleep_Hours"])

    # Scale input
    input_scaled = scaler.transform(input_data)

    # Predict
    prediction = model.predict(input_scaled)[0]

    # Get probabilities
    probabilities = model.predict_proba(input_scaled)[0]

    if prediction == 1:
        result = "PASS"
        confidence = probabilities[1] * 100
    else:
        result = "FAIL"
        confidence = probabilities[0] * 100

    return result, confidence