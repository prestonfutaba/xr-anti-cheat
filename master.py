import mss
import numpy as np
import cv2
import time
from pynput import keyboard, mouse
import threading

#Tracks last input time from user
last_input_time = time.time()

#Input detection
def on_input_event(*args):
    global last_input_time
    last_input_time = time.time()

def start_input_listeners():
    threading.Thread(target=lambda: keyboard.Listener(on_press=on_input_event).run(), daemon=True).start()
    threading.Thread(target=lambda: mouse.Listener(on_click=on_input_event, on_move=on_input_event).run(), daemon=True).start()

#Frame capture
def capture_frame(monitor):
    sct = mss.mss()
    img = sct.grab(monitor)
    frame = np.array(img)
    return frame  # color frame

#Frame diff
def frame_changed(prev_frame, new_frame, threshold=500000): #change threshold param?
    diff = cv2.absdiff(prev_frame, new_frame)
    gray = cv2.cvtColor(diff, cv2.COLOR_BGR2GRAY)
    score = np.sum(gray)
    print(f"Frame diff score: {score:.2f}")
    return score > threshold

#Main monitoring loop
def monitor(fps=20):
    sct = mss.mss()
    monitor_info = sct.monitors[1]
    screen_width = 2560 #My monitor is 2k resolution
    screen_height = 1440

    #Center region
    region_width = 640
    region_height = 360
    monitor = {
        "top": int  ((screen_height - region_height) / 2),
        "left": int((screen_width - region_width) / 2),
        "width": region_width,
        "height": region_height
    }

    delay = 1.0 / fps
    print(f"Starting monitoring, center {region_width}x{region_height} at {fps} FPS...")

    prev_frame = capture_frame(monitor)
    time.sleep(delay)

    suspicion_score = 0
    suspicion_threshold = 5

    while True:
        new_frame = capture_frame(monitor)
        if frame_changed(prev_frame, new_frame):
            no_input_duration = time.time() - last_input_time
            if no_input_duration > 3:
                suspicion_score += 1
                print(f"Suspicion score increased to {suspicion_score} (no input for {no_input_duration:.1f}s)")
            else:
                suspicion_score = max(0, suspicion_score - 1)
                print(f"Input detected. Suspicion score: {suspicion_score}")
        else:
            if suspicion_score > 0:
                suspicion_score -= 1
                print(f"No screen change. Suspicion score: {suspicion_score}")

        if suspicion_score >= suspicion_threshold:
            print("\n")
            print("!!! CHEATER DETECTED !!!")
            print(f"Suspicion score reached {suspicion_score} — possible bot or replay.")
            print("\n")
            suspicion_score = 0  #reset after alert

        prev_frame = new_frame
        time.sleep(delay)

if __name__ == "__main__":
    start_input_listeners()
    monitor(fps=20)  #can adjust FPS here
