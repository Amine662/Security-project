import json
import time
from flask import Flask, render_template, request, jsonify
from ml_model import AnomalyDetector
from ascon_crypto import AsconCrypto

app = Flask(__name__)

# --- Configuration ---
# GPIO Pins (Example from tutorial)
LED_PIN = 23
BUTTON_PIN = 24

# Security & ML Setup
# Keys should be 16 bytes for Ascon-128
ASCON_KEY = b'0123456789abcdef' 
ASCON_NONCE = b'0123456789abcdef'
crypto = AsconCrypto(ASCON_KEY, ASCON_NONCE)
detector = AnomalyDetector()

# Data Storage (In-memory for demo, use DB for production)
sensor_data_history = []

# --- GPIO Setup (Mock for non-Pi environments) ---
try:
    import RPi.GPIO as GPIO
    GPIO.setmode(GPIO.BCM)
    GPIO.setup(LED_PIN, GPIO.OUT)
    GPIO.output(LED_PIN, GPIO.LOW)
    GPIO_AVAILABLE = True
except (ImportError, RuntimeError):
    GPIO_AVAILABLE = False
    print("RPi.GPIO not found or not running on a Pi. Using Mock GPIO.")
    # Mock GPIO state
    gpio_state = {LED_PIN: 0}

def set_gpio(pin, state):
    if GPIO_AVAILABLE:
        GPIO.output(pin, state)
    else:
        gpio_state[pin] = state

def get_gpio(pin):
    if GPIO_AVAILABLE:
        # RPi.GPIO doesn't easily read output state, so we track it or read if input
        return 0 # Simplified
    else:
        return gpio_state.get(pin, 0)

# --- Routes ---

@app.route("/")
def index():
    # Get latest sensor data
    latest = sensor_data_history[-1] if sensor_data_history else None
    
    # Get GPIO status
    led_state = "ON" if get_gpio(LED_PIN) else "OFF"
    
    return render_template('index.html', latest=latest, led_state=led_state)

@app.route("/<pin>/<action>")
def action(pin, action):
    # Convert pin to int
    try:
        pin = int(pin)
    except ValueError:
        return "Invalid Pin", 400

    if pin == LED_PIN:
        if action == "on":
            set_gpio(pin, 1) # 1 for HIGH
        elif action == "off":
            set_gpio(pin, 0) # 0 for LOW
    
    # Redirect back to index or return status
    return render_template('index.html', latest=sensor_data_history[-1] if sensor_data_history else None, led_state="ON" if action=="on" else "OFF")

@app.route("/api/sensor", methods=['POST'])
def receive_sensor_data():
    """
    Endpoint to receive encrypted sensor data.
    Expected JSON: {"payload": "encrypted_hex_string"}
    """
    data = request.get_json()
    if not data or 'payload' not in data:
        return jsonify({"error": "Invalid data format"}), 400

    encrypted_payload = data['payload']
    
    # 1. Decrypt
    try:
        # Assuming payload is hex encoded bytes
        # ciphertext = bytes.fromhex(encrypted_payload) 
        # For the placeholder, we might just accept string
        decrypted_json = crypto.decrypt(encrypted_payload)
        
        # Parse the decrypted JSON
        # In a real scenario, decrypt returns bytes, we decode to string then load JSON
        # sensor_reading = json.loads(decrypted_json.decode('utf-8'))
        
        # MOCKING the decryption result for the placeholder to work immediately
        # If the placeholder returns the input, we assume the input was actually just the JSON for testing
        if isinstance(decrypted_json, str):
             try:
                 sensor_reading = json.loads(decrypted_json)
             except json.JSONDecodeError:
                 # Fallback for testing if raw data sent
                 sensor_reading = {"temperature": 25.0, "humidity": 60.0}
        else:
             sensor_reading = {"temperature": 0, "humidity": 0}

    except Exception as e:
        return jsonify({"error": f"Decryption failed: {str(e)}"}), 400

    # 2. Anomaly Detection
    temp = sensor_reading.get('temperature', 0)
    hum = sensor_reading.get('humidity', 0)
    
    is_anomaly = detector.check_anomaly(temp, hum)
    
    reading = {
        "timestamp": time.time(),
        "temperature": temp,
        "humidity": hum,
        "anomaly": is_anomaly
    }
    
    sensor_data_history.append(reading)
    
    # Keep history manageable
    if len(sensor_data_history) > 1000:
        sensor_data_history.pop(0)

    return jsonify({"status": "success", "anomaly": is_anomaly})

@app.route("/metrics")
def metrics():
    """
    Endpoint for Grafana (JSON Datasource) or Prometheus.
    Here we return a simple JSON structure that can be parsed.
    """
    return jsonify(sensor_data_history)

if __name__ == "__main__":
    app.run(host='0.0.0.0', port=5000, debug=True)
