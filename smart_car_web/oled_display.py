import socket
from time import sleep
from board import SCL, SDA
import busio
from PIL import Image, ImageDraw, ImageFont
import adafruit_ssd1306

# Initialize OLED
i2c = busio.I2C(SCL, SDA)
display = adafruit_ssd1306.SSD1306_I2C(128, 64, i2c)
display.fill(0)
display.show()

width = display.width
height = display.height
image = Image.new("1", (width, height))
draw = ImageDraw.Draw(image)
font = ImageFont.load_default()

def get_ip():
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except:
        return "No IP Found"

def show_ip_and_status(status_msg=""):
    ip = get_ip()
    draw.rectangle((0, 0, width, height), outline=0, fill=0)
    draw.text((0, 0), "Smart Car", font=font, fill=255)
    draw.text((0, 16), f"IP: {ip}", font=font, fill=255)
    draw.text((0, 32), f"Status: {status_msg}", font=font, fill=255)
    display.image(image)
    display.show()

def show_speed_and_direction(speed=0, direction="stop"):
    ip = get_ip()
    draw.rectangle((0, 0, width, height), outline=0, fill=0)
    draw.text((0, 0), "Smart Car", font=font, fill=255)
    draw.text((0, 16), f"IP: {ip}", font=font, fill=255)
    draw.text((0, 32), f"Speed: {speed}%", font=font, fill=255)
    draw.text((0, 48), f"Dir: {direction}", font=font, fill=255)
    display.image(image)
    display.show()

def show_wifi_status(msg):
    ip = get_ip()
    draw.rectangle((0, 0, width, height), outline=0, fill=0)
    draw.text((0, 0), "Smart Car", font=font, fill=255)
    draw.text((0, 16), f"IP: {ip}", font=font, fill=255)
    draw.text((0, 32), f"WiFi: {msg}", font=font, fill=255)
    display.image(image)
    display.show()
