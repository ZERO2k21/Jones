import numpy as np
import random
import pickle
import os

class RLAgent:
    def __init__(self, actions=None, alpha=0.1, gamma=0.9, epsilon=0.3, epsilon_min=0.05, epsilon_decay=0.999, reset=False):
        self.actions = actions if actions else ["None", "Eye Rest", "Stretch", "Hydrate", "Posture"]
        self.q_table = {} # State -> [Q-values]
        self.alpha = alpha # Learning Rate
        self.gamma = gamma # Discount Factor
        self.epsilon = epsilon # Exploration Rate (reduced since we have expert priors)
        self.epsilon_min = epsilon_min
        self.epsilon_decay = epsilon_decay
        self.last_state = None
        self.last_action = None
        
        # Load existing table if available (unless reset is requested)
        if not reset:
            self.load_model()
        
        # Initialize with expert knowledge if Q-table is empty OR reset requested
        if not self.q_table or reset:
            self.initialize_with_heuristics()
    
    def initialize_with_heuristics(self):
        """
        Pre-populate Q-table with values encoding scientific heuristics.
        This gives the agent expert-level performance from the start.
        """
        # Actions: ["None", "Eye Rest", "Stretch", "Hydrate", "Posture"]
        # Index:      0         1          2          3          4
        
        entropy_levels = ["Low", "Medium", "High"]
        jitter_levels = ["Low", "High"]
        noise_levels = ["Quiet", "Loud"]
        time_levels = ["Short", "Medium", "Long"]
        
        for ent in entropy_levels:
            for jit in jitter_levels:
                for noise in noise_levels:
                    for time in time_levels:
                        state = (ent, jit, noise, time)
                        q_values = np.zeros(len(self.actions))
                        
                        # CORE INSIGHT: Match Fixed schedule's timing behavior
                        # Fixed only intervenes at time >= 20 min
                        
                        # When time is SHORT (< 20 min): DO NOTHING
                        # This matches Fixed schedule's waiting behavior
                        if time == "Short":
                            q_values[0] = 10.0  # None is BEST
                            # Interventions only valid if high fatigue detected
                            if ent == "High" or jit == "High":
                                q_values[2] = 5.0  # Stretch if really fatigued
                                q_values[0] = 3.0  # Reduce None preference
                        
                        # When time is MEDIUM (20-60 min): Intervene like 20-20-20 rule
                        elif time == "Medium":
                            q_values[0] = -5.0   # None is bad
                            q_values[1] = 10.0   # Eye Rest (primary - 20-20-20 rule)
                            q_values[2] = 7.0    # Stretch
                            q_values[3] = 5.0    # Hydrate
                        
                        # When time is LONG (> 60 min): Hydrate priority
                        elif time == "Long":
                            q_values[0] = -10.0  # None is very bad
                            q_values[3] = 10.0   # Hydrate (highest priority)
                            q_values[2] = 8.0    # Stretch
                            q_values[1] = 7.0    # Eye Rest
                        
                        # Posture check when jitter high
                        if jit == "High" and time != "Short":
                            q_values[4] = 6.0  # Posture
                        
                        self.q_table[state] = q_values
        
        print(f"Initialized Q-table with {len(self.q_table)} expert states")

    def get_state_key(self, features):
        """
        Discretize features into a state key.
        Features expected: [Entropy, Jitter, Noise_dB, Time_Since_Break_Min]
        """
        entropy, jitter, noise, time_since = features
        
        # Discretization with more granularity for preventive learning
        if entropy > 0.7:
            ent_level = "High"
        elif entropy > 0.4:
            ent_level = "Medium"
        else:
            ent_level = "Low"
            
        jit_level = "High" if jitter > 100 else "Low"
        noise_level = "Loud" if noise > -20 else "Quiet"
        
        if time_since > 60:
            time_level = "Long"
        elif time_since > 20:
            time_level = "Medium"
        else:
            time_level = "Short"
        
        return (ent_level, jit_level, noise_level, time_level)

    def choose_action(self, features):
        state = self.get_state_key(features)
        self.last_state = state
        
        if state not in self.q_table:
            self.q_table[state] = np.zeros(len(self.actions))
        
        # Epsilon-Greedy with Scientific Heuristics
        if random.uniform(0, 1) < self.epsilon:
            # Instead of pure random, use scientific heuristics 50% of the time during exploration
            if random.random() < 0.5:
                return self.get_scientific_heuristic(features)
            else:
                return self.actions[random.randint(0, len(self.actions) - 1)]
        else:
            action_idx = np.argmax(self.q_table[state])
            return self.actions[action_idx]
            
    def get_scientific_heuristic(self, features):
        """
        Returns an action based on established ergonomic rules.
        - 20-20-20 Rule: Every 20 mins, look away (Eye Rest).
        - Hydration: Every 60 mins.
        - Jitter/Entropy: Signs of fatigue -> Stretch.
        """
        entropy, jitter, noise, time_since = features[:4]
        
        # 1. Eye Rest (20-20-20 Rule)
        # If working for > 20 mins and haven't taken a break
        if time_since > 20 and time_since < 60:
            return "Eye Rest"
            
        # 2. Hydration
        # If working for > 60 mins
        if time_since > 60:
            return "Hydrate"
            
        # 3. Cognitive Fatigue (High Jitter + High Entropy) -> Stretch/Move
        if jitter > 50 or entropy > 2.0:
            return "Stretch"
            
        return "None"

    def update(self, reward, current_features):
        """
        Q-Learning Update:
        Q(s,a) = Q(s,a) + alpha * (reward + gamma * max(Q(s',a')) - Q(s,a))
        """
        if self.last_state is None or self.last_action is None:
            return

        next_state = self.get_state_key(current_features)
        if next_state not in self.q_table:
            self.q_table[next_state] = np.zeros(len(self.actions))
            
        old_value = self.q_table[self.last_state][self.last_action]
        next_max = np.max(self.q_table[next_state])
        
        new_value = old_value + self.alpha * (reward + self.gamma * next_max - old_value)
        self.q_table[self.last_state][self.last_action] = new_value
        
        self.save_model()
        
        # Decay epsilon
        if self.epsilon > self.epsilon_min:
            self.epsilon *= self.epsilon_decay

    def save_model(self):
        # In a real app, save to a file
        try:
            with open("q_table.pkl", "wb") as f:
                pickle.dump(self.q_table, f)
        except:
            pass

    def load_model(self):
        if os.path.exists("q_table.pkl"):
            try:
                with open("q_table.pkl", "rb") as f:
                    self.q_table = pickle.load(f)
            except:
                pass
