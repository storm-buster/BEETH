# main.py (Final Corrected Version)
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from typing import Dict, List, Optional, Any
import joblib
import numpy as np
import os
import uvicorn

# --- Configuration ---
APP_ROOT = os.path.dirname(os.path.abspath(__file__))
MODEL_DIR = os.path.join(APP_ROOT, 'models')
app = FastAPI(title='Prototype3 Fusion API', version='1.1')

# --- Pydantic Models ---
class Features(BaseModel):
    features: Dict[str, float]

# --- Load All Models and Artifacts ---
def _load_artifact(filename):
    path = os.path.join(MODEL_DIR, filename)
    if os.path.exists(path):
        print(f"[INFO] Loading artifact: {filename}")
        return joblib.load(path)
    print(f"[WARN] Artifact not found: {filename}")
    return None

network_model = _load_artifact('network_model.pkl')
network_scaler = _load_artifact('network_scaler.pkl')
network_encoder = _load_artifact('network_encoder.pkl')
network_training_columns = _load_artifact('training_columns.pkl')

host_model = _load_artifact('host_model.pkl')
host_scaler = _load_artifact('host_scaler.pkl')
host_training_columns = _load_artifact('host_training_columns.pkl')

# --- Prediction Logic ---
def _prepare_vector(features: Dict[str, Any], columns: List[str]):
    if not columns:
        raise RuntimeError("Training columns are not loaded.")
    vec = [float(features.get(col, 0.0)) for col in columns]
    return np.array(vec).reshape(1, -1)

def _predict(model, scaler, columns, features):
    vec = _prepare_vector(features, columns)
    vec_scaled = scaler.transform(vec)
    pred = model.predict(vec_scaled)[0]
    return int(pred)

# --- API Endpoints ---
@app.post('/predict')
def predict(payload: Features):
    try:
        network_pred = _predict(network_model, network_scaler, network_training_columns, payload.features)
        host_pred = _predict(host_model, host_scaler, host_training_columns, payload.features)

        # Simple Fusion: Alert if either model detects a threat
        is_threat = bool(network_pred != 0 or host_pred != 0)

        return {
            "network_prediction_raw": network_pred,
            "host_prediction_raw": host_pred,
            "final_decision": "Threat Detected" if is_threat else "Normal",
            "is_threat": is_threat
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get('/health')
def health():
    return {"status": "ok", "host_features_expected": len(host_training_columns) if host_training_columns else 0}

if __name__ == '__main__':
    uvicorn.run('main:app', host='0.0.0.0', port=8000, reload=True)