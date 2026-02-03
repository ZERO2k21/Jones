"""
Publication-Quality Visualization Module

Generates IEEE-standard figures for journal submission:
- Fatigue trajectory plots with confidence bands
- Box plots with significance markers
- Learning curve analysis
- Feature correlation heatmaps

Author: Research Team
Target: IEEE Transactions on Human-Machine Systems
"""

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.lines import Line2D
import seaborn as sns
from scipy import stats
from typing import Dict, List, Tuple, Optional
import os

# IEEE-compatible styling
plt.rcParams.update({
    'font.family': 'serif',
    'font.serif': ['Times New Roman', 'DejaVu Serif'],
    'font.size': 10,
    'axes.labelsize': 11,
    'axes.titlesize': 12,
    'xtick.labelsize': 9,
    'ytick.labelsize': 9,
    'legend.fontsize': 9,
    'figure.titlesize': 12,
    'figure.dpi': 300,
    'savefig.dpi': 300,
    'savefig.bbox': 'tight',
    'axes.linewidth': 0.8,
    'grid.linewidth': 0.4,
    'lines.linewidth': 1.2,
})

# Color palette (colorblind-friendly, IEEE-approved)
COLORS = {
    'rl': '#2166AC',       # Deep blue
    'fixed': '#B2182B',    # Deep red  
    'random': '#4DAF4A',   # Green
    'neutral': '#666666'   # Gray
}

MODE_LABELS = {
    'rl': 'RL Agent',
    'fixed': 'Fixed Schedule',
    'random': 'Random Baseline'
}


