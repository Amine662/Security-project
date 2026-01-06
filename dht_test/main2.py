import time
import requests
import json
import numpy as np
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler
import ascon
import adafruit_dht
import board
from datetime import datetime

# Sensor data pin is connected to GPIO 4
sensor = adafruit_dht.DHT22(board.D4)
running = True
ASCON_KEY = b'0123456789abcdef'
ASCON_NONCE = b'0123456789abcdef'
Associated_Data = b''

# ==========================================
# Initialize Anomaly Detection Model
# ==========================================
np.random.seed(42)
X = np.random.normal(loc=[25, 50], scale=[5, 20], size=(500, 2))
scaler = StandardScaler().fit(X)
X_scaled = scaler.transform(X)

model = IsolationForest(contamination=0.05, random_state=42)
model.fit(X_scaled)

# ==========================================
# Prediction Function - Returns JSON string
# ==========================================
def detect_anomaly_local(temperature: float, humidity: float) -> str:
    """Détecte si une mesure est anormale localement - retourne JSON string"""
    X_input = np.array([[temperature, humidity]])
    X_scaled_input = scaler.transform(X_input)
    prediction = model.predict(X_scaled_input)[0]  # 1 = normal, -1 = anomalie
    score = model.score_samples(X_scaled_input)[0]

    status = "NORMAL" if prediction == 1 else "ANOMALIE"
   
    result = {
        "local_prediction": {
            "temperature": temperature,
            "humidity": humidity,
            "status": status,
            "score": round(float(score), 3),
            "formatted_result": f"{status} (score={score:.3f})",
            "prediction": int(prediction),
            "timestamp": datetime.now().isoformat()  # Add timestamp here
        }
    }
    return json.dumps(result)  # Return JSON string (NO indent for encryption)

# Alternative: Function to add timestamp to existing JSON data
def add_timestamp_to_data(data_json: str) -> str:
    """Add timestamp to existing JSON data"""
    data = json.loads(data_json)
    data["local_prediction"]["timestamp"] = datetime.now().isoformat()
    return json.dumps(data)

if __name__ == "__main__":

    while running:
        try:
            # read the humidity and temperature
            temperature_c = sensor.temperature
            humidity = sensor.humidity
           
            # Check if we got valid readings
            if temperature_c is not None and humidity is not None:

                # ==========================================
                # PREDICTION - Get JSON from model
                # ==========================================
                # THIS IS THE JSON YOU CAN USE FOR ENCRYPTION
                prediction_json = detect_anomaly_local(temperature_c, humidity)
               
                # Parse JSON to display formatted result
                prediction_data = json.loads(prediction_json)
                formatted_result = prediction_data["local_prediction"]["formatted_result"]
                timestamp = prediction_data["local_prediction"]["timestamp"]
                print(f"LOCAL PREDICTION: {formatted_result} | Time: {timestamp}")
 
                # Convert JSON string to bytes before encryption
                json_data_bytes = prediction_json.encode('utf-8')  # Use prediction_json here!
                #associated_data_bytes = Associated_Data.encode('utf-8')
               
                encrypted_payload = ascon.encrypt(ASCON_KEY, ASCON_NONCE,
                                                  Associated_Data, json_data_bytes, "Ascon-128")
                payload = encrypted_payload
                # ==========================================

                try:
                    response = requests.post('http://10.231.186.234:5000/api/sensor', data=payload, timeout=5)
                   
                    # The data sent is now the prediction JSON
                    print(f"Sent prediction data: {prediction_data['local_prediction']}")
                    print(f"Status: {response.status_code}")
                   
                    if response.status_code == 200:
                        print(f"Response: {response.json()}")
                except Exception as e:
                    print(f"Error sending data: {e}")
            else:
                print("Warning: Got None values from sensor")
           
            # Wait between readings
            time.sleep(2)

        except RuntimeError as error:
            print(f"Sensor error: {error.args[0]}")
            time.sleep(2.0)
            continue

        except KeyboardInterrupt:
            print('Program stopped')
            running = False
           
        except Exception as e:
            print(f"Unexpected error: {e}")
            time.sleep(2.0)
