import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
import joblib
import os

print("Generating synthetic mountain hazard dataset...")

np.random.seed(42)
n_samples = 1000

slope = np.random.uniform(10, 50, n_samples)
rainfall = np.random.uniform(0, 60, n_samples)
temperature = np.random.uniform(-10, 35, n_samples)

risk_score = (slope * 0.4) + (rainfall * 1.2) - (temperature * 0.1)
labels = np.where(risk_score > 65, 2, np.where(risk_score > 35, 1, 0))

df = pd.DataFrame({
    'slope': slope,
    'rainfall': rainfall,
    'temperature': temperature,
    'risk_label': labels
})

X = df[['slope', 'rainfall', 'temperature']]
y = df['risk_label']

model = RandomForestClassifier(n_estimators=50, random_state=42)
model.fit(X, y)

os.makedirs("models", exist_ok=True)
joblib.dump(model, "models/hazard_rf_model.pkl")
print("Model trained successfully and saved to 'backend/models/hazard_rf_model.pkl'!")