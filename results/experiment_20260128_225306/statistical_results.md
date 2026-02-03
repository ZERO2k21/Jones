## Statistical Analysis Results

### Descriptive Statistics

| Group | N | Mean ± SD | 95% CI |
|-------|---|-----------|--------|
| RL Agent | 302400 | 2.0977 ± 0.0887 | [2.0974, 2.0981] |
| Fixed Schedule | 302400 | 2.0431 ± 0.1193 | [2.0427, 2.0435] |
| Random Baseline | 302400 | 2.0948 ± 0.0996 | [2.0945, 2.0952] |

### Omnibus Test

- **Test**: Kruskal-Wallis H test
- **Statistic**: 42457.8213
- **p-value**: p < 0.001
- **Significant**: Yes ✓

### Post-hoc Pairwise Comparisons

*Bonferroni-corrected α = 0.0167*

| Comparison | Cohen's d | p-value | Significant |
|------------|-----------|---------|-------------|
| RL Agent vs Fixed Schedule | 0.520 (medium) | p < 0.001 | Yes ✓ |
| RL Agent vs Random Baseline | 0.031 (negligible) | p = 0.03 | No |
| Fixed Schedule vs Random Baseline | -0.471 (small) | p < 0.001 | Yes ✓ |