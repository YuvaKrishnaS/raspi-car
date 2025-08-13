import serial
import RPi.GPIO as GPIO
import time

# Motor control pins
IN1 = 17
IN2 = 18
IN3 = 22
IN4 = 23

GPIO.setmode(GPIO.BCM)
GPIO.setup([IN1, IN2, IN3, IN4], GPIO.OUT)

def stop():
    GPIO.output([IN1, IN2, IN3, IN4], GPIO.LOW)
    print("Stopped")

def forward():
    GPIO.output(IN1, GPIO.HIGH)
    GPIO.output(IN2, GPIO.LOW)
    GPIO.output(IN3, GPIO.HIGH)
    GPIO.output(IN4, GPIO.LOW)
    print("Moving Forward")

def backward():
    GPIO.output(IN1, GPIO.LOW)
    GPIO.output(IN2, GPIO.HIGH)
    GPIO.output(IN3, GPIO.LOW)
    GPIO.output(IN4, GPIO.HIGH)
    print("Moving Backward")

def left():
    GPIO.output(IN1, GPIO.LOW)
    GPIO.output(IN2, GPIO.HIGH)
    GPIO.output(IN3, GPIO.HIGH)
    GPIO.output(IN4, GPIO.LOW)
    print("Turning Left")

def right():
    GPIO.output(IN1, GPIO.HIGH)
    GPIO.output(IN2, GPIO.LOW)
    GPIO.output(IN3, GPIO.LOW)
    GPIO.output(IN4, GPIO.HIGH)
    print("Turning Right")

try:
    ser = serial.Serial('/dev/serial0', 9600, timeout=1)
    print("Bluetooth ready. Waiting for command...")

    valid_commands = {
        b'F': forward,
        b'B': backward,
        b'L': left,
        b'R': right,
        b'S': stop
    }

    while True:
        if ser.in_waiting > 0:
            byte = ser.read(1)  # read 1 byte at a time
            if byte in valid_commands:
                valid_commands[byte]()
            else:
                print(f"Ignored unknown byte: {byte}")

except KeyboardInterrupt:
    print("Exiting...")

finally:
    stop()
    GPIO.cleanup()
