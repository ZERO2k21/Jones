## Omnibus Test Results

- **Test**: Kruskal-Wallis H test
- **Statistic**: 1751.0747
- **p-value**: < 0.001***
- **Significant at α = 0.05**: Yes

## Post-hoc Pairwise Comparisons

*Bonferroni-corrected α = 0.0167*

| Comparison | Test | Statistic | p-value | Cohen's d | Significant |
|------------|------|-----------|---------|-----------|-------------|
| RL Agent vs Fixed Schedule | Mann-Whitney U test | 543406317.000 | < 0.001*** | 0.356 (small) | ✓ |
| RL Agent vs Random Baseline | Mann-Whitney U test | 478669249.500 | < 0.001*** | 0.091 (negligible) | ✓ |
| Fixed Schedule vs Random Baseline | Mann-Whitney U test | 392270389.000 | < 0.001*** | -0.266 (small) | ✓ |