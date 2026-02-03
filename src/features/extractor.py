import numpy as np
from scipy.stats import entropy

class FeatureExtractor:
    @staticmethod
    def calculate_shannon_entropy(data, bins=10):
        """Calculates Shannon Entropy of a data array."""
        if data is None or len(data) < 2:
            return 0.0
        
        # Create histogram
        hist, bin_edges = np.histogram(data, bins=bins, density=True)
        # Normalize
        hist = hist / np.sum(hist)
        # Calculate entropy (scipy handles log(0) gracefully usually, but let's be safe)
        return entropy(hist)

    @staticmethod
    def calculate_cursor_jitter(positions):
        """Calculates Mean Squared Displacement (MSD) or similar jitter metric."""
        if positions is None or len(positions) < 2:
            return 0.0
        
        # Convert to numpy array
        pos_arr = np.array(positions)
        
        # Calculate distances between consecutive points
        diffs = np.diff(pos_arr, axis=0)
        distances = np.linalg.norm(diffs, axis=1)
        
        # Jitter could be defined as the variance of these micro-movements
        # or just the mean speed if we assume "shaky" means lots of small fast moves.
        # Let's use variance of speed (distance/time is implied event-based)
        
        return np.var(distances)

    @staticmethod
    def calculate_idle_time_ratio(flight_times, threshold=1.0):
        """Calculates ratio of time spent 'idle' vs typing."""
        if not flight_times:
            return 0.0
        
        arr = np.array(flight_times)
        idle_count = np.sum(arr > threshold)
        return idle_count / len(arr)
