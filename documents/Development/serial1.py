# pylint: disable=E0401,W0613,W0621,W0718,R0801

"""Serial port reader and sender."""

import time
import sys
import serial
import requests


def read_from_serial(port, baudrate):
    """Read data from serial port and send to server."""
    while True:
        try:
            with serial.Serial(port, baudrate, timeout=1) as ser:
                print(f"Connected to {port} at {baudrate} baud.")
                sys.stdout.flush()
                time.sleep(2)
                while True:
                    if ser.in_waiting:
                        data = ser.read_until().decode("utf-8").rstrip()
                        print(f"Recevied Value: {data}")
                        sys.stdout.flush()
                        send_data = {"data_resp": data}
                        response = requests.post(
                            "http://10.17.19.44:8018/rs232-data/",
                            json=send_data,
                            timeout=10,
                        )
                        if not response.status_code == 201:
                            print(f"Error in POST request: {response.content}")
                            sys.stdout.flush()
                            time.sleep(0.1)
                        if response.status_code == 201:
                            print("Data sent to Server.")
                            sys.stdout.flush()
                            time.sleep(0.1)
                    else:
                        time.sleep(0.1)

        except serial.SerialException as e:
            print(f"Serial exception: {e}. Retrying in 5 seconds...")
            sys.stdout.flush()
            time.sleep(5)
        except requests.RequestException as e:
            print(f"Network error during POST request: {e}. Retrying in 5 seconds...")
            sys.stdout.flush()
            time.sleep(5)
        except Exception as e:
            print(f"An unexpected error occurred: {e}. Retrying in 5 seconds...")
            sys.stdout.flush()
            time.sleep(5)


if __name__ == "__main__":
    port = "/dev/ttyUSB0"
    baudrate = 9600
    read_from_serial(port, baudrate)
