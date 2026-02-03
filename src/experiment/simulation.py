import time
import random
import numpy as np
import sys
import os

# Add project root to path to ensure imports work
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../../")))

from src.agent.rl_agent import RLAgent
from src.features.extractor import FeatureExtractor
from src.experiment.logger import ExperimentLogger

class MockInputMonitor:
    def __init__(self):
        self.fatigue_level = 0.0 # 0.0 to 1.0

    def get_keystroke_data(self):
        # Simulate keystrokes. Higher fatigue -> more erratic intervals (higher entropy)
        base_interval = 0.15
        variability = 0.05 + (self.fatigue_level * 0.2) # Fatigue increases variability
        
        # Generate 50 keystrokes
        intervals = np.random.normal(base_interval, variability, 50)
        intervals = np.abs(intervals) # Time must be positive
        return intervals

    def get_cursor_data(self):
        # Simulate cursor movement. Higher fatigue -> more jitter
        # Generate random walk
        steps = 100
        jitter_magnitude = 1.0 + (self.fatigue_level * 5.0)
        
        # Create a path
        x, y = 0, 0
        path = []
        for _ in range(steps):
            dx = np.random.normal(0, jitter_magnitude)
            dy = np.random.normal(0, jitter_magnitude)
            x += dx
            y += dy
            path.append((x, y))
            
        return path

class MockPostureMonitor:
    def __init__(self):
        self.posture = "Good"
    
    def update(self, fatigue):
        # Higher fatigue -> higher chance of slouching
        if random.random() < (fatigue * 0.8):
            self.posture = "Slouching"
        else:
            self.posture = "Good"
            
    def get_posture_data(self):
        # Returns status, score
        score = 0.9 if self.posture == "Good" else 0.4
        return self.posture, score

class SimulatedUser:
    def __init__(self):
        self.fatigue = 0.1 # Start fresh
        self.time_working = 0
        self.input_monitor = MockInputMonitor()
        self.posture_monitor = MockPostureMonitor()
        
    def step(self, minutes=1):
        self.time_working += minutes
        
        # Natural fatigue accumulation
        # Fatigue grows faster if slouching
        rate = 0.005 if self.posture_monitor.posture == "Good" else 0.008
        self.fatigue = min(1.0, self.fatigue + rate)
        
        # Update monitors
        self.input_monitor.fatigue_level = self.fatigue
        self.posture_monitor.update(self.fatigue)
        
    def take_break(self, action_type):
        # Interventions reduce fatigue
        reduction = 0.0
        if action_type == "Eye Rest":
            reduction = 0.15
        elif action_type == "Stretch":
            reduction = 0.25
        elif action_type == "Hydrate":
            reduction = 0.10
        elif action_type == "Posture Check":
            self.posture_monitor.posture = "Good"
            reduction = 0.05
            
        self.fatigue = max(0.0, self.fatigue - reduction)
        self.time_working = 0 # Reset continuous work time (simplification)

def run_simulation(mode="rl", duration_hours=8, filename="simulation_data.csv"):
    print(f"Starting Simulation: Mode={mode}, Duration={duration_hours}h")
    
    # Initialize Real System Components
    agent = RLAgent() # Real Agent
    logger = ExperimentLogger(filename=filename) # Real Logger
    
    # Initialize Simulated User
    user = SimulatedUser()
    
    # Simulation Loop (1 minute steps)
    steps = duration_hours * 60
    last_break_time = 0
    
    for step in range(steps):
        # 1. User acts (Simulated)
        user.step()
        
        # 2. System Monitors (Mocked inputs based on User state)
        keystrokes = user.input_monitor.get_keystroke_data()
        cursor_pos = user.input_monitor.get_cursor_data()
        noise_db = random.uniform(30, 60) # Random ambient noise
        active_window = "Visual Studio Code" if random.random() > 0.2 else "Chrome"
        posture_status, _ = user.posture_monitor.get_posture_data()
        
        # 3. Feature Extraction (Real System Logic)
        entropy = FeatureExtractor.calculate_shannon_entropy(keystrokes)
        jitter = FeatureExtractor.calculate_cursor_jitter(cursor_pos)
        time_since_break = (step - last_break_time)
        
        features = [entropy, jitter, noise_db, time_since_break]
        
        # 4. Agent Decision (Real System Logic)
        action = "None"
        if mode == "fixed":
            if time_since_break >= 20:
                action = "Eye Rest"
        elif mode == "random":
            if random.random() < 0.1:
                action = random.choice(["Eye Rest", "Stretch", "Hydrate"])
        else: # RL
            action = agent.choose_action(features)
            
        # 5. Execute Action (Simulated effect on User)
        if action != "None":
            # Calculate Reward (Real Logic would be user feedback, here we simulate it)
            # Reward = reduction in fatigue? Or just "Helpful" feedback?
            # Let's assume user gives positive feedback if fatigue was high
            prev_fatigue = user.fatigue
            user.take_break(action)
            new_fatigue = user.fatigue
            
            # Simulated Feedback
            reward = 0
            feedback = "Dismiss"
            if prev_fatigue > 0.4: # If user was actually tired
                reward = 1
                feedback = "Helpful"
            else:
                reward = -0.1 # Annoying interruption
                
            # Train Agent (Real Logic)
            if mode == "rl":
                agent.update(reward, features)
                
            logger.log_step(mode, features, active_window, posture_status, action, feedback)
            last_break_time = step
        else:
            # Log "None" action
            logger.log_step(mode, features, active_window, posture_status, "None", "None")
            
            # Small penalty for staying in bad posture?
            if posture_status == "Slouching" and mode == "rl":
                agent.update(-0.05, features)

if __name__ == "__main__":
    # Run for all 3 modes to generate comparison data
    modes = ["fixed", "random", "rl"]
    for m in modes:
        run_simulation(mode=m, duration_hours=24, filename=f"simulation_results_{m}.csv")