class PublicationFigures:
    """
    Generate publication-ready figures for IEEE format.
    All figures are column-width (3.5 inches) or full-width (7 inches).
    """
    
    def __init__(self, output_dir: str = "results/figures"):
        """Initialize with output directory."""
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)
    
    def _save_figure(self, fig, name: str, formats: List[str] = ['png', 'pdf']):
        """Save figure in multiple formats."""
        for fmt in formats:
            path = os.path.join(self.output_dir, f"{name}.{fmt}")
            fig.savefig(path, format=fmt, dpi=300 if fmt == 'png' else None)
            print(f"Saved: {path}")
    
    # ==================== Figure 1: Fatigue Trajectories ====================
    
    def plot_fatigue_trajectories(self, 
                                   data_dict: Dict[str, pd.DataFrame],
                                   metric: str = 'Entropy',
                                   window: int = 60,
                                   show_ci: bool = True) -> plt.Figure:
        """
        Plot fatigue (entropy) trajectories with confidence bands.
        
        Args:
            data_dict: {'rl': df, 'fixed': df, 'random': df}
            metric: Column to plot (default 'Entropy' as fatigue proxy)
            window: Rolling average window size
            show_ci: Whether to show 95% CI bands
        """
        fig, ax = plt.subplots(figsize=(7, 4))
        
        for mode, df in data_dict.items():
            color = COLORS[mode]
            label = MODE_LABELS[mode]
            
            # Calculate rolling statistics
            values = df[metric].values
            steps = np.arange(len(values))
            
            # Rolling mean
            rolling_mean = pd.Series(values).rolling(window=window, center=True).mean()
            
            if show_ci:
                # Rolling 95% CI (using SE * 1.96)
                rolling_std = pd.Series(values).rolling(window=window, center=True).std()
                se = rolling_std / np.sqrt(window)
                ci_lower = rolling_mean - 1.96 * se
                ci_upper = rolling_mean + 1.96 * se
                
                # Plot CI band
                ax.fill_between(steps, ci_lower, ci_upper, color=color, alpha=0.2)
            
            # Plot mean line
            ax.plot(steps, rolling_mean, color=color, label=label, linewidth=1.5)
        
        ax.set_xlabel("Time (Minutes)")
        ax.set_ylabel(f"{metric} (Fatigue Proxy)")
        ax.set_title("User Fatigue Trajectories Across Intervention Strategies")
        ax.legend(loc='upper right', framealpha=0.95)
        ax.grid(True, alpha=0.3)
        
        # Tight layout
        plt.tight_layout()
        
        self._save_figure(fig, "fatigue_trajectories")
        return fig
    
    # ==================== Figure 2: Box Plots with Significance ====================
    
    def plot_comparison_boxplot(self,
                                 data_dict: Dict[str, pd.DataFrame],
                                 metric: str = 'Entropy',
                                 stat_results: Optional[Dict] = None) -> plt.Figure:
        """
        Create box plots with statistical significance annotations.
        
        Args:
            data_dict: {'rl': df, 'fixed': df, 'random': df}
            metric: Column to compare
            stat_results: Results from StatisticalAnalyzer (optional)
        """
        fig, ax = plt.subplots(figsize=(4, 4))
        
        # Prepare data
        plot_data = []
        labels = []
        colors_list = []
        
        for mode in ['rl', 'fixed', 'random']:
            if mode in data_dict:
                plot_data.append(data_dict[mode][metric].values)
                labels.append(MODE_LABELS[mode])
                colors_list.append(COLORS[mode])
        
        # Create box plots
        bp = ax.boxplot(plot_data, patch_artist=True, labels=labels)
        
        # Style boxes
        for patch, color in zip(bp['boxes'], colors_list):
            patch.set_facecolor(color)
            patch.set_alpha(0.7)
        
        for whisker in bp['whiskers']:
            whisker.set_color('#333333')
        for cap in bp['caps']:
            cap.set_color('#333333')
        for median in bp['medians']:
            median.set_color('white')
            median.set_linewidth(2)
        
        # Add individual points (jittered)
        for i, (data, color) in enumerate(zip(plot_data, colors_list)):
            # Subsample if too many points
            if len(data) > 100:
                idx = np.random.choice(len(data), 100, replace=False)
                data = data[idx]
            
            x = np.random.normal(i + 1, 0.04, len(data))
            ax.scatter(x, data, alpha=0.3, s=10, c=color, edgecolors='none')
        
        # Add significance brackets if results provided
        if stat_results and 'posthoc' in stat_results:
            y_max = max(np.max(d) for d in plot_data)
            y_step = (y_max - min(np.min(d) for d in plot_data)) * 0.08
            
            for idx, ph in enumerate(stat_results['posthoc']):
                if ph['bonferroni_significant']:
                    # Get positions
                    g1_idx = labels.index(ph['group1_name']) + 1
                    g2_idx = labels.index(ph['group2_name']) + 1
                    
                    y = y_max + y_step * (idx + 1)
                    
                    # Draw bracket
                    ax.plot([g1_idx, g1_idx, g2_idx, g2_idx], 
                           [y - y_step*0.2, y, y, y - y_step*0.2], 
                           color='black', linewidth=0.8)
                    
                    # Add stars
                    stars = self._get_significance_stars(ph['p_value'])
                    ax.text((g1_idx + g2_idx) / 2, y + y_step * 0.1, stars,
                           ha='center', va='bottom', fontsize=10)
        
        ax.set_ylabel(f"{metric}")
        ax.set_title(f"{metric} Distribution by Strategy")
        ax.grid(True, axis='y', alpha=0.3)
        
        plt.tight_layout()
        self._save_figure(fig, f"boxplot_{metric.lower()}")
        return fig
    
    def _get_significance_stars(self, p: float) -> str:
        """Convert p-value to significance stars."""
        if p < 0.001:
            return "***"
        elif p < 0.01:
            return "**"
        elif p < 0.05:
            return "*"
        return "ns"
    
    # ==================== Figure 3: Intervention Effectiveness ====================
    
    def plot_intervention_effectiveness(self,
                                         data_dict: Dict[str, pd.DataFrame]) -> plt.Figure:
        """
        Bar chart showing intervention counts and types per mode.
        """
        fig, ax = plt.subplots(figsize=(6, 4))
        
        # Count interventions (excluding "None")
        action_types = ['Eye Rest', 'Stretch', 'Hydrate', 'Posture']
        
        x = np.arange(len(action_types))
        width = 0.25
        
        for i, (mode, df) in enumerate(data_dict.items()):
            counts = []
            for action in action_types:
                count = (df['Action_Proposed'] == action).sum()
                counts.append(count)
            
            offset = (i - 1) * width
            bars = ax.bar(x + offset, counts, width, 
                         label=MODE_LABELS[mode], 
                         color=COLORS[mode],
                         alpha=0.8)
            
            # Add value labels
            for bar, count in zip(bars, counts):
                if count > 0:
                    ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 1,
                           str(count), ha='center', va='bottom', fontsize=8)
        
        ax.set_xlabel("Intervention Type")
        ax.set_ylabel("Count")
        ax.set_title("Intervention Frequency by Type and Strategy")
        ax.set_xticks(x)
        ax.set_xticklabels(action_types, rotation=45, ha='right')
        ax.legend(loc='upper right')
        ax.grid(True, axis='y', alpha=0.3)
        
        plt.tight_layout()
        self._save_figure(fig, "intervention_effectiveness")
        return fig
    
    # ==================== Figure 4: Learning Curve ====================
    
    def plot_learning_curve(self, 
                            rewards: np.ndarray,
                            window: int = 100) -> plt.Figure:
        """
        Plot RL agent's learning curve (cumulative reward over time).
        
        Args:
            rewards: Array of per-step rewards
            window: Rolling average window
        """
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(7, 3))
        
        episodes = np.arange(len(rewards))
        
        # Left: Cumulative reward
        cumulative = np.cumsum(rewards)
        ax1.plot(episodes, cumulative, color=COLORS['rl'], linewidth=1)
        ax1.set_xlabel("Steps")
        ax1.set_ylabel("Cumulative Reward")
        ax1.set_title("(a) Cumulative Reward")
        ax1.grid(True, alpha=0.3)
        
        # Right: Rolling average reward
        rolling = pd.Series(rewards).rolling(window=window).mean()
        ax2.plot(episodes, rolling, color=COLORS['rl'], linewidth=1)
        ax2.axhline(y=0, color='gray', linestyle='--', linewidth=0.8)
        ax2.set_xlabel("Steps")
        ax2.set_ylabel(f"Avg Reward ({window}-step)")
        ax2.set_title("(b) Rolling Average Reward")
        ax2.grid(True, alpha=0.3)
        
        plt.tight_layout()
        self._save_figure(fig, "learning_curve")
        return fig
    
    # ==================== Figure 5: Correlation Heatmap ====================
    
    def plot_correlation_matrix(self, df: pd.DataFrame,
                                 features: List[str] = None) -> plt.Figure:
        """
        Generate correlation heatmap of features.
        
        Args:
            df: DataFrame with feature columns
            features: List of column names to include
        """
        if features is None:
            features = ['Entropy', 'Jitter', 'Noise_dB', 'Time_Since_Break']
        
        # Calculate correlation matrix
        corr = df[features].corr()
        
        fig, ax = plt.subplots(figsize=(4.5, 4))
        
        # Create heatmap
        mask = np.triu(np.ones_like(corr, dtype=bool), k=1)
        
        sns.heatmap(corr, mask=mask, annot=True, fmt='.2f',
                   cmap='RdBu_r', center=0, vmin=-1, vmax=1,
                   square=True, linewidths=0.5, ax=ax,
                   cbar_kws={'label': 'Correlation', 'shrink': 0.8})
        
        ax.set_title("Feature Correlation Matrix")
        
        plt.tight_layout()
        self._save_figure(fig, "correlation_matrix")
        return fig
    
    # ==================== Figure 6: Intervention Timing ====================
    
    def plot_intervention_timing(self, data_dict: Dict[str, pd.DataFrame]) -> plt.Figure:
        """
        Distribution of time-since-break at intervention.
        Shows when each strategy decides to intervene.
        """
        fig, ax = plt.subplots(figsize=(6, 4))
        
        for mode, df in data_dict.items():
            # Get time_since_break when action was taken
            interventions = df[df['Action_Proposed'] != 'None']
            times = interventions['Time_Since_Break'].values
            
            # Plot KDE
            if len(times) > 10:
                sns.kdeplot(times, ax=ax, label=MODE_LABELS[mode],
                           color=COLORS[mode], linewidth=2, fill=True, alpha=0.3)
        
        ax.set_xlabel("Time Since Last Break (minutes)")
        ax.set_ylabel("Density")
        ax.set_title("Intervention Timing Distribution")
        ax.legend(loc='upper right')
        ax.grid(True, alpha=0.3)
        
        plt.tight_layout()
        self._save_figure(fig, "intervention_timing")
        return fig
    
    # ==================== Generate All Figures ====================
    
    def generate_all(self, data_dict: Dict[str, pd.DataFrame],
                     stat_results: Optional[Dict] = None,
                     rewards: Optional[np.ndarray] = None):
        """
        Generate all publication figures.
        
        Args:
            data_dict: {'rl': df, 'fixed': df, 'random': df}
            stat_results: Results from statistical analysis
            rewards: RL agent reward history (optional)
        """
        print("Generating publication figures...")
        
        # Figure 1: Fatigue trajectories
        self.plot_fatigue_trajectories(data_dict)
        
        # Figure 2: Box plots
        self.plot_comparison_boxplot(data_dict, 'Entropy', stat_results)
        self.plot_comparison_boxplot(data_dict, 'Jitter', stat_results)
        
        # Figure 3: Intervention effectiveness
        self.plot_intervention_effectiveness(data_dict)
        
        # Figure 4: Learning curve (if rewards available)
        if rewards is not None:
            self.plot_learning_curve(rewards)
        
        # Figure 5: Correlation matrix (using RL data as reference)
        if 'rl' in data_dict:
            self.plot_correlation_matrix(data_dict['rl'])
        
        # Figure 6: Intervention timing
        self.plot_intervention_timing(data_dict)
        
        print(f"\nAll figures saved to: {self.output_dir}")


def main():
    """Demo with existing simulation data."""
    import os
    
    # Load existing data
    data_dict = {}
    for mode in ['rl', 'fixed', 'random']:
        filename = f"simulation_results_{mode}.csv"
        if os.path.exists(filename):
            data_dict[mode] = pd.read_csv(filename)
            print(f"Loaded {filename}: {len(data_dict[mode])} rows")
    
    if not data_dict:
        print("No simulation data found. Run simulation first.")
        return
    
    # Generate figures
    figures = PublicationFigures()
    figures.generate_all(data_dict)


if __name__ == "__main__":
    main()
