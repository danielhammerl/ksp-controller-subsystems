import network
import socket
import time

from env import ssid, password

time.sleep(2)

wlan = network.WLAN(network.STA_IF)
wlan.active(True)
wlan.connect(ssid, password)

while not wlan.isconnected():
    time.sleep(1)

SERVER_IP = "192.168.178.73"
SERVER_PORT = 12800

sock = None

while True:
    try:
        if sock is None:
            sock = socket.socket()
            sock.settimeout(5)
            sock.connect((SERVER_IP, SERVER_PORT))
            print("Verbunden")

        try:

            sock.send(b"Hallo Server")

            data = sock.recv(1024)
            if data:
                print("Empfangen:", data)
        except OSError:
            print("Keine Daten oder Verbindung verloren")
            sock.close()
            sock = None

        time.sleep(0.1)
    except Exception as e:
        print("Fehler:", e)
        if sock:
            sock.close()
            sock = None
        time.sleep(2)
