"""
Statistical Analysis Module for Journal Publication

Provides rigorous statistical tests for comparing intervention strategies:
- Hypothesis testing (t-tests, Wilcoxon, ANOVA)
- Effect size calculations (Cohen's d, eta-squared)
- Confidence intervals
- Publication-ready summary outputs

Author: Research Team
Target: IEEE Transactions on Human-Machine Systems
"""

import numpy as np
import pandas as pd
from scipy import stats
from scipy.stats import ttest_ind, ttest_rel, wilcoxon, mannwhitneyu
from scipy.stats import f_oneway, kruskal, shapiro, levene
from typing import Dict, List, Tuple, Optional
import warnings


class StatisticalAnalyzer:
    """
    Comprehensive statistical analysis for micro-break intervention experiments.
    Implements IEEE-standard reporting with effect sizes and confidence intervals.
    """
    
    def __init__(self, alpha: float = 0.05):
        """
        Initialize analyzer with significance level.
        
        Args:
            alpha: Significance level (default 0.05 for 95% confidence)
        """
        self.alpha = alpha
        self.results = {}
    
    # ==================== Descriptive Statistics ====================
    
    def descriptive_stats(self, data: np.ndarray, name: str = "Variable") -> Dict:
        """
        Calculate comprehensive descriptive statistics.
        
        Returns dict with: mean, std, median, IQR, min, max, n, 95% CI
        """
        n = len(data)
        mean = np.mean(data)
        std = np.std(data, ddof=1)  # Sample std
        sem = std / np.sqrt(n)
        
        # 95% CI using t-distribution
        t_crit = stats.t.ppf(1 - self.alpha/2, df=n-1)
        ci_lower = mean - t_crit * sem
        ci_upper = mean + t_crit * sem
        
        return {
            'name': name,
            'n': n,
            'mean': mean,
            'std': std,
            'sem': sem,
            'median': np.median(data),
            'q25': np.percentile(data, 25),
            'q75': np.percentile(data, 75),
            'min': np.min(data),
            'max': np.max(data),
            'ci_lower': ci_lower,
            'ci_upper': ci_upper,
            'ci_str': f"{mean:.4f} [{ci_lower:.4f}, {ci_upper:.4f}]"
        }
    
    # ==================== Normality Tests ====================
    
    def test_normality(self, data: np.ndarray) -> Tuple[bool, float]:
        """
        Test for normality using Shapiro-Wilk test.
        
        Returns:
            (is_normal, p_value): Tuple indicating if data is normally distributed
        """
        if len(data) < 3:
            return True, 1.0  # Can't test with < 3 samples
        
        # Shapiro-Wilk works best for n < 5000
        if len(data) > 5000:
            # Use random subsample
            data = np.random.choice(data, 5000, replace=False)
        
        stat, p_value = shapiro(data)
        is_normal = p_value > self.alpha
        
        return is_normal, p_value
    
    def test_homogeneity_of_variance(self, *groups) -> Tuple[bool, float]:
        """
        Test for homogeneity of variance using Levene's test.
        
        Returns:
            (is_homogeneous, p_value)
        """
        stat, p_value = levene(*groups)
        is_homogeneous = p_value > self.alpha
        
        return is_homogeneous, p_value
    
    # ==================== Effect Size Calculations ====================
    
    def cohens_d(self, group1: np.ndarray, group2: np.ndarray, 
                 paired: bool = False) -> Tuple[float, str]:
        """
        Calculate Cohen's d effect size.
        
        Args:
            group1, group2: Data arrays to compare
            paired: If True, use repeated measures formula
            
        Returns:
            (d_value, interpretation): Effect size and qualitative interpretation
        """
        n1, n2 = len(group1), len(group2)
        mean1, mean2 = np.mean(group1), np.mean(group2)
        
        if paired:
            # For repeated measures: use std of differences
            diff = group1 - group2
            d = np.mean(diff) / np.std(diff, ddof=1)
        else:
            # Pooled standard deviation
            var1 = np.var(group1, ddof=1)
            var2 = np.var(group2, ddof=1)
            pooled_std = np.sqrt(((n1-1)*var1 + (n2-1)*var2) / (n1+n2-2))
            d = (mean1 - mean2) / pooled_std
        
        # Interpretation (Cohen, 1988)
        abs_d = abs(d)
        if abs_d < 0.2:
            interpretation = "negligible"
        elif abs_d < 0.5:
            interpretation = "small"
        elif abs_d < 0.8:
            interpretation = "medium"
        else:
            interpretation = "large"
        
        return d, interpretation
    
    def eta_squared(self, ss_between: float, ss_total: float) -> Tuple[float, str]:
        """
        Calculate eta-squared effect size for ANOVA.
        
        Returns:
            (eta_sq, interpretation)
        """
        eta_sq = ss_between / ss_total
        
        # Interpretation
        if eta_sq < 0.01:
            interpretation = "negligible"
        elif eta_sq < 0.06:
            interpretation = "small"
        elif eta_sq < 0.14:
            interpretation = "medium"
        else:
            interpretation = "large"
        
        return eta_sq, interpretation
    
    # ==================== Two-Group Comparisons ====================
    
    def compare_two_groups(self, group1: np.ndarray, group2: np.ndarray,
                           names: Tuple[str, str] = ("Group 1", "Group 2"),
                           paired: bool = False) -> Dict:
        """
        Comprehensive two-group comparison with automatic test selection.
        
        Automatically selects:
        - Paired/independent t-test if data is normal
        - Wilcoxon/Mann-Whitney U if data is non-normal
        
        Returns comprehensive results dictionary.
        """
        group1 = np.array(group1)
        group2 = np.array(group2)
        
        # Descriptive stats
        desc1 = self.descriptive_stats(group1, names[0])
        desc2 = self.descriptive_stats(group2, names[1])
        
        # Check assumptions
        normal1, p_normal1 = self.test_normality(group1)
        normal2, p_normal2 = self.test_normality(group2)
        both_normal = normal1 and normal2
        
        results = {
            'group1_name': names[0],
            'group2_name': names[1],
            'group1_stats': desc1,
            'group2_stats': desc2,
            'normality': {
                'group1_normal': normal1,
                'group1_p': p_normal1,
                'group2_normal': normal2,
                'group2_p': p_normal2
            }
        }
        
        # Select appropriate test
        if paired:
            if both_normal:
                stat, p_value = ttest_rel(group1, group2)
                test_name = "Paired t-test"
            else:
                stat, p_value = wilcoxon(group1, group2)
                test_name = "Wilcoxon signed-rank test"
        else:
            if both_normal:
                # Check variance homogeneity
                homo, p_homo = self.test_homogeneity_of_variance(group1, group2)
                stat, p_value = ttest_ind(group1, group2, equal_var=homo)
                test_name = "Independent t-test" + (" (Welch's)" if not homo else "")
                results['variance_homogeneity'] = {'homogeneous': homo, 'p': p_homo}
            else:
                stat, p_value = mannwhitneyu(group1, group2, alternative='two-sided')
                test_name = "Mann-Whitney U test"
        
        # Effect size
        d, d_interp = self.cohens_d(group1, group2, paired=paired)
        
        # Significance
        significant = p_value < self.alpha
        
        results.update({
            'test_name': test_name,
            'statistic': stat,
            'p_value': p_value,
            'significant': significant,
            'cohens_d': d,
            'effect_size_interpretation': d_interp,
            'alpha': self.alpha
        })
        
        return results
    
    # ==================== Multi-Group Comparisons ====================
    
    def compare_multiple_groups(self, groups: List[np.ndarray],
                                 names: List[str]) -> Dict:
        """
        Compare 3+ groups using ANOVA or Kruskal-Wallis.
        Includes post-hoc pairwise comparisons.
        
        Args:
            groups: List of data arrays
            names: Names for each group
            
        Returns:
            Comprehensive results with omnibus test and post-hoc comparisons
        """
        # Check normality for all groups
        normality_results = []
        all_normal = True
        for i, g in enumerate(groups):
            is_normal, p = self.test_normality(g)
            normality_results.append({'name': names[i], 'normal': is_normal, 'p': p})
            if not is_normal:
                all_normal = False
        
        results = {
            'n_groups': len(groups),
            'group_names': names,
            'normality': normality_results,
            'assumptions_met': all_normal
        }
        
        # Descriptive stats for each group
        results['descriptive'] = [self.descriptive_stats(g, n) for g, n in zip(groups, names)]
        
        # Omnibus test
        if all_normal:
            stat, p_value = f_oneway(*groups)
            test_name = "One-way ANOVA"
            
            # Calculate eta-squared
            grand_mean = np.mean(np.concatenate(groups))
            ss_between = sum(len(g) * (np.mean(g) - grand_mean)**2 for g in groups)
            ss_total = sum(np.sum((g - grand_mean)**2) for g in groups)
            eta_sq, eta_interp = self.eta_squared(ss_between, ss_total)
            
            results['eta_squared'] = eta_sq
            results['effect_size_interpretation'] = eta_interp
        else:
            stat, p_value = kruskal(*groups)
            test_name = "Kruskal-Wallis H test"
            
            # Calculate epsilon-squared (effect size for Kruskal-Wallis)
            n_total = sum(len(g) for g in groups)
            epsilon_sq = (stat - len(groups) + 1) / (n_total - len(groups))
            results['epsilon_squared'] = max(0, epsilon_sq)  # Can be negative
        
        results.update({
            'test_name': test_name,
            'statistic': stat,
            'p_value': p_value,
            'significant': p_value < self.alpha
        })
        
        # Post-hoc pairwise comparisons (if omnibus is significant)
        if p_value < self.alpha:
            posthoc = []
            n_comparisons = len(groups) * (len(groups) - 1) // 2
            bonferroni_alpha = self.alpha / n_comparisons
            
            for i in range(len(groups)):
                for j in range(i+1, len(groups)):
                    comparison = self.compare_two_groups(
                        groups[i], groups[j], 
                        names=(names[i], names[j]),
                        paired=False
                    )
                    comparison['bonferroni_significant'] = comparison['p_value'] < bonferroni_alpha
                    posthoc.append(comparison)
            
            results['posthoc'] = posthoc
            results['bonferroni_alpha'] = bonferroni_alpha
        
        return results
    
    # ==================== Report Generation ====================
    
    def format_p_value(self, p: float) -> str:
        """Format p-value for publication (e.g., p < 0.001)"""
        if p < 0.001:
            return "p < 0.001"
        elif p < 0.01:
            return f"p = {p:.3f}"
        else:
            return f"p = {p:.2f}"
    
    def get_significance_stars(self, p: float) -> str:
        """Get significance stars for plots (* p<0.05, ** p<0.01, *** p<0.001)"""
        if p < 0.001:
            return "***"
        elif p < 0.01:
            return "**"
        elif p < 0.05:
            return "*"
        else:
            return "ns"
    
    def generate_latex_table(self, results: Dict, caption: str = "Results") -> str:
        """
        Generate LaTeX table from comparison results.
        IEEE format compatible.
        """
        lines = [
            r"\begin{table}[htbp]",
            r"\caption{" + caption + "}",
            r"\label{tab:results}",
            r"\centering",
            r"\begin{tabular}{lcccc}",
            r"\hline",
            r"\textbf{Metric} & \textbf{Mean $\pm$ SD} & \textbf{95\% CI} & \textbf{Test} & \textbf{p-value} \\",
            r"\hline"
        ]
        
        if 'descriptive' in results:
            for desc in results['descriptive']:
                line = f"{desc['name']} & {desc['mean']:.3f} $\\pm$ {desc['std']:.3f} & "
                line += f"[{desc['ci_lower']:.3f}, {desc['ci_upper']:.3f}] & & \\\\"
                lines.append(line)
        
        if 'test_name' in results:
            lines.append(r"\hline")
            lines.append(f"Omnibus Test & & & {results['test_name']} & {self.format_p_value(results['p_value'])} \\\\")
        
        lines.extend([
            r"\hline",
            r"\end{tabular}",
            r"\end{table}"
        ])
        
        return "\n".join(lines)
    
    def generate_markdown_summary(self, results: Dict) -> str:
        """Generate markdown-formatted summary of results."""
        lines = ["## Statistical Analysis Results\n"]
        
        # Descriptive stats
        if 'descriptive' in results:
            lines.append("### Descriptive Statistics\n")
            lines.append("| Group | N | Mean ± SD | 95% CI |")
            lines.append("|-------|---|-----------|--------|")
            for desc in results['descriptive']:
                lines.append(f"| {desc['name']} | {desc['n']} | {desc['mean']:.4f} ± {desc['std']:.4f} | [{desc['ci_lower']:.4f}, {desc['ci_upper']:.4f}] |")
            lines.append("")
        
        # Omnibus test
        if 'test_name' in results:
            lines.append("### Omnibus Test\n")
            lines.append(f"- **Test**: {results['test_name']}")
            lines.append(f"- **Statistic**: {results['statistic']:.4f}")
            lines.append(f"- **p-value**: {self.format_p_value(results['p_value'])}")
            if 'eta_squared' in results:
                lines.append(f"- **Effect Size (η²)**: {results['eta_squared']:.4f} ({results['effect_size_interpretation']})")
            lines.append(f"- **Significant**: {'Yes ✓' if results['significant'] else 'No'}")
            lines.append("")
        
        # Post-hoc
        if 'posthoc' in results:
            lines.append("### Post-hoc Pairwise Comparisons\n")
            lines.append(f"*Bonferroni-corrected α = {results['bonferroni_alpha']:.4f}*\n")
            lines.append("| Comparison | Cohen's d | p-value | Significant |")
            lines.append("|------------|-----------|---------|-------------|")
            for ph in results['posthoc']:
                sig = "Yes ✓" if ph['bonferroni_significant'] else "No"
                lines.append(f"| {ph['group1_name']} vs {ph['group2_name']} | {ph['cohens_d']:.3f} ({ph['effect_size_interpretation']}) | {self.format_p_value(ph['p_value'])} | {sig} |")
        
        return "\n".join(lines)


