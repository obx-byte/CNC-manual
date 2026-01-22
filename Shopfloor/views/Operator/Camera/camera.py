import socket
import threading
import cv2
import requests

paused = False
last_value = None
lock = threading.Lock()
socket_running = False
socket_thread = None
LAST_SOCKET_DATA = None
camera_lock = threading.Lock()
cap = cv2.VideoCapture(r"C:\Users\v.hariharasudhan\Pictures\ticket\gear.mp4")


cv2.setNumThreads(1)
cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)


# def get_frame():
#     with camera_lock:
#         ret, frame = cap.read()
#         if not ret:
#             return None
#         return frame


def get_frame():
    with camera_lock:
        ret, frame = cap.read()
      
        if not ret:
            cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
            ret, frame = cap.read()
            if not ret:
                return None

        return frame


""" TCP Socket Data Handling """


def send_tcp_socket(HOST="192.168.54.178", PORT=5000):
    global LAST_SOCKET_DATA
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    sock.bind((HOST, PORT))
    sock.listen(1)

    conn, addr = sock.accept()
    print("Connected:", addr)

    global paused, last_value

    while True:
        with lock:
            if not paused:
                conn.sendall(b"M")
                data = conn.recv(4096)
                if not data:
                    break
                value = data.decode().strip()
                LAST_SOCKET_DATA = value

                requests.post(
                    "http://127.0.0.1:8000/camera/data",
                    json={"data": LAST_SOCKET_DATA},
                    timeout=2,
                )


def start_socket_once():
    global socket_thread

    if socket_thread is None or not socket_thread.is_alive():
        socket_thread = threading.Thread(target=send_tcp_socket, daemon=True)
        socket_thread.start()
        print("Socket started")
    else:
        print("Socket already running")
