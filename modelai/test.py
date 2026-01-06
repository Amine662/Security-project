import requests
import json

BASE_URL = "http://127.0.0.1:8000"  # ou http://localhost:8000

def test_anomaly():
    print("🔹 Test POST /predict avec anomalie")
    payload = {
        "temperature": 50,  # valeur très haute pour provoquer une anomalie
        "humidity": 90      # valeur haute, loin de la moyenne
    }
    response = requests.post(f"{BASE_URL}/predict", json=payload)
    if response.status_code == 200:
        data = response.json()
        print("✅ POST OK:", json.dumps(data, indent=2))
    else:
        print("❌ POST ERREUR:", response.status_code, response.text)

if __name__ == "__main__":
    test_anomaly()
