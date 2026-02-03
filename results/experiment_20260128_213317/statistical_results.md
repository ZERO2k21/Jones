## Statistical Analysis Results

### Descriptive Statistics

| Group | N | Mean ± SD | 95% CI |
|-------|---|-----------|--------|
| RL Agent | 30240 | 2.1027 ± 0.0950 | [2.1016, 2.1038] |
| Fixed Schedule | 30240 | 2.0650 ± 0.1154 | [2.0637, 2.0663] |
| Random Baseline | 30240 | 2.0938 ± 0.1003 | [2.0927, 2.0949] |

### Omnibus Test

- **Test**: Kruskal-Wallis H test
- **Statistic**: 1751.0747
- **p-value**: p < 0.001
- **Significant**: Yes ✓

### Post-hoc Pairwise Comparisons

*Bonferroni-corrected α = 0.0167*

| Comparison | Cohen's d | p-value | Significant |
|------------|-----------|---------|-------------|
| RL Agent vs Fixed Schedule | 0.356 (small) | p < 0.001 | Yes ✓ |
| RL Agent vs Random Baseline | 0.091 (negligible) | p < 0.001 | Yes ✓ |
| Fixed Schedule vs Random Baseline | -0.266 (small) | p < 0.001 | Yes ✓ |