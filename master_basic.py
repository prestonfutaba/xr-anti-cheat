import mss
import numpy as np
import cv2
import time
from pynput import keyboard, mouse
import threading

last_input_time = time.time()

def on_input_event(*args):
    global last_input_time
    last_input_time = time.time()

def start_input_listeners():
    threading.Thread(target=lambda: keyboard.Listener(on_press=on_input_event).run(), daemon=True).start()
    threading.Thread(target=lambda: mouse.Listener(on_click=on_input_event, on_move=on_input_event).run(), daemon=True).start()

def capture_frame(monitor):
    sct = mss.mss()
    img = sct.grab(monitor)
    frame = np.array(img)
    return frame  # color frame

def frame_changed(prev_frame, new_frame, threshold=500000): 
    diff = cv2.absdiff(prev_frame, new_frame)
    gray = cv2.cvtColor(diff, cv2.COLOR_BGR2GRAY)
    score = np.sum(gray)
    print(f"Frame diff score: {score:.2f}")
    return score > threshold

def monitor(fps=20):
    sct = mss.mss()
    monitor_info = sct.monitors[1]
    screen_width = monitor_info['width']
    screen_height = monitor_info['height']

    # center region definition
    region_width = 640
    region_height = 360
    monitor = {
        "top": int((screen_height - region_height) / 2),
        "left": int((screen_width - region_width) / 2),
        "width": region_width,
        "height": region_height
    }

    delay = 1.0 / fps
    print(f"Monitoring center {region_width} x {region_height} at {fps} fps...")

    prev_frame = capture_frame(monitor)
    time.sleep(delay)

    while True:
        new_frame = capture_frame(monitor)
        if frame_changed(prev_frame, new_frame):
            no_input_duration = time.time() - last_input_time
            if no_input_duration > .2:
                print(f"!!! CHEAT DETECTED - Screen changed but no input for {no_input_duration:.2f}s !!!")
        prev_frame = new_frame
        time.sleep(delay)

if __name__ == "__main__":
    start_input_listeners()
    monitor(fps=20)
