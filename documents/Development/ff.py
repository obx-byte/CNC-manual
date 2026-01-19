#pylint: disable=E0401,W0613,W0621,W0718
"""Serial port reader with auto encoding detection (prints to terminal only)."""

import time
import signal
import sys
import datetime
import serial
import requests
import chardet # pip install chardet


def log(message, level="INFO"):
    """Log messages with timestamp and level, safe for non-UTF8 content."""
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    try:
        print(f"[{timestamp}] [{level}] {message}")
    except Exception:
        safe_msg = "".join(ch for ch in str(message) if ch.isprintable())
        print(f"[{timestamp}] [{level}] {safe_msg}")
    sys.stdout.flush()


def signal_handler(sig, frame):
    """Handle graceful shutdown signals."""
    log("Graceful shutdown initiated.", level="INFO")
    sys.exit(0)


signal.signal(signal.SIGINT, signal_handler)
signal.signal(signal.SIGTERM, signal_handler)

retry_interval = 5


def decode_with_fallback(raw_bytes):
    """Try to detect encoding, fall back to latin-1."""
    if not raw_bytes:
        return ""
    try:
        detection = chardet.detect(raw_bytes)
        enc = detection.get("encoding") or "utf-8"
        conf = detection.get("confidence", 0)
        try:
            decoded = raw_bytes.decode(enc, errors="ignore").strip()
            log(f"Decoded using {enc} (confidence {conf:.2f})", level="DEBUG")
            return decoded
        except UnicodeDecodeError:
            decoded = raw_bytes.decode("latin-1", errors="ignore").strip()
            log("UTF-8 or detected encoding failed, used latin-1", level="WARNING")
            return decoded
    except Exception as e:
        log(f"Encoding detection failed: {e}", level="ERROR")
        return raw_bytes.decode("latin-1", errors="ignore").strip()


def read_from_serial(port, baudrate):
    """Read data from serial port and print to terminal."""
    while True:
        try:
            with serial.Serial(port, baudrate, timeout=1) as ser:
                log(f"Connected to {port} at {baudrate} baud.", level="INFO")
                time.sleep(2)
                while True:
                    try:
                        raw_bytes = ser.read_until()
                        if not raw_bytes:
                            time.sleep(0.1)
                            continue

                        raw_data = decode_with_fallback(raw_bytes)

                        if raw_data:
                            log(f"Received Value: {raw_data}", level="INFO")
                            processed_data = [
                                s.strip() for s in raw_data.split(",") if s.strip()
                            ]
                            send_data = {"data_resp": processed_data}
                            try:
                                response = requests.post(
                                    "http://10.17.19.44:8013/rs232_data/",
                                    json=send_data,
                                    timeout=10,
                                )
                                if response.status_code == 201:
                                    try:
                                        resp_json = response.json()
                                        if resp_json.get("created"):
                                            log(
                                                "Data accepted by server "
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

                    except Exception as e:
                        log(f"Inner read loop error: {e}", level="ERROR")
                        continue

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
    port = "/dev/ttyUSB0" # Change this to match your device
    baudrate = 9600
    read_from_serial(port, baudrate)
