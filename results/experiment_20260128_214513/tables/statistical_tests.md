## Omnibus Test Results

- **Test**: Kruskal-Wallis H test
- **Statistic**: 42392.9553
- **p-value**: < 0.001***
- **Significant at α = 0.05**: Yes

## Post-hoc Pairwise Comparisons

*Bonferroni-corrected α = 0.0167*

| Comparison | Test | Statistic | p-value | Cohen's d | Significant |
|------------|------|-----------|---------|-----------|-------------|
| RL Agent vs Fixed Schedule | Mann-Whitney U test | 58031344584.500 | < 0.001*** | 0.518 (medium) | ✓ |
| RL Agent vs Random Baseline | Mann-Whitney U test | 45577468036.500 | 0.032* | 0.030 (negligible) | — |
| Fixed Schedule vs Random Baseline | Mann-Whitney U test | 33820881245.000 | < 0.001*** | -0.471 (small) | ✓ |