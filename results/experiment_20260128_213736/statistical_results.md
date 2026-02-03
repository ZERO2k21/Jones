## Statistical Analysis Results

### Descriptive Statistics

| Group | N | Mean ± SD | 95% CI |
|-------|---|-----------|--------|
| RL Agent | 30240 | 2.1014 ± 0.0880 | [2.1004, 2.1024] |
| Fixed Schedule | 30240 | 2.0729 ± 0.1094 | [2.0717, 2.0741] |
| Random Baseline | 30240 | 2.0959 ± 0.0988 | [2.0948, 2.0970] |

### Omnibus Test

- **Test**: Kruskal-Wallis H test
- **Statistic**: 1028.9278
- **p-value**: p < 0.001
- **Significant**: Yes ✓

### Post-hoc Pairwise Comparisons

*Bonferroni-corrected α = 0.0167*

| Comparison | Cohen's d | p-value | Significant |
|------------|-----------|---------|-------------|
| RL Agent vs Fixed Schedule | 0.287 (small) | p < 0.001 | Yes ✓ |
| RL Agent vs Random Baseline | 0.059 (negligible) | p = 0.004 | Yes ✓ |
| Fixed Schedule vs Random Baseline | -0.220 (small) | p < 0.001 | Yes ✓ |