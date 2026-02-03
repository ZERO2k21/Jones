## Statistical Analysis Results

### Descriptive Statistics

| Group | N | Mean ± SD | 95% CI |
|-------|---|-----------|--------|
| RL Agent | 30240 | 2.0976 ± 0.0889 | [2.0966, 2.0986] |
| Fixed Schedule | 30240 | 2.0458 ± 0.1208 | [2.0444, 2.0472] |
| Random Baseline | 30240 | 2.0922 ± 0.1017 | [2.0910, 2.0933] |

### Omnibus Test

- **Test**: Kruskal-Wallis H test
- **Statistic**: 3454.8230
- **p-value**: p < 0.001
- **Significant**: Yes ✓

### Post-hoc Pairwise Comparisons

*Bonferroni-corrected α = 0.0167*

| Comparison | Cohen's d | p-value | Significant |
|------------|-----------|---------|-------------|
| RL Agent vs Fixed Schedule | 0.488 (small) | p < 0.001 | Yes ✓ |
| RL Agent vs Random Baseline | 0.057 (negligible) | p = 0.04 | No |
| Fixed Schedule vs Random Baseline | -0.415 (small) | p < 0.001 | Yes ✓ |