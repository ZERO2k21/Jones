## Statistical Analysis Results

### Descriptive Statistics

| Group | N | Mean ± SD | 95% CI |
|-------|---|-----------|--------|
| RL Agent | 302400 | 2.0976 ± 0.0890 | [2.0972, 2.0979] |
| Fixed Schedule | 302400 | 2.0431 ± 0.1193 | [2.0427, 2.0435] |
| Random Baseline | 302400 | 2.0948 ± 0.0996 | [2.0945, 2.0952] |

### Omnibus Test

- **Test**: Kruskal-Wallis H test
- **Statistic**: 42298.9750
- **p-value**: p < 0.001
- **Significant**: Yes ✓

### Post-hoc Pairwise Comparisons

*Bonferroni-corrected α = 0.0167*

| Comparison | Cohen's d | p-value | Significant |
|------------|-----------|---------|-------------|
| RL Agent vs Fixed Schedule | 0.518 (medium) | p < 0.001 | Yes ✓ |
| RL Agent vs Random Baseline | 0.029 (negligible) | p = 0.008 | Yes ✓ |
| Fixed Schedule vs Random Baseline | -0.471 (small) | p < 0.001 | Yes ✓ |