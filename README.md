# Security Project - Flask Server & Dashboard

This project implements a Flask web server for a Raspberry Pi security system. It controls GPIO pins, receives encrypted sensor data (DHT22), checks for anomalies using an ML model, and exposes data for a Grafana dashboard.

## Project Structure

- `app.py`: Main Flask application.
- `ml_model.py`: Placeholder for the Machine Learning model (to be filled by friends).
- `ascon_crypto.py`: Placeholder for ASCON encryption/decryption (to be filled by friends).
- `templates/index.html`: Web dashboard interface.
- `test_sensor.py`: A script to simulate a sensor sending encrypted data.

## Setup

1.  **Install Dependencies:**
    ```bash
    pip install -r requirements.txt
    ```
    *Note: On Windows, `RPi.GPIO` will be mocked. On Raspberry Pi, ensure it is installed.*

2.  **Run the Server:**
    ```bash
    python app.py
    ```
    The server will start at `http://0.0.0.0:5000`.

## Grafana Integration

To visualize the data in Grafana:

1.  **Install Grafana** on your Raspberry Pi or another machine.
2.  **Install the "Infinity" or "JSON" Datasource Plugin** in Grafana.
3.  **Add a Datasource:**
    -   Type: Infinity / JSON
    -   URL: `http://<RASPBERRY_PI_IP>:5000/metrics`
4.  **Create a Dashboard:**
    -   Add a panel.
    -   Select the datasource.
    -   Parse the JSON to visualize `temperature` and `humidity` over time.

## API Endpoints

-   `GET /`: Web Dashboard.
-   `GET /<pin>/<action>`: Control GPIO (e.g., `/23/on`).
-   `POST /api/sensor`: Receive encrypted sensor data.
    -   Payload: `{"payload": "<encrypted_hex_string>"}`
-   `GET /metrics`: Returns sensor history in JSON format.

## Development Notes

-   **ML Model:** Edit `ml_model.py` to implement the actual anomaly detection logic.
-   **Encryption:** Edit `ascon_crypto.py` to implement the actual ASCON encryption/decryption using the `ascon` library.
