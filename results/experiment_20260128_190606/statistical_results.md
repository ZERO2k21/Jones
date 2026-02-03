## Statistical Analysis Results

### Descriptive Statistics

| Group | N | Mean ± SD | 95% CI |
|-------|---|-----------|--------|
| RL Agent | 2160 | 2.1070 ± 0.0897 | [2.1032, 2.1108] |
| Fixed Schedule | 2160 | 2.0447 ± 0.1173 | [2.0398, 2.0497] |
| Random Baseline | 2160 | 2.1008 ± 0.0977 | [2.0967, 2.1049] |

### Omnibus Test

- **Test**: Kruskal-Wallis H test
- **Statistic**: 400.4817
- **p-value**: p < 0.001
- **Significant**: Yes ✓

### Post-hoc Pairwise Comparisons

*Bonferroni-corrected α = 0.0167*

| Comparison | Cohen's d | p-value | Significant |
|------------|-----------|---------|-------------|
| RL Agent vs Fixed Schedule | 0.597 (medium) | p < 0.001 | Yes ✓ |
| RL Agent vs Random Baseline | 0.066 (negligible) | p = 0.13 | No |
| Fixed Schedule vs Random Baseline | -0.519 (medium) | p < 0.001 | Yes ✓ |