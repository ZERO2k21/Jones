import sounddevice as sd
import numpy as np
import threading
import time

class AmbientMonitor:
    def __init__(self, sample_rate=44100, duration=1.0):
        self.sample_rate = sample_rate
        self.duration = duration
        self.running = False
        self.lock = threading.Lock()
        self.current_rms = 0.0

    def start(self):
        self.running = True
        self.thread = threading.Thread(target=self._monitor_loop)
        self.thread.start()

    def stop(self):
        self.running = False
        if hasattr(self, 'thread'):
            self.thread.join()

    def _monitor_loop(self):
        while self.running:
            try:
                # Record a short chunk
                recording = sd.rec(int(self.duration * self.sample_rate), 
                                   samplerate=self.sample_rate, channels=1, dtype='float32')
                sd.wait()
                
                # Calculate RMS
                rms = np.sqrt(np.mean(recording**2))
                
                with self.lock:
                    self.current_rms = rms
                
                # Sleep a bit to not hog the mic? Or continuous?
                # Let's sleep 5 seconds to be "lightweight"
                time.sleep(5)
            except Exception as e:
                print(f"Error in AmbientMonitor: {e}")
                time.sleep(5)

    def get_noise_level(self):
        with self.lock:
            # Convert to dB roughly (reference 1.0)
            if self.current_rms > 0:
                return 20 * np.log10(self.current_rms)
            return -100.0 # Silence
