import RPi.GPIO as GPIO
import time

# Setup
motor_pins = {'in1': 17, 'in2': 18, 'in3': 22, 'in4': 23}

GPIO.setmode(GPIO.BCM)
for pin in motor_pins.values():
    GPIO.setup(pin, GPIO.OUT)
    GPIO.output(pin, False)

# Movement Functions
def forward(t):
    GPIO.output(motor_pins['in1'], True)
    GPIO.output(motor_pins['in2'], False)
    GPIO.output(motor_pins['in3'], True)
    GPIO.output(motor_pins['in4'], False)
    time.sleep(t)
    print('forward done')
    stop()

def backward(t):
    GPIO.output(motor_pins['in1'], False)
    GPIO.output(motor_pins['in2'], True)
    GPIO.output(motor_pins['in3'], False)
    GPIO.output(motor_pins['in4'], True)
    time.sleep(t)
    print('back done')
    stop()

def left(t):
    GPIO.output(motor_pins['in1'], False)
    GPIO.output(motor_pins['in2'], True)
    GPIO.output(motor_pins['in3'], True)
    GPIO.output(motor_pins['in4'], False)
    time.sleep(t)
    print('left done')
    stop()

def right(t):
    GPIO.output(motor_pins['in1'], True)
    GPIO.output(motor_pins['in2'], False)
    GPIO.output(motor_pins['in3'], False)
    GPIO.output(motor_pins['in4'], True)
    time.sleep(t)
    print('right done')
    stop()

def stop():
    for pin in motor_pins.values():
        GPIO.output(pin, False)

# Test movement
try:
    forward(2)
    backward(2)
    left(1)
    right(1)
finally:
    stop()
    GPIO.cleanup()