def analyze_experiment_data(rl_data: pd.DataFrame, 
                            fixed_data: pd.DataFrame,
                            random_data: pd.DataFrame,
                            metric: str = 'Entropy') -> Dict:
    """
    Convenience function to analyze experiment results.
    
    Args:
        rl_data, fixed_data, random_data: DataFrames from simulation
        metric: Column name to analyze (e.g., 'Entropy', 'Jitter')
        
    Returns:
        Comprehensive statistical analysis results
    """
    analyzer = StatisticalAnalyzer()
    
    groups = [
        rl_data[metric].values,
        fixed_data[metric].values,
        random_data[metric].values
    ]
    names = ["RL Agent", "Fixed Schedule", "Random Baseline"]
    
    return analyzer.compare_multiple_groups(groups, names)


if __name__ == "__main__":
    # Demo with synthetic data
    np.random.seed(42)
    
    # Simulate three conditions
    rl_fatigue = np.random.normal(2.05, 0.1, 1000)  # Lower = better
    fixed_fatigue = np.random.normal(2.10, 0.12, 1000)
    random_fatigue = np.random.normal(2.12, 0.15, 1000)
    
    analyzer = StatisticalAnalyzer()
    results = analyzer.compare_multiple_groups(
        [rl_fatigue, fixed_fatigue, random_fatigue],
        ["RL Agent", "Fixed Schedule", "Random Baseline"]
    )
    
    print(analyzer.generate_markdown_summary(results))
