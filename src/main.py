import argparse
import random
import time
import logging
from dotenv import load_dotenv

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.experiment.logger import ExperimentLogger
from src.monitors.input_monitor import InputMonitor
from src.monitors.ambient_monitor import AmbientMonitor
from src.monitors.window_monitor import WindowMonitor
from src.monitors.posture_monitor import PostureMonitor
from src.agent.rl_agent import RLAgent
from src.features.extractor import FeatureExtractor
from src.llm.gemini_wrapper import GeminiWrapper
from src.ui.tray_app import SystemTrayApp

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def main():
    load_dotenv()
    
    # Parse Arguments for Experiment Mode
    parser = argparse.ArgumentParser(description="Micro-Break AI Experiment Runner")
    parser.add_argument("--mode", type=str, default="rl", choices=["rl", "fixed", "random"], 
                        help="Experiment Mode: 'rl' (AI), 'fixed' (Every 20m), 'random' (Baseline)")
    args = parser.parse_args()
    
    logging.info(f"Starting Micro-Break System in [{args.mode.upper()}] Mode...")

    # Initialize Modules
    input_monitor = InputMonitor()
    ambient_monitor = AmbientMonitor()
    window_monitor = WindowMonitor()
    posture_monitor = PostureMonitor()
    agent = RLAgent()
    llm = GeminiWrapper()
    logger = ExperimentLogger()
    
    # UI needs references to others to stop them or get data
    ui = SystemTrayApp(agent, input_monitor, ambient_monitor, llm)

    # Start Data Collection
    input_monitor.start()
    ambient_monitor.start()
    window_monitor.start()
    posture_monitor.start()
    ui.start() 

    logging.info("System Running. Press Ctrl+C to stop.")

    last_break_time = time.time()
    
    try:
        while ui.running:
            time.sleep(60) 
            
            # 1. Get Raw Data
            keystrokes = input_monitor.get_keystroke_data()
            cursor_pos = input_monitor.get_cursor_data()
            noise_db = ambient_monitor.get_noise_level()
            active_window = window_monitor.get_most_active_window()
            posture_status, slouch_score = posture_monitor.get_posture_data()
            
            # 2. Extract Features
            entropy = FeatureExtractor.calculate_shannon_entropy(keystrokes)
            jitter = FeatureExtractor.calculate_cursor_jitter(cursor_pos)
            time_since_break = (time.time() - last_break_time) / 60.0
            
            features = [entropy, jitter, noise_db, time_since_break]
            
            # 3. Determine Action based on Mode
            action = "None"
            
            if args.mode == "fixed":
                # Baseline: Fixed Schedule (Pomodoro-ish) - Break every 20 mins
                if time_since_break >= 20:
                    action = "Eye Rest"
            
            elif args.mode == "random":
                # Baseline: Random (Control Group)
                if random.random() < 0.1: # 10% chance per minute
                    action = random.choice(["Eye Rest", "Stretch", "Hydrate"])
            
            else: # mode == "rl"
                action = agent.choose_action(features)
            
            # Posture Override (Safety Feature - always active)
            if posture_status == "Slouching":
                 # We log this but maybe don't override the "Experiment Action" for purity?
                 # For user benefit, we should warn. Let's treat it as a separate channel.
                 pass 

            logging.info(f"[{args.mode.upper()}] Features: Ent={entropy:.2f}, Jit={jitter:.2f}, Time={time_since_break:.1f}m | Action: {action}")

            # 4. Execute Action
            if action != "None" or posture_status == "Slouching":
                final_action = action if action != "None" else "Posture Check"
                
                # Generate explanation
                summary = llm.generate_summary(features + [active_window, posture_status])
                
                # Show Notification
                ui.show_notification(final_action, summary)
                
                # Log the event
                logger.log_step(args.mode, features, active_window, posture_status, final_action, "Requested")
                
                last_break_time = time.time()
            else:
                # Log "No Action" steps too for analysis? Yes, important for baselines.
                logger.log_step(args.mode, features, active_window, posture_status, "None", "None")
            
    except KeyboardInterrupt:
        logging.info("Shutting down...")
        ui.stop()
        window_monitor.stop()
        posture_monitor.stop()

if __name__ == "__main__":
    main()
