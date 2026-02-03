## Omnibus Test Results

- **Test**: Kruskal-Wallis H test
- **Statistic**: 50974.7903
- **p-value**: < 0.001***
- **Significant at α = 0.05**: Yes

## Post-hoc Pairwise Comparisons

*Bonferroni-corrected α = 0.0167*

| Comparison | Test | Statistic | p-value | Cohen's d | Significant |
|------------|------|-----------|---------|-----------|-------------|
| RL Agent vs Fixed Schedule | Mann-Whitney U test | 60041552191.500 | < 0.001*** | 0.582 (medium) | ✓ |
| RL Agent vs Random Baseline | Mann-Whitney U test | 48115076117.500 | < 0.001*** | 0.107 (negligible) | ✓ |
| Fixed Schedule vs Random Baseline | Mann-Whitney U test | 33820881245.000 | < 0.001*** | -0.471 (small) | ✓ |