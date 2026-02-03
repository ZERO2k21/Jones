## Statistical Analysis Results

### Descriptive Statistics

| Group | N | Mean ± SD | 95% CI |
|-------|---|-----------|--------|
| RL Agent | 30240 | 2.0991 ± 0.0965 | [2.0980, 2.1002] |
| Fixed Schedule | 30240 | 2.0536 ± 0.1164 | [2.0523, 2.0550] |
| Random Baseline | 30240 | 2.0938 ± 0.1006 | [2.0927, 2.0949] |

### Omnibus Test

- **Test**: Kruskal-Wallis H test
- **Statistic**: 2920.0867
- **p-value**: p < 0.001
- **Significant**: Yes ✓

### Post-hoc Pairwise Comparisons

*Bonferroni-corrected α = 0.0167*

| Comparison | Cohen's d | p-value | Significant |
|------------|-----------|---------|-------------|
| RL Agent vs Fixed Schedule | 0.425 (small) | p < 0.001 | Yes ✓ |
| RL Agent vs Random Baseline | 0.054 (negligible) | p < 0.001 | Yes ✓ |
| Fixed Schedule vs Random Baseline | -0.369 (small) | p < 0.001 | Yes ✓ |