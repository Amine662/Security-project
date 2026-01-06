import json
import os
import ascon
from flask import Flask, render_template, request, jsonify

app = Flask(__name__)


default_key = '0123456789abcdef'

ASCON_KEY = b'0123456789abcdef'
ASCON_NONCE = b'0123456789abcdef'
ASSOCIATED_DATA = b''

print("--- Server Security Config ---")
print(f"Key (Hex)   : {ASCON_KEY.hex()}")
print(f"Nonce (Hex) : {ASCON_NONCE.hex()}")
print(f"AD (Hex)    : {ASSOCIATED_DATA.hex()}")
print("------------------------------")

# Data Storage
HISTORY_FILE = 'sensor_history.json'

def load_history():
    if not os.path.exists(HISTORY_FILE):
        return []
    try:
        with open(HISTORY_FILE, 'r') as f:
            return json.load(f)
    except (json.JSONDecodeError, OSError):
        return []

def save_history(data):
    try:
        with open(HISTORY_FILE, 'w') as f:
            json.dump(data, f, indent=4)
    except OSError as e:
        print(f"Error saving history: {e}")

# --- Routes ---

@app.route("/")
def index():
    # Only passed for server-side rendering if needed, but SPA handles it via /metrics
    return render_template('index.html')

@app.route("/api/sensor", methods=['POST'])
def receive_sensor_data():
    """
    Endpoint to receive encrypted sensor data.
    Expected decrypted structure:
    {
        "local_prediction": {
            "temperature": float,
            "humidity": float,
            "status": str,
            "score": float,
            "prediction": int,
            "timestamp": float
            ...
        }
    }
    """
    # Receive raw bytes directly
    ciphertext = request.get_data()
    
    # Debugging
    print(f"--- Debug Info ---")
    print(f"Received {len(ciphertext)} bytes")
    
    if not ciphertext:
        return jsonify({"error": "No data received"}), 400
    
    try:
        # Check if key is correct size
        if len(ASCON_KEY) != 16:
             print(f"CRITICAL: Key length is {len(ASCON_KEY)} bytes. Expected 16.")

        # 2. Decrypt using Ascon
        # Attempt Ascon-128 first
        decrypted_bytes = ascon.decrypt(ASCON_KEY, ASCON_NONCE, ASSOCIATED_DATA, ciphertext, "Ascon-128")
        
        # Fallback to Ascon-128a if failed
        if decrypted_bytes is None:
            print("Decryption with Ascon-128 failed. Retrying with Ascon-128a...")
            decrypted_bytes = ascon.decrypt(ASCON_KEY, ASCON_NONCE, ASSOCIATED_DATA, ciphertext, "Ascon-128a")
            
        if decrypted_bytes is None:
             raise ValueError("Decryption failed - Integrity check or key mismatch")

        # 3. Convert Bytes to JSON
        decrypted_json_str = decrypted_bytes.decode('utf-8')
        payload = json.loads(decrypted_json_str)
        
        # 4. Process & Save Data
        if 'local_prediction' in payload:
            entry = payload['local_prediction']
            
            # Load existing history
            history = load_history()
            history.append(entry)
            
            # Keep history manageable (e.g., last 1000 records)
            if len(history) > 1000:
                history = history[-1000:]
                
            save_history(history)
        else:
            print("Warning: 'local_prediction' key missing in payload")

    except Exception as e:
        print(f"Decryption error: {e}")
        return jsonify({"error": f"Decryption/Parsing failed: {str(e)}"}), 400

    return jsonify({"status": "success"}), 200

@app.route("/metrics")
def metrics():
    """
    Returns the current full data state for frontend polling.
    Maps the local_prediction format to what the frontend expects.
    """
    history = load_history()
    
    if not history:
        return jsonify({})
        
    latest = history[-1]
    
    # IsolationForest: prediction=1 means NORMAL, prediction=-1 means ANOMALY
    # Or use the status field directly
    is_anomaly = (latest.get('status', '').upper() == 'ANOMALIE') or (latest.get('prediction') == -1)
    
    response_data = {
        "current": {
            "temperature": latest.get('temperature'),
            "humidity": latest.get('humidity'),
            "anomaly_detected": is_anomaly,
            "score": latest.get('score'),
            "status": latest.get('status'),
            "timestamp": latest.get('timestamp')
        },
        "history": history
    }
    
    return jsonify(response_data)

if __name__ == "__main__":
    app.run(host='0.0.0.0', port=5000, debug=True)
