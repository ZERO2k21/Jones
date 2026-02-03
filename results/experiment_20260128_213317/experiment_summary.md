# Experiment Summary Report

**Generated**: 2026-01-28 21:36:36

## Configuration

- **Random Seed**: 200
- **Number of Users**: 3
- **Duration**: 168 hours per user
- **Modes Tested**: rl, fixed, random

## Key Findings

### Average Fatigue (Entropy) by Strategy

| Strategy | Mean Entropy | Improvement vs Random |
|----------|--------------|----------------------|
| RL Agent | 2.1027 | -0.4% |
| Fixed Schedule | 2.0650 | 1.4% |
| Random Baseline | 2.0938 | - |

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