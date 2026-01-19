# pylint: disable=E0401,W0613,W0621,W0718
"""Serial port reader and data sender."""

import datetime
import signal
import sys
import time

import requests
import serial


def log(message, level="INFO"):
    """Log messages with timestamp and level."""
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"[{timestamp}] [{level}] {message}")
    sys.stdout.flush()


def signal_handler(sig, frame):
    """Handle graceful shutdown signals."""
    log("Graceful shutdown initiated.", level="INFO")
    sys.exit(0)


signal.signal(signal.SIGINT, signal_handler)
signal.signal(signal.SIGTERM, signal_handler)

retry_interval = 5


def read_from_serial(port, baudrate):
    """Read data from serial port and send to server."""
    while True:
        try:
            with serial.Serial(port, baudrate, timeout=1) as ser:
                log(f"Connected to {port} at {baudrate} baud.", level="INFO")
                time.sleep(2)
                while True:
                    if ser.in_waiting:
                        raw_data = (
                            ser.read_until().decode("utf-8", errors="ignore").strip()
                        )
                        if raw_data and raw_data.isprintable():
                            log(f"Received Value: {raw_data}", level="INFO")
                            processed_data = [
                                s.strip() for s in raw_data.split(",") if s.strip()
                            ]
                            send_data = {"data_resp": processed_data}
                            try:
                                response = requests.post(
                                    "https://devsfqa.lgbportal.co.in/rs232_data/",
                                    json=send_data,
                                    timeout=10,
                                )
                                if response.status_code == 201:
                                    try:
                                        resp_json = response.json()
                                        if resp_json.get("created"):
                                            log(
                                                "Data accepted by server"
                                                f": {resp_json['data_resp']}",
                                                level="INFO",
                                            )
                                        else:
                                            log(
                                                f"Server response missing 'created': {resp_json}",
                                                level="WARNING",
                                            )
                                    except Exception as e:
                                        log(
                                            f"Error decoding response JSON: {e}",
                                            level="ERROR",
                                        )
                                else:
                                    log(
                                        f"Error from server: {response.status_code} "
                                        f"- {response.content}",
                                        level="ERROR",
                                    )
                            except requests.RequestException as e:
                                log(
                                    f"Network error during POST request: {e}",
                                    level="ERROR",
                                )
                            time.sleep(0.1)
                        else:
                            log("Invalid or empty data received.", level="WARNING")
                    else:
                        time.sleep(0.1)

        except serial.SerialException as e:
            log(
                f"Serial exception: {e}. Retrying in {retry_interval} seconds...",
                level="ERROR",
            )
            time.sleep(retry_interval)
        except Exception as e:
            log(
                f"Unexpected error: {e}. Retrying in {retry_interval} seconds...",
                level="ERROR",
            )
            time.sleep(retry_interval)


if __name__ == "__main__":
    port = "/dev/ttyUSB0"
    baudrate = 9600
    read_from_serial(port, baudrate)
