# pylint: disable=E0401,W0613,W0621,W0718,R0801
"""To get the TCP client to send data to the Django server."""

import socket
import threading
from datetime import datetime

import requests

HOST = "10.100.6.112"
PORT = 5000


def log(message, level="INFO"):
    """Simple logger function."""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"[{timestamp}] [{level}] {message}")


def recieveMessage(client_socket):
    """Receive messages from the client and send processed data to Django server."""
    while True:
        try:
            message = client_socket.recv(1024).decode()
            if message:
                timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                print(f"[{timestamp}] [server] Raw message: {message}")

                # Extract specific value
                parts = message.strip().split(",")
                if len(parts) >= 6:
                    processed_data = parts[5]

                    send_data = {"data_resp": processed_data}
                    try:
                        response = requests.post(
                            "https://devsfqa.lgbportal.co.in/rs232_data/",
                            json=send_data,
                            timeout=10,
                        )
                        if response.status_code == 201:
                            resp_json = response.json()
                            if resp_json.get("created"):
                                log(
                                    f"Data accepted by server: {resp_json['data_resp']}",
                                    level="INFO",
                                )
                            else:
                                log(f"Server response: {resp_json}", level="WARNING")
                        else:
                            log(
                                f"Server error: {response.status_code} - {response.content}",
                                level="ERROR",
                            )
                    except requests.RequestException as e:
                        log(f"Network error during POST request: {e}", level="ERROR")
                else:
                    log(f"Invalid message format: {message}", level="WARNING")
            else:
                break
        except Exception as e:
            log(f"Socket receive error: {e}", level="ERROR")
            break


def StartClient():
    client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    client.connect((HOST, PORT))
    print(f"Connected to server at {HOST}:{PORT}")

    recieveThread = threading.Thread(target=recieveMessage, args=(client,))
    recieveThread.daemon = True  # Daemonize thread to exit when main program exits
    recieveThread.start()

    while True:
        message = input()
        if message.lower() == "exit":
            print("[*] Disconnected From Server.")
            break
        client.send(message.encode())

    client.close()


if __name__ == "__main__":
    StartClient()
