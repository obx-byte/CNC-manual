# pylint: disable=E0401,W0613,W0621,W0718,R0801
"""Serial port reader and data sender."""

import time
import signal
import sys
import datetime
import serial
import requests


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
                        data = ser.read_until().decode("utf-8").rstrip()
                        if data and data.isprintable():
                            log(f"Received Value: {data}", level="INFO")
                            send_data = {"data_resp": data}
                            try:
                                response = requests.post(
                                    "https://sfqa.lgbportal.co.in/rs232-data/",
                                    json=send_data,
                                    timeout=10,
                                )
                                if response.status_code == 201:
                                    log("Data sent to server.", level="INFO")
                                else:
                                    log(
                                        f"Error in POST request: {response.content}",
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
                f"An unexpected error occurred: {e}. Retrying in {retry_interval} seconds...",
                level="ERROR",
            )
            time.sleep(retry_interval)


if __name__ == "__main__":
    port = "/dev/ttyUSB0"
    baudrate = 9600
    read_from_serial(port, baudrate)
