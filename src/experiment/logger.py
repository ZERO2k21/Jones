import csv
import time
import os

class ExperimentLogger:
    def __init__(self, filename="experiment_data.csv"):
        self.filename = filename
        self.headers = [
            "Timestamp", "Mode", "Entropy", "Jitter", "Noise_dB", 
            "Time_Since_Break", "Active_Window", "Posture", 
            "Action_Proposed", "User_Feedback"
        ]
        self._init_file()

    def _init_file(self):
        if not os.path.exists(self.filename):
            with open(self.filename, "w", newline="") as f:
                writer = csv.writer(f)
                writer.writerow(self.headers)

    def log_step(self, mode, features, active_window, posture, action, feedback="None"):
        """
        Logs a single time step.
        Features: [Entropy, Jitter, Noise, Time]
        """
        timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
        entropy, jitter, noise, time_since = features
        
        row = [
            timestamp, mode, 
            f"{entropy:.4f}", f"{jitter:.4f}", f"{noise:.2f}", f"{time_since:.2f}",
            active_window, posture, action, feedback
        ]
        
        with open(self.filename, "a", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(row)
