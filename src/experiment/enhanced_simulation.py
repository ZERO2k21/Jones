"""
Enhanced Simulation Module

Multi-user simulation with:
- Explicit fatigue tracking
- Varied user profiles
- Extended duration support
- Comprehensive logging
- Reward history for learning analysis

Author: Research Team
Target: IEEE Transactions on Human-Machine Systems
"""

import time
import random
import numpy as np
import pandas as pd
import sys
import os
from typing import Tuple, List, Dict, Optional

# Add project root to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../../")))

from src.agent.rl_agent import RLAgent
from src.features.extractor import FeatureExtractor


class UserProfile:
    """
    Represents individual user characteristics that affect fatigue dynamics.
    Enables multi-user simulation with varied responses.
    """
    
    def __init__(self, user_id: int, seed: int = None):
        """
        Initialize user with random characteristics.
        
        Args:
            user_id: Unique identifier for the user
            seed: Random seed for reproducibility
        """
        if seed is not None:
            np.random.seed(seed + user_id)
        
        self.user_id = user_id
        
        # Individual variation in fatigue dynamics
        self.fatigue_rate = np.random.uniform(0.003, 0.007)  # Base fatigue accumulation
        self.recovery_multiplier = np.random.uniform(0.8, 1.2)  # Response to breaks
        self.slouch_tendency = np.random.uniform(0.3, 0.9)  # Probability scaling for posture
        
        # Preference for certain break types
        self.preferred_breaks = np.random.choice(
            ['Eye Rest', 'Stretch', 'Hydrate'],
            size=2,
            replace=False
        )
    
    def __repr__(self):
        return f"User({self.user_id}, fatigue_rate={self.fatigue_rate:.4f})"


class EnhancedSimulatedUser:
    """
    Simulated user with explicit fatigue state and varied profiles.
    """
    
    def __init__(self, profile: UserProfile):
        self.profile = profile
        self.fatigue = 0.1  # Start fresh
        self.time_working = 0
        self.posture = "Good"
        self.fatigue_history = []
    
    def step(self, minutes: int = 1):
        """Advance simulation by specified minutes."""
        self.time_working += minutes
        
        # Natural fatigue accumulation (varies by user and posture)
        rate = self.profile.fatigue_rate
        if self.posture == "Slouching":
            rate *= 1.5  # Slouching accelerates fatigue
        
        self.fatigue = min(1.0, self.fatigue + rate * minutes)
        
        # Update posture based on fatigue
        slouch_prob = self.fatigue * self.profile.slouch_tendency * 0.8
        if np.random.random() < slouch_prob:
            self.posture = "Slouching"
        else:
            self.posture = "Good"
        
        # Record history
        self.fatigue_history.append(self.fatigue)
    
    def take_break(self, action_type: str) -> float:
        """
        Apply break intervention and return fatigue reduction.
        
        Returns:
            Float indicating fatigue reduction achieved
        """
        reduction_map = {
            "Eye Rest": 0.15,
            "Stretch": 0.25,
            "Hydrate": 0.10,
            "Posture": 0.05
        }
        
        base_reduction = reduction_map.get(action_type, 0.05)
        
        # Apply user's recovery multiplier
        reduction = base_reduction * self.profile.recovery_multiplier
        
        # Bonus if it's a preferred break type
        if action_type in self.profile.preferred_breaks:
            reduction *= 1.2
        
        pre_fatigue = self.fatigue
        self.fatigue = max(0.0, self.fatigue - reduction)
        self.time_working = 0
        
        # Fix posture on posture intervention
        if action_type == "Posture":
            self.posture = "Good"
        
        return pre_fatigue - self.fatigue
    
    def get_keystroke_data(self) -> np.ndarray:
        """Generate synthetic keystroke data based on fatigue."""
        base_interval = 0.15
        variability = 0.05 + (self.fatigue * 0.2)
        intervals = np.abs(np.random.normal(base_interval, variability, 50))
        return intervals
    
    def get_cursor_data(self) -> List[Tuple[float, float]]:
        """Generate synthetic cursor data based on fatigue."""
        steps = 100
        jitter_magnitude = 1.0 + (self.fatigue * 5.0)
        
        x, y = 0.0, 0.0
        path = []
        for _ in range(steps):
            dx = np.random.normal(0, jitter_magnitude)
            dy = np.random.normal(0, jitter_magnitude)
            x += dx
            y += dy
            path.append((x, y))
        
        return path
    
    def should_accept_intervention(self, action_type: str) -> bool:
        """
        Determine if user would accept/appreciate the intervention.
        Based on current fatigue level and preferences.
        """
        # Higher fatigue = more likely to appreciate break
        base_probability = self.fatigue * 0.8
        
        # Bonus for preferred break types
        if action_type in self.profile.preferred_breaks:
            base_probability += 0.2
        
        # Very low fatigue = annoyed by interruption
        if self.fatigue < 0.3:
            base_probability *= 0.3
        
        return np.random.random() < base_probability


