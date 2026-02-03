## Omnibus Test Results

- **Test**: Kruskal-Wallis H test
- **Statistic**: 2920.0867
- **p-value**: < 0.001***
- **Significant at α = 0.05**: Yes

## Post-hoc Pairwise Comparisons

*Bonferroni-corrected α = 0.0167*

| Comparison | Test | Statistic | p-value | Cohen's d | Significant |
|------------|------|-----------|---------|-----------|-------------|
| RL Agent vs Fixed Schedule | Mann-Whitney U test | 563266189.000 | < 0.001*** | 0.425 (small) | ✓ |
| RL Agent vs Random Baseline | Mann-Whitney U test | 469202516.000 | < 0.001*** | 0.054 (negligible) | ✓ |
| Fixed Schedule vs Random Baseline | Mann-Whitney U test | 363418468.500 | < 0.001*** | -0.369 (small) | ✓ |