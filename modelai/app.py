from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, Field
from datetime import datetime
import numpy as np
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler

# ==========================================
# Modèle de données
# ==========================================
class Measurement(BaseModel):
    temperature: float = Field(..., ge=-50, le=60, description="Température °C")
    humidity: float = Field(..., ge=0, le=100, description="Humidité %")

# ==========================================
# Initialisation FastAPI
# ==========================================
app = FastAPI(title="🌡️ Détection Anomalie Température/Humidité")

# ==========================================
# Modèle simulé pour test
# ==========================================
# Création de données aléatoires pour entraîner Isolation Forest
X = np.random.normal(loc=[25, 50], scale=[5, 20], size=(500, 2))
scaler = StandardScaler().fit(X)
X_scaled = scaler.transform(X)

model = IsolationForest(contamination=0.05, random_state=42)
model.fit(X_scaled)

# ==========================================
# Fonction de détection
# ==========================================
def detect_anomaly(temperature: float, humidity: float) -> dict:
    X = np.array([[temperature, humidity]])
    X_scaled = scaler.transform(X)
    prediction = model.predict(X_scaled)[0]  # 1 = normal, -1 = anomalie
    score = model.score_samples(X_scaled)[0]

    status = "NORMAL" if prediction == 1 else "ANOMALIE"
    confidence = score  # plus le score est élevé, plus c'est normal

    return {
        "temperature": temperature,
        "humidity": humidity,
        "status": status,
        "score": round(float(score), 3),
        "formatted_result": f"{status} (score={score:.3f})",
        "timestamp": datetime.now().isoformat()
    }

# ==========================================
# Endpoints
# ==========================================
@app.get("/")
def root():
    return {"message": "API Détection Anomalie Température/Humidité", "example": "/predict?temperature=25&humidity=60"}

@app.get("/predict")
def predict_get(
    temperature: float = Query(..., ge=-50, le=60),
    humidity: float = Query(..., ge=0, le=100)
):
    return detect_anomaly(temperature, humidity)

@app.post("/predict")
def predict_post(measurement: Measurement):
    return detect_anomaly(measurement.temperature, measurement.humidity)
