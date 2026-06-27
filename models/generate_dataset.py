import numpy as np
import pandas as pd

# For reproducibility
np.random.seed(42)

n = 500

study_hours = np.random.randint(1, 13, n)
attendance = np.random.randint(40, 101, n)
previous_marks = np.random.randint(30, 101, n)
assignments = np.random.randint(0, 11, n)
sleep_hours = np.random.randint(4, 11, n)

# Formula to generate realistic marks
marks = (
    study_hours * 5
    + attendance * 0.3
    + previous_marks * 0.4
    + assignments * 2
    + sleep_hours * 1.5
    - 51
    + np.random.normal(0, 5, n)
)

# Pass if marks >= 50
result = (marks >= 50).astype(int)

df = pd.DataFrame({
    "Hours_Study": study_hours,
    "Attendance": attendance,
    "Previous_Marks": previous_marks,
    "Assignments_Done": assignments,
    "Sleep_Hours": sleep_hours,
    "Marks": marks.round(2),
    "Result": result
})

df.to_csv("../data/student_data.csv", index=False)

print(df.head())
print("\nDataset Created Successfully!")