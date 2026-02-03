## Omnibus Test Results

- **Test**: Kruskal-Wallis H test
- **Statistic**: 3454.8230
- **p-value**: < 0.001***
- **Significant at α = 0.05**: Yes

## Post-hoc Pairwise Comparisons

*Bonferroni-corrected α = 0.0167*

| Comparison | Test | Statistic | p-value | Cohen's d | Significant |
|------------|------|-----------|---------|-----------|-------------|
| RL Agent vs Fixed Schedule | Mann-Whitney U test | 571065506.000 | < 0.001*** | 0.488 (small) | ✓ |
| RL Agent vs Random Baseline | Mann-Whitney U test | 461720558.000 | 0.036* | 0.057 (negligible) | — |
| Fixed Schedule vs Random Baseline | Mann-Whitney U test | 352761360.500 | < 0.001*** | -0.415 (small) | ✓ |