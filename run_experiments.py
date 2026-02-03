#!/usr/bin/env python
"""
Master Experiment Runner

Runs complete experiments with all three intervention modes,
generates statistical analysis, figures, and tables.

Usage:
    python run_experiments.py --seed 42 --n_users 30 --duration_days 7

Author: Research Team
Target: IEEE Transactions on Human-Machine Systems
"""

import argparse
import os
import sys
import numpy as np
import pandas as pd
from datetime import datetime
import json

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.experiment.enhanced_simulation import run_multi_user_simulation
from src.experiment.statistical_analysis import StatisticalAnalyzer, analyze_experiment_data
from src.experiment.publication_figures import PublicationFigures
from src.experiment.results_tables import ResultsTableGenerator


def setup_output_directory(base_dir: str = "results") -> str:
    """Create timestamped output directory."""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_dir = os.path.join(base_dir, f"experiment_{timestamp}")
    
    os.makedirs(output_dir, exist_ok=True)
    os.makedirs(os.path.join(output_dir, "data"), exist_ok=True)
    os.makedirs(os.path.join(output_dir, "figures"), exist_ok=True)
    os.makedirs(os.path.join(output_dir, "tables"), exist_ok=True)
    
    return output_dir


def save_experiment_config(output_dir: str, config: dict):
    """Save experiment configuration for reproducibility."""
    config_path = os.path.join(output_dir, "experiment_config.json")
    with open(config_path, 'w') as f:
        json.dump(config, f, indent=2)
    print(f"Saved config: {config_path}")


def run_experiments(seed: int = 42, 
                    n_users: int = 30,
                    duration_hours: int = 168,  # 7 days
                    output_dir: str = None) -> str:
    """
    Run complete experiment pipeline.
    
    Args:
        seed: Random seed for reproducibility
        n_users: Number of simulated users
        duration_hours: Simulation duration per user (hours)
        output_dir: Output directory (auto-generated if None)
    
    Returns:
        Path to output directory
    """
    print("=" * 60)
    print("MICRO-BREAK INTERVENTION EXPERIMENT")
    print("=" * 60)
    
    # Setup
    if output_dir is None:
        output_dir = setup_output_directory()
    
    np.random.seed(seed)
    
    config = {
        'seed': seed,
        'n_users': n_users,
        'duration_hours': duration_hours,
        'timestamp': datetime.now().isoformat(),
        'modes': ['rl', 'fixed', 'random']
    }
    save_experiment_config(output_dir, config)
    
    print(f"\nExperiment Configuration:")
    print(f"  Seed: {seed}")
    print(f"  Users: {n_users}")
    print(f"  Duration: {duration_hours} hours ({duration_hours/24:.1f} days)")
    print(f"  Output: {output_dir}")
    
    # ==================== Phase 1: Run Simulations ====================
    print("\n" + "=" * 60)
    print("PHASE 1: Running Simulations")
    print("=" * 60)
    
    data_dict = {}
    rewards_history = None
    
    for mode in ['rl', 'fixed', 'random']:
        print(f"\n[{mode.upper()}] Running {n_users} users for {duration_hours} hours each...")
        
        # Run simulation
        df, rewards = run_multi_user_simulation(
            mode=mode,
            n_users=n_users,
            duration_hours=duration_hours,
            seed=seed
        )
        
        # Save raw data
        data_path = os.path.join(output_dir, "data", f"simulation_{mode}.csv")
        df.to_csv(data_path, index=False)
        print(f"  Saved: {data_path} ({len(df)} rows)")
        
        data_dict[mode] = df
        
        # Keep RL rewards for learning curve
        if mode == 'rl' and rewards is not None:
            rewards_history = rewards
            rewards_path = os.path.join(output_dir, "data", "rl_rewards.npy")
            np.save(rewards_path, rewards)
    
    # ==================== Phase 2: Statistical Analysis ====================
    print("\n" + "=" * 60)
    print("PHASE 2: Statistical Analysis")
    print("=" * 60)
    
    analyzer = StatisticalAnalyzer()
    
    # Primary metric: Entropy (fatigue proxy)
    stat_results = analyzer.compare_multiple_groups(
        [data_dict['rl']['Entropy'].values,
         data_dict['fixed']['Entropy'].values,
         data_dict['random']['Entropy'].values],
        ["RL Agent", "Fixed Schedule", "Random Baseline"]
    )
    
    # Print summary
    print(analyzer.generate_markdown_summary(stat_results))
    
    # Save full results
    results_path = os.path.join(output_dir, "statistical_results.md")
    with open(results_path, 'w', encoding='utf-8') as f:
        f.write(analyzer.generate_markdown_summary(stat_results))
    print(f"\nSaved: {results_path}")
    
    # ==================== Phase 3: Generate Figures ====================
    print("\n" + "=" * 60)
    print("PHASE 3: Generating Publication Figures")
    print("=" * 60)
    
    figures = PublicationFigures(output_dir=os.path.join(output_dir, "figures"))
    figures.generate_all(data_dict, stat_results, rewards_history)
    
    # ==================== Phase 4: Generate Tables ====================
    print("\n" + "=" * 60)
    print("PHASE 4: Generating Publication Tables")
    print("=" * 60)
    
    tables = ResultsTableGenerator(output_dir=os.path.join(output_dir, "tables"))
    tables.generate_all(data_dict, stat_results)
    
    # ==================== Summary Report ====================
    print("\n" + "=" * 60)
    print("EXPERIMENT COMPLETE")
    print("=" * 60)
    
    # Generate summary report
    report = generate_summary_report(data_dict, stat_results, config)
    report_path = os.path.join(output_dir, "experiment_summary.md")
    with open(report_path, 'w', encoding='utf-8') as f:
        f.write(report)
    print(f"\nSummary report: {report_path}")
    
    print(f"\nAll results saved to: {output_dir}")
    
    return output_dir


