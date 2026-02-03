## Omnibus Test Results

- **Test**: Kruskal-Wallis H test
- **Statistic**: 400.4817
- **p-value**: < 0.001***
- **Significant at α = 0.05**: Yes

## Post-hoc Pairwise Comparisons

*Bonferroni-corrected α = 0.0167*

| Comparison | Test | Statistic | p-value | Cohen's d | Significant |
|------------|------|-----------|---------|-----------|-------------|
| RL Agent vs Fixed Schedule | Mann-Whitney U test | 3073197.000 | < 0.001*** | 0.597 (medium) | ✓ |
| RL Agent vs Random Baseline | Mann-Whitney U test | 2394635.000 | 0.131 | 0.066 (negligible) | — |
| Fixed Schedule vs Random Baseline | Mann-Whitney U test | 1656686.500 | < 0.001*** | -0.519 (medium) | ✓ |