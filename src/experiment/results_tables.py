"""
Results Tables Generator

Generates publication-ready tables in multiple formats:
- LaTeX (IEEE-compatible)
- Markdown (for README/documentation)
- CSV (for further analysis)

Author: Research Team
Target: IEEE Transactions on Human-Machine Systems
"""

import numpy as np
import pandas as pd
from typing import Dict, List, Optional
import os
from datetime import datetime


class ResultsTableGenerator:
    """
    Generate publication-ready results tables.
    """
    
    def __init__(self, output_dir: str = "results/tables"):
        """Initialize with output directory."""
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)
    
    def _save_table(self, content: str, name: str, extension: str):
        """Save table to file."""
        path = os.path.join(self.output_dir, f"{name}.{extension}")
        with open(path, 'w', encoding='utf-8') as f:
            f.write(content)
        print(f"Saved: {path}")
        return path
    
    # ==================== Summary Statistics Table ====================
    
    def generate_summary_table(self, 
                               data_dict: Dict[str, pd.DataFrame],
                               metrics: List[str] = None) -> Dict[str, str]:
        """
        Generate Table 1: Summary Statistics.
        
        Returns dict with 'latex', 'markdown', 'csv' keys.
        """
        if metrics is None:
            metrics = ['Entropy', 'Jitter', 'Noise_dB', 'Time_Since_Break']
        
        rows = []
        
        for mode, df in data_dict.items():
            mode_label = {'rl': 'RL Agent', 'fixed': 'Fixed Schedule', 
                         'random': 'Random Baseline'}.get(mode, mode)
            
            for metric in metrics:
                if metric in df.columns:
                    values = df[metric].values
                    n = len(values)
                    mean = np.mean(values)
                    std = np.std(values, ddof=1)
                    median = np.median(values)
                    sem = std / np.sqrt(n)
                    ci_lower = mean - 1.96 * sem
                    ci_upper = mean + 1.96 * sem
                    
                    rows.append({
                        'Strategy': mode_label,
                        'Metric': metric,
                        'N': n,
                        'Mean': mean,
                        'SD': std,
                        'Median': median,
                        'CI_Lower': ci_lower,
                        'CI_Upper': ci_upper
                    })
        
        results_df = pd.DataFrame(rows)
        
        # Generate outputs
        outputs = {
            'latex': self._summary_to_latex(results_df),
            'markdown': self._summary_to_markdown(results_df),
            'csv': results_df.to_csv(index=False)
        }
        
        # Save files
        self._save_table(outputs['latex'], 'summary_statistics', 'tex')
        self._save_table(outputs['markdown'], 'summary_statistics', 'md')
        self._save_table(outputs['csv'], 'summary_statistics', 'csv')
        
        return outputs
    
    def _summary_to_latex(self, df: pd.DataFrame) -> str:
        """Convert summary to IEEE LaTeX format."""
        lines = [
            r"\begin{table}[htbp]",
            r"\caption{Summary Statistics by Intervention Strategy}",
            r"\label{tab:summary}",
            r"\centering",
            r"\small",
            r"\begin{tabular}{llrrr}",
            r"\hline",
            r"\textbf{Strategy} & \textbf{Metric} & \textbf{Mean $\pm$ SD} & \textbf{Median} & \textbf{95\% CI} \\",
            r"\hline"
        ]
        
        current_strategy = None
        for _, row in df.iterrows():
            strategy = row['Strategy'] if row['Strategy'] != current_strategy else ""
            current_strategy = row['Strategy']
            
            line = f"{strategy} & {row['Metric']} & "
            line += f"{row['Mean']:.3f} $\\pm$ {row['SD']:.3f} & "
            line += f"{row['Median']:.3f} & "
            line += f"[{row['CI_Lower']:.3f}, {row['CI_Upper']:.3f}] \\\\"
            lines.append(line)
            
            # Add horizontal line between strategies
            if strategy:
                lines.insert(-1, r"\hline")
        
        lines.extend([
            r"\hline",
            r"\end{tabular}",
            r"\end{table}"
        ])
        
        return "\n".join(lines)
    
    def _summary_to_markdown(self, df: pd.DataFrame) -> str:
        """Convert summary to Markdown."""
        lines = [
            "# Summary Statistics by Intervention Strategy",
            "",
            "| Strategy | Metric | Mean ± SD | Median | 95% CI |",
            "|----------|--------|-----------|--------|--------|"
        ]
        
        for _, row in df.iterrows():
            line = f"| {row['Strategy']} | {row['Metric']} | "
            line += f"{row['Mean']:.3f} ± {row['SD']:.3f} | "
            line += f"{row['Median']:.3f} | "
            line += f"[{row['CI_Lower']:.3f}, {row['CI_Upper']:.3f}] |"
            lines.append(line)
        
        return "\n".join(lines)
    
    # ==================== Statistical Tests Table ====================
    
    def generate_statistical_tests_table(self, 
                                          stat_results: Dict) -> Dict[str, str]:
        """
        Generate Table 2: Statistical Test Results.
        
        Args:
            stat_results: Output from StatisticalAnalyzer.compare_multiple_groups()
        """
        outputs = {}
        
        # Omnibus test section
        omnibus_lines = [
            "## Omnibus Test Results",
            "",
            f"- **Test**: {stat_results.get('test_name', 'N/A')}",
            f"- **Statistic**: {stat_results.get('statistic', 0):.4f}",
            f"- **p-value**: {self._format_p(stat_results.get('p_value', 1))}",
        ]
        
        if 'eta_squared' in stat_results:
            omnibus_lines.append(f"- **Effect Size (η²)**: {stat_results['eta_squared']:.4f} ({stat_results.get('effect_size_interpretation', 'N/A')})")
        
        omnibus_lines.append(f"- **Significant at α = 0.05**: {'Yes' if stat_results.get('significant', False) else 'No'}")
        
        # Post-hoc section
        posthoc_lines = ["", "## Post-hoc Pairwise Comparisons", ""]
        
        if 'posthoc' in stat_results:
            posthoc_lines.append(f"*Bonferroni-corrected α = {stat_results.get('bonferroni_alpha', 0.05/3):.4f}*")
            posthoc_lines.append("")
            posthoc_lines.append("| Comparison | Test | Statistic | p-value | Cohen's d | Significant |")
            posthoc_lines.append("|------------|------|-----------|---------|-----------|-------------|")
            
            for ph in stat_results['posthoc']:
                sig = "✓" if ph.get('bonferroni_significant', False) else "—"
                line = f"| {ph['group1_name']} vs {ph['group2_name']} | "
                line += f"{ph.get('test_name', 'N/A')} | "
                line += f"{ph.get('statistic', 0):.3f} | "
                line += f"{self._format_p(ph.get('p_value', 1))} | "
                line += f"{ph.get('cohens_d', 0):.3f} ({ph.get('effect_size_interpretation', 'N/A')}) | "
                line += f"{sig} |"
                posthoc_lines.append(line)
        
        outputs['markdown'] = "\n".join(omnibus_lines + posthoc_lines)
        outputs['latex'] = self._stat_tests_to_latex(stat_results)
        
        self._save_table(outputs['markdown'], 'statistical_tests', 'md')
        self._save_table(outputs['latex'], 'statistical_tests', 'tex')
        
        return outputs
    
    def _stat_tests_to_latex(self, stat_results: Dict) -> str:
        """Convert statistical tests to LaTeX."""
        lines = [
            r"\begin{table}[htbp]",
            r"\caption{Statistical Comparison of Intervention Strategies}",
            r"\label{tab:statistics}",
            r"\centering",
            r"\small",
            r"\begin{tabular}{lcccc}",
            r"\hline",
            r"\textbf{Comparison} & \textbf{Statistic} & \textbf{p-value} & \textbf{Cohen's d} & \textbf{Sig.} \\",
            r"\hline",
        ]
        
        # Omnibus
        sig = r"\checkmark" if stat_results.get('significant', False) else "—"
        lines.append(f"Omnibus ({stat_results.get('test_name', 'ANOVA')}) & "
                    f"{stat_results.get('statistic', 0):.3f} & "
                    f"{self._format_p_latex(stat_results.get('p_value', 1))} & "
                    f"$\\eta^2$ = {stat_results.get('eta_squared', 0):.3f} & {sig} \\\\")
        lines.append(r"\hline")
        
        # Post-hoc
        if 'posthoc' in stat_results:
            for ph in stat_results['posthoc']:
                sig = r"\checkmark" if ph.get('bonferroni_significant', False) else "—"
                lines.append(f"{ph['group1_name']} vs {ph['group2_name']} & "
                           f"{ph.get('statistic', 0):.3f} & "
                           f"{self._format_p_latex(ph.get('p_value', 1))} & "
                           f"{ph.get('cohens_d', 0):.3f} & {sig} \\\\")
        
        lines.extend([
            r"\hline",
            r"\multicolumn{5}{l}{\footnotesize Note: $^*p < 0.05$, $^{**}p < 0.01$, $^{***}p < 0.001$} \\",
            r"\end{tabular}",
            r"\end{table}"
        ])
        
        return "\n".join(lines)
    
    def _format_p(self, p: float) -> str:
        """Format p-value for Markdown."""
        if p < 0.001:
            return "< 0.001***"
        elif p < 0.01:
            return f"{p:.3f}**"
        elif p < 0.05:
            return f"{p:.3f}*"
        else:
            return f"{p:.3f}"
    
    def _format_p_latex(self, p: float) -> str:
        """Format p-value for LaTeX."""
        if p < 0.001:
            return "$< 0.001^{***}$"
        elif p < 0.01:
            return f"${p:.3f}^{{**}}$"
        elif p < 0.05:
            return f"${p:.3f}^{{*}}$"
        else:
            return f"${p:.3f}$"
    
    # ==================== Intervention Breakdown Table ====================
    
    def generate_intervention_table(self, 
                                     data_dict: Dict[str, pd.DataFrame]) -> Dict[str, str]:
        """
        Generate Table 3: Intervention Breakdown.
        """
        action_types = ['Eye Rest', 'Stretch', 'Hydrate', 'Posture']
        rows = []
        
        for mode, df in data_dict.items():
            mode_label = {'rl': 'RL Agent', 'fixed': 'Fixed Schedule', 
                         'random': 'Random Baseline'}.get(mode, mode)
            
            total_interventions = (df['Action_Proposed'] != 'None').sum()
            total_steps = len(df)
            
            for action in action_types:
                count = (df['Action_Proposed'] == action).sum()
                helpful = ((df['Action_Proposed'] == action) & 
                          (df['User_Feedback'] == 'Helpful')).sum()
                
                rows.append({
                    'Strategy': mode_label,
                    'Intervention': action,
                    'Count': count,
                    'Percentage': count / total_steps * 100 if total_steps > 0 else 0,
                    'Acceptance_Rate': helpful / count * 100 if count > 0 else 0
                })
        
        results_df = pd.DataFrame(rows)
        
        # Markdown output
        md_lines = [
            "# Intervention Breakdown by Strategy",
            "",
            "| Strategy | Intervention | Count | % of Session | Acceptance Rate |",
            "|----------|--------------|-------|--------------|-----------------|"
        ]
        
        for _, row in results_df.iterrows():
            md_lines.append(f"| {row['Strategy']} | {row['Intervention']} | "
                          f"{row['Count']} | {row['Percentage']:.1f}% | "
                          f"{row['Acceptance_Rate']:.1f}% |")
        
        outputs = {
            'markdown': "\n".join(md_lines),
            'csv': results_df.to_csv(index=False)
        }
        
        self._save_table(outputs['markdown'], 'intervention_breakdown', 'md')
        self._save_table(outputs['csv'], 'intervention_breakdown', 'csv')
        
        return outputs
    
    # ==================== Generate All Tables ====================
    
    def generate_all(self, 
                     data_dict: Dict[str, pd.DataFrame],
                     stat_results: Optional[Dict] = None):
        """
        Generate all publication tables.
        
        Args:
            data_dict: {'rl': df, 'fixed': df, 'random': df}
            stat_results: Results from statistical analysis
        """
        print("Generating publication tables...")
        
        # Table 1: Summary Statistics
        self.generate_summary_table(data_dict)
        
        # Table 2: Statistical Tests
        if stat_results:
            self.generate_statistical_tests_table(stat_results)
        
        # Table 3: Intervention Breakdown
        self.generate_intervention_table(data_dict)
        
        print(f"\nAll tables saved to: {self.output_dir}")


if __name__ == "__main__":
    # Demo
    print("Results Table Generator - Demo")
    print("Run with actual data from simulation.")
