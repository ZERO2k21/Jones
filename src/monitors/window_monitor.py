import time
import threading
import ctypes
from collections import Counter

class WindowMonitor:
    def __init__(self):
        self.running = False
        self.active_windows = Counter()
        self.lock = threading.Lock()
        self.thread = None

    def start(self):
        self.running = True
        self.thread = threading.Thread(target=self._monitor_loop)
        self.thread.start()

    def stop(self):
        self.running = False
        if self.thread:
            self.thread.join()

    def _get_active_window_title(self):
        hwnd = ctypes.windll.user32.GetForegroundWindow()
        length = ctypes.windll.user32.GetWindowTextLengthW(hwnd)
        buff = ctypes.create_unicode_buffer(length + 1)
        ctypes.windll.user32.GetWindowTextW(hwnd, buff, length + 1)
        return buff.value

    def _monitor_loop(self):
        while self.running:
            title = self._get_active_window_title()
            if title:
                with self.lock:
                    self.active_windows[title] += 1
            time.sleep(5) # Check every 5 seconds

    def get_most_active_window(self):
        with self.lock:
            if not self.active_windows:
                return "Unknown"
            most_common = self.active_windows.most_common(1)
            # Reset counter after reading to track "current" focus
            self.active_windows.clear()
            return most_common[0][0]
