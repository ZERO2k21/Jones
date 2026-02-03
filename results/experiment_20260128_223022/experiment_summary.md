# Experiment Summary Report

**Generated**: 2026-01-28 22:50:18

## Configuration

- **Random Seed**: 42
- **Number of Users**: 30
- **Duration**: 168 hours per user
- **Modes Tested**: rl, fixed, random

## Key Findings

### Average Fatigue (Entropy) by Strategy

| Strategy | Mean Entropy | Improvement vs Random |
|----------|--------------|----------------------|
| RL Agent | 2.0976 | -0.1% |
| Fixed Schedule | 2.0431 | 2.5% |
| Random Baseline | 2.0948 | - |

**Best Performing Strategy**: FIXED (lowest average fatigue)

### Statistical Significance

- **Omnibus Test**: Kruskal-Wallis H test
- **p-value**: < 0.001
- **Significant at α = 0.05**: Yes ✓


## Conclusion

> **Significant differences were found between strategies. The fixed approach showed the lowest average fatigue levels.**

## Output Files

- `data/` - Raw simulation data (CSV)
- `figures/` - Publication-ready figures (PNG, PDF)
- `tables/` - Results tables (LaTeX, Markdown, CSV)
- `statistical_results.md` - Full statistical analysis