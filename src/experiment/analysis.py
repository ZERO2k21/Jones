import pandas as pd
import matplotlib.pyplot as plt
import sys
import os

def analyze_results():
    modes = ["fixed", "random", "rl"]
    results_dir = "results"
    if not os.path.exists(results_dir):
        os.makedirs(results_dir)
        
    plt.style.use('ggplot')
    
    # 1. Fatigue Comparison
    plt.figure(figsize=(10, 6))
    
    for mode in modes:
        filename = f"simulation_results_{mode}.csv"
        if not os.path.exists(filename):
            print(f"Warning: {filename} not found.")
            continue
            
        df = pd.read_csv(filename)
        # Calculate rolling average of fatigue (inferred from Entropy/Jitter or just use the raw features?)
        # Since we didn't log "Fatigue" directly (it's a hidden state), we use Entropy as a proxy
        # In our simulation, Entropy is correlated with Fatigue.
        
        # Parse timestamp to relative time
        df['Step'] = range(len(df))
        
        # Plot Entropy (Proxy for Fatigue)
        # Smoothing
        df['Entropy_Smooth'] = df['Entropy'].rolling(window=60).mean()
        plt.plot(df['Step'], df['Entropy_Smooth'], label=f"Mode: {mode.upper()}")
        
    plt.title("Average User Fatigue (Entropy) Over Time")
    plt.xlabel("Time (Minutes)")
    plt.ylabel("Entropy (Fatigue Proxy)")
    plt.legend()
    plt.savefig(f"{results_dir}/fatigue_comparison.png")
    print(f"Saved {results_dir}/fatigue_comparison.png")
    
    # 2. Intervention Effectiveness
    # We want to see which actions were taken and how often
    action_counts = {}
    
    for mode in modes:
        filename = f"simulation_results_{mode}.csv"
        if not os.path.exists(filename):
            continue
        df = pd.read_csv(filename)
        counts = df['Action_Proposed'].value_counts()
        action_counts[mode] = counts
        
    # Plot Stacked Bar Chart
    actions_df = pd.DataFrame(action_counts).fillna(0)
    actions_df = actions_df.drop("None", errors="ignore") # Remove "None" actions
    
    actions_df.plot(kind='bar', figsize=(10, 6))
    plt.title("Intervention Frequency by Mode")
    plt.ylabel("Count")
    plt.xlabel("Intervention Type")
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.savefig(f"{results_dir}/intervention_effectiveness.png")
    print(f"Saved {results_dir}/intervention_effectiveness.png")

if __name__ == "__main__":
    analyze_results()
