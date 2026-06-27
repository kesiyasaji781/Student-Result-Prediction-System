from utils.predict import predict_result

result, confidence = predict_result(
    study_hours=8,
    attendance=92,
    previous_marks=78,
    assignments_done=9,
    sleep_hours=7,
)

print("Prediction:", result)
print(f"Confidence: {confidence:.2f}%")