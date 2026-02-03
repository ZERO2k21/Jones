import time
import threading
import numpy as np
from pynput import keyboard, mouse
from collections import deque

class InputMonitor:
    def __init__(self, history_size=100):
        self.history_size = history_size
        
        # Keystroke Data
        self.flight_times = deque(maxlen=history_size)
        self.last_key_time = None
        self.key_listener = None
        
        # Cursor Data
        self.cursor_positions = deque(maxlen=history_size)
        self.mouse_listener = None
        self.last_pos = (0, 0)
        
        # Thread control
        self.running = False
        self.lock = threading.Lock()

    def start(self):
        self.running = True
        self.last_key_time = time.time()
        
        # Start Listeners
        self.key_listener = keyboard.Listener(on_press=self.on_press)
        self.mouse_listener = mouse.Listener(on_move=self.on_move)
        
        self.key_listener.start()
        self.mouse_listener.start()
        
        # Start sampling thread for cursor if needed, but on_move is event based.
        # For jitter, we might want periodic sampling, but event-based is fine for now.

    def stop(self):
        self.running = False
        if self.key_listener:
            self.key_listener.stop()
        if self.mouse_listener:
            self.mouse_listener.stop()

    def on_press(self, key):
        current_time = time.time()
        with self.lock:
            if self.last_key_time:
                flight_time = current_time - self.last_key_time
                # Filter out unreasonably long pauses (e.g., > 2 seconds) which are just breaks, not typing rhythm
                if flight_time < 2.0:
                    self.flight_times.append(flight_time)
            self.last_key_time = current_time

    def on_move(self, x, y):
        # We don't want to log every single pixel move, maybe throttle?
        # For now, let's just log.
        with self.lock:
            self.cursor_positions.append((x, y))
            self.last_pos = (x, y)

    def get_keystroke_data(self):
        with self.lock:
            return list(self.flight_times)

    def get_cursor_data(self):
        with self.lock:
            return list(self.cursor_positions)