def generate_summary_report(data_dict: dict, stat_results: dict, config: dict) -> str:
    """Generate executive summary of experiment results."""
    
    lines = [
        "# Experiment Summary Report",
        "",
        f"**Generated**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        "",
        "## Configuration",
        "",
        f"- **Random Seed**: {config['seed']}",
        f"- **Number of Users**: {config['n_users']}",
        f"- **Duration**: {config['duration_hours']} hours per user",
        f"- **Modes Tested**: {', '.join(config['modes'])}",
        "",
        "## Key Findings",
        "",
    ]
    
    # Calculate key metrics
    rl_entropy = data_dict['rl']['Entropy'].mean()
    fixed_entropy = data_dict['fixed']['Entropy'].mean()
    random_entropy = data_dict['random']['Entropy'].mean()
    
    # Determine winner
    best_mode = min([('rl', rl_entropy), ('fixed', fixed_entropy), ('random', random_entropy)],
                    key=lambda x: x[1])
    
    lines.extend([
        f"### Average Fatigue (Entropy) by Strategy",
        "",
        f"| Strategy | Mean Entropy | Improvement vs Random |",
        f"|----------|--------------|----------------------|",
        f"| RL Agent | {rl_entropy:.4f} | {(random_entropy - rl_entropy) / random_entropy * 100:.1f}% |",
        f"| Fixed Schedule | {fixed_entropy:.4f} | {(random_entropy - fixed_entropy) / random_entropy * 100:.1f}% |",
        f"| Random Baseline | {random_entropy:.4f} | - |",
        "",
        f"**Best Performing Strategy**: {best_mode[0].upper()} (lowest average fatigue)",
        "",
    ])
    
    # Statistical significance
    is_significant = stat_results.get('significant', False)
    p_value = stat_results.get('p_value', 1)
    p_value_str = '< 0.001' if p_value < 0.001 else f'{p_value:.4f}'
    
    lines.extend([
        "### Statistical Significance",
        "",
        f"- **Omnibus Test**: {stat_results.get('test_name', 'N/A')}",
        f"- **p-value**: {p_value_str}",
        f"- **Significant at α = 0.05**: {'Yes ✓' if is_significant else 'No'}",
        "",
    ])
    
    if 'eta_squared' in stat_results:
        lines.append(f"- **Effect Size (η²)**: {stat_results['eta_squared']:.4f} ({stat_results.get('effect_size_interpretation', 'N/A')})")
    
    lines.extend([
        "",
        "## Conclusion",
        "",
    ])
    
    if is_significant and best_mode[0] == 'rl':
        lines.append("> **The RL-based intervention strategy significantly outperforms both baseline approaches, "
                    "demonstrating the effectiveness of adaptive, personalized micro-break recommendations.**")
    elif is_significant:
        lines.append(f"> **Significant differences were found between strategies. "
                    f"The {best_mode[0]} approach showed the lowest average fatigue levels.**")
    else:
        lines.append("> **No statistically significant differences were found between the intervention strategies "
                    "in this experiment. Further investigation with larger sample sizes may be warranted.**")
    
    lines.extend([
        "",
        "## Output Files",
        "",
        "- `data/` - Raw simulation data (CSV)",
        "- `figures/` - Publication-ready figures (PNG, PDF)",
        "- `tables/` - Results tables (LaTeX, Markdown, CSV)",
        "- `statistical_results.md` - Full statistical analysis",
    ])
    
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(
        description="Run micro-break intervention experiments",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter
    )
    
    parser.add_argument("--seed", type=int, default=42,
                       help="Random seed for reproducibility")
    parser.add_argument("--n_users", type=int, default=30,
                       help="Number of simulated users")
    parser.add_argument("--duration_days", type=float, default=7,
                       help="Simulation duration in days")
    parser.add_argument("--output", type=str, default=None,
                       help="Output directory (auto-generated if not specified)")
    
    args = parser.parse_args()
    
    duration_hours = int(args.duration_days * 24)
    
    run_experiments(
        seed=args.seed,
        n_users=args.n_users,
        duration_hours=duration_hours,
        output_dir=args.output
    )


if __name__ == "__main__":
    main()