def run_single_user_simulation(mode: str,
                                user: EnhancedSimulatedUser,
                                agent: RLAgent,
                                duration_hours: int = 8) -> Tuple[pd.DataFrame, List[float]]:
    """
    Run simulation for a single user.
    
    Returns:
        (DataFrame of logged steps, list of rewards for RL mode)
    """
    logs = []
    rewards = []
    
    steps = duration_hours * 60  # 1-minute steps
    last_break_time = 0
    
    for step in range(steps):
        # User works for 1 minute
        user.step(minutes=1)
        
        # Extract features
        keystrokes = user.get_keystroke_data()
        cursor_pos = user.get_cursor_data()
        noise_db = np.random.uniform(30, 60)
        active_window = "Visual Studio Code" if np.random.random() > 0.2 else "Chrome"
        
        entropy = FeatureExtractor.calculate_shannon_entropy(keystrokes)
        jitter = FeatureExtractor.calculate_cursor_jitter(cursor_pos)
        time_since_break = step - last_break_time
        
        features = [entropy, jitter, noise_db, time_since_break]
        
        # Determine action based on mode
        action = "None"
        
        if mode == "fixed":
            if time_since_break >= 20:
                action = "Eye Rest"
        elif mode == "random":
            if np.random.random() < 0.1:
                action = np.random.choice(["Eye Rest", "Stretch", "Hydrate"])
        else:  # RL
            action = agent.choose_action(features)
        
        # Execute action and get feedback
        feedback = "None"
        reward = 0
        
        if action != "None":
            # User decides whether to accept
            accepted = user.should_accept_intervention(action)
            
            if accepted:
                fatigue_reduction = user.take_break(action)
                feedback = "Helpful"
                # Reward is proportional to fatigue reduction (0.05 to 0.3 typically)
                # Scale up to be comparable to penalties
                # CRITICAL CHANGE: Massive reward for accepted breaks to encourage "fishing" for preferences
                reward = 5.0 + (fatigue_reduction * 10.0)
                
                # Bonus for preventing critical fatigue
                if user.fatigue > 0.8:
                    reward += 2.0
            else:
                feedback = "Dismiss"
                # Penalty depends on how annoying it was
                # Reduce penalty to encourage trying
                reward = -0.1
            
            last_break_time = step
            
            # Update RL agent
            if mode == "rl":
                agent.last_action = agent.actions.index(action)
                agent.update(reward, features)
                rewards.append(reward)
        else:
            # Reward for NOT interrupting when user is flowing (low fatigue)
            if user.fatigue < 0.3:
                reward = 0.0 # Was 0.1, set to 0 to prevent farming "None"
            # Penalty for ignoring high fatigue
            elif user.fatigue > 0.7:
                reward = -1.0
            # Small penalty for medium fatigue to encourage breaks eventually
            elif user.fatigue > 0.5:
                reward = -0.1
            
            if mode == "rl":
                 # Update for "None" action too, so it learns when to stay quiet
                agent.last_action = agent.actions.index(action)
                agent.update(reward, features)
                rewards.append(reward)
        
        # Log step
        logs.append({
            'User_ID': user.profile.user_id,
            'Step': step,
            'Mode': mode,
            'Entropy': entropy,
            'Jitter': jitter,
            'Noise_dB': noise_db,
            'Time_Since_Break': time_since_break,
            'Active_Window': active_window,
            'Posture': user.posture,
            'Fatigue': user.fatigue,  # Ground truth!
            'Action_Proposed': action,
            'User_Feedback': feedback
        })
    
    return pd.DataFrame(logs), rewards


def run_multi_user_simulation(mode: str,
                               n_users: int = 30,
                               duration_hours: int = 168,
                               seed: int = 42) -> Tuple[pd.DataFrame, np.ndarray]:
    """
    Run simulation with multiple users.
    
    Args:
        mode: 'rl', 'fixed', or 'random'
        n_users: Number of simulated users
        duration_hours: Hours per user
        seed: Random seed
    
    Returns:
        (Combined DataFrame, aggregated rewards for RL)
    """
    np.random.seed(seed)
    
    all_logs = []
    all_rewards = []
    
    # Create shared agent for RL mode (learns across users)
    # Use reset=True to start fresh with expert priors for reproducible experiments
    agent = RLAgent(reset=True) if mode == 'rl' else None
    
    for i in range(n_users):
        # Create user with unique profile
        profile = UserProfile(user_id=i, seed=seed)
        user = EnhancedSimulatedUser(profile)
        
        # Create fresh agent for non-RL modes
        if mode != 'rl':
            agent = RLAgent()
        
        # Run simulation
        df, rewards = run_single_user_simulation(
            mode=mode,
            user=user,
            agent=agent,
            duration_hours=duration_hours
        )
        
        all_logs.append(df)
        all_rewards.extend(rewards)
        
        if (i + 1) % 10 == 0:
            print(f"  Completed user {i + 1}/{n_users}")
    
    combined_df = pd.concat(all_logs, ignore_index=True)
    rewards_array = np.array(all_rewards) if all_rewards else None
    
    return combined_df, rewards_array


if __name__ == "__main__":
    # Quick test
    print("Enhanced Simulation Test")
    
    for mode in ['rl', 'fixed', 'random']:
        print(f"\nTesting mode: {mode}")
        df, rewards = run_multi_user_simulation(
            mode=mode,
            n_users=3,
            duration_hours=8,
            seed=42
        )
        print(f"  Rows: {len(df)}")
        print(f"  Mean Entropy: {df['Entropy'].mean():.4f}")
        print(f"  Mean Fatigue: {df['Fatigue'].mean():.4f}")
        if rewards is not None:
            print(f"  Total Rewards: {len(rewards)}")
