## Omnibus Test Results

- **Test**: Kruskal-Wallis H test
- **Statistic**: 1028.9278
- **p-value**: < 0.001***
- **Significant at α = 0.05**: Yes

## Post-hoc Pairwise Comparisons

*Bonferroni-corrected α = 0.0167*

| Comparison | Test | Statistic | p-value | Cohen's d | Significant |
|------------|------|-----------|---------|-----------|-------------|
| RL Agent vs Fixed Schedule | Mann-Whitney U test | 520816863.500 | < 0.001*** | 0.287 (small) | ✓ |
| RL Agent vs Random Baseline | Mann-Whitney U test | 463332560.500 | 0.004** | 0.059 (negligible) | ✓ |
| Fixed Schedule vs Random Baseline | Mann-Whitney U test | 402141766.000 | < 0.001*** | -0.220 (small) | ✓ |