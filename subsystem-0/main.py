import network
import socket
import time
import struct
from machine import Pin, SPI
import max7219_8digit

from env import ssid, password


def get_altitude(altitude):
    """
    Convert altitude to a formatted string with scientific notation.

    Args:
        altitude (int): Altitude value as unsigned integer

    Returns:
        str: Formatted altitude string
    """
    exponent = 0  # 0 for meters, 3 for kilometers, 6 for megameters, ...

    while altitude > 1000000:
        if exponent < 7:
            exponent += 3
            altitude //= 1000  # Integer division
        else:
            exponent += 1
            altitude //= 10

    if exponent <= 9:
        return f"{altitude}E{exponent}"
    else:
        return "EEEEEEEE"

spi0 = SPI(0, baudrate=10000000, polarity=1, phase=0, sck=Pin(2), mosi=Pin(3))

display = max7219_8digit.Display(spi0, Pin(5, Pin.OUT), intensity=5)

time.sleep(2)

wlan = network.WLAN(network.STA_IF)
wlan.active(True)
wlan.connect(ssid, password)

actionGroup0Button = Pin(14, Pin.IN, Pin.PULL_UP)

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
            data = bytes([1 if actionGroup0Button.value() == 0 else 0])
            sock.send(data)


            data = sock.recv(8)
            if data:
                print(actionGroup0Button.value())
                altitude = struct.unpack('>d', data[:8])[0]
                #print("Altitude:", altitude, "m")
                display.write_to_buffer(get_altitude(int(altitude)))
                display.display()
            else:
                display.write_to_buffer("EEEEEEEE")
                display.display()
        except OSError:
            print("Verbindung geschlossen")
            sock.close()
            sock = None

        time.sleep(0.1)
    except Exception as e:
        print("Fehler:", e)
        if sock:
            sock.close()
            sock = None
        time.sleep(2)
