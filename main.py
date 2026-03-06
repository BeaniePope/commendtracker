import sys
import time
import re
import cv2
import numpy as np
import mss
import pytesseract
import subprocess

pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"


monitor = {
    "top": 0,
    "left": 0,
    "width": 600,
    "height": 200
}

commend_count = 0

f = open(r"C:\Users\$env:username\AppData\Local\commendtracker\commends.txt", "wt")


def process_exists(process_name):
    call = 'TASKLIST', '/FI', f'imagename eq {process_name}'
    output = subprocess.check_output(call).decode()
    last_line = output.strip().split('\r\n')[-1]
    return last_line.lower().startswith(process_name.lower())

if not process_exists("War-Win64-Shipping"):
    sys.exit(0)

seen_messages = set()

pattern = re.compile(r"(.*) commended you", re.IGNORECASE)

def preprocess(img):
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    _, thresh = cv2.threshold(gray, 150, 255, cv2.THRESH_BINARY)
    return thresh


def extract_messages(text):
    return [line.strip() for line in text.split("\n") if line.strip()]


def main():
    global commend_count

    with mss.mss() as sct:
        print("Tracking commend messages...")


        while process_exists('War-Win64-Shipping'):
            screenshot = sct.grab(monitor)
            img = np.array(screenshot)
            cv2.imshow('War-Win64-Shipping', img)

            processed = preprocess(img)
            text = pytesseract.image_to_string(processed)

            for line in extract_messages(text):
                match = pattern.search(line)
                if not match:
                    continue

                message = match.group(0)
                if message in seen_messages:
                    continue

                seen_messages.add(message)
                commend_count += 1

                print(f"Commend detected: {message}")
                print(f"Total commends: {commend_count}")

            time.sleep(1)

        f.write(str(commend_count))