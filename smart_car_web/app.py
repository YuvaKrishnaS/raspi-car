from flask import Flask, render_template, request, Response
import RPi.GPIO as GPIO
from stream.camera import VideoCamera, cleanup_camera

import board
import digitalio
import adafruit_ssd1306
import socket
from PIL import Image, ImageDraw, ImageFont

app = Flask(__name__)

# GPIO Pin Definitions
IN1 = 17
IN2 = 18
IN3 = 22
IN4 = 23
ENA = 24
ENB = 25

GPIO.setmode(GPIO.BCM)
GPIO.setup([IN1, IN2, IN3, IN4, ENA, ENB], GPIO.OUT)

# PWM setup
pwm_left = GPIO.PWM(ENA, 1000)
pwm_right = GPIO.PWM(ENB, 1000)
pwm_left.start(50)
pwm_right.start(50)

current_speed = 50

def update_speed(speed):
    global current_speed
    current_speed = speed
    pwm_left.ChangeDutyCycle(speed)
    pwm_right.ChangeDutyCycle(speed)

# Movement
def forward():
    GPIO.output(IN1, 1)
    GPIO.output(IN2, 0)
    GPIO.output(IN3, 1)
    GPIO.output(IN4, 0)

def backward():
    GPIO.output(IN1, 0)
    GPIO.output(IN2, 1)
    GPIO.output(IN3, 0)
    GPIO.output(IN4, 1)

def left():
    GPIO.output(IN1, 0)
    GPIO.output(IN2, 1)
    GPIO.output(IN3, 1)
    GPIO.output(IN4, 0)

def right():
    GPIO.output(IN1, 1)
    GPIO.output(IN2, 0)
    GPIO.output(IN3, 0)
    GPIO.output(IN4, 1)

def stop():
    GPIO.output(IN1, 0)
    GPIO.output(IN2, 0)
    GPIO.output(IN3, 0)
    GPIO.output(IN4, 0)

# OLED Setup
i2c = board.I2C()
display = adafruit_ssd1306.SSD1306_I2C(128, 32, i2c)
display.fill(0)
display.show()

image = Image.new("1", (display.width, display.height))
draw = ImageDraw.Draw(image)
font = ImageFont.load_default()

def get_ip_address():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
    except Exception:
        ip = "No IP"
    finally:
        s.close()
    return ip

def show_ip_on_display():
    draw.rectangle((0, 0, display.width, display.height), outline=0, fill=0)
    ip = get_ip_address()
    draw.text((0, 12), f"IP: {ip}", font=font, fill=255)
    display.image(image)
    display.show()

# Show IP once on boot
show_ip_on_display()

@app.route('/')
def index():
    return render_template('index.html', speed=current_speed)

@app.route('/move', methods=['POST'])
def move_car():
    direction = request.form.get('direction')
    if direction == 'forward':
        forward()
    elif direction == 'backward':
        backward()
    elif direction == 'left':
        left()
    elif direction == 'right':
        right()
    elif direction == 'stop':
        stop()
    return '', 204

@app.route('/speed', methods=['POST'])
def speed():
    speed_value = int(request.form.get('speed'))
    update_speed(speed_value)
    return '', 204

@app.route('/video_feed')
def video_feed():
    return Response(VideoCamera().get_frames(),
                    mimetype='multipart/x-mixed-replace; boundary=frame')

if __name__ == '__main__':
    try:
        _ = VideoCamera()  # Initialize camera
        app.run(host='0.0.0.0', port=5000, debug=False)
    except Exception as e:
        print(f"Flask app error: {e}")
    finally:
        print("Cleaning up...")
        pwm_left.stop()
        pwm_right.stop()
        GPIO.cleanup()
        cleanup_camera()
        display.fill(0)
        display.show()
        print("Cleanup complete.")
