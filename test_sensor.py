import requests
import json
import time
import random
from ascon_crypto import AsconCrypto

# Configuration
SERVER_URL = "http://127.0.0.1:5000/api/sensor"
ASCON_KEY = b'0123456789abcdef' 
ASCON_NONCE = b'0123456789abcdef'

crypto = AsconCrypto(ASCON_KEY, ASCON_NONCE)

def simulate_sensor():
    print(f"Sending data to {SERVER_URL}...")
    
    while True:
        # 1. Generate Mock Data
        temp = round(random.uniform(20.0, 35.0), 2)
        hum = round(random.uniform(40.0, 80.0), 2)
        
        # Introduce an anomaly occasionally
        if random.random() < 0.1:
            temp = 45.0 # High temp anomaly
            print("Generating ANOMALY...")

        data = {
            "temperature": temp,
            "humidity": hum
        }
        json_data = json.dumps(data)
        
        # 2. Encrypt Data (Placeholder encryption)
        encrypted_payload = crypto.encrypt(json_data)
        
        # 3. Send to Server
        payload = {"payload": encrypted_payload}
        
        try:
            response = requests.post(SERVER_URL, json=payload)
            print(f"Sent: {data} | Status: {response.status_code} | Response: {response.json()}")
        except Exception as e:
            print(f"Error sending data: {e}")
            
        time.sleep(5)

if __name__ == "__main__":
    simulate_sensor()
