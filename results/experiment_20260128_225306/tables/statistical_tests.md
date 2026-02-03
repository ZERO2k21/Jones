## Omnibus Test Results

- **Test**: Kruskal-Wallis H test
- **Statistic**: 42457.8213
- **p-value**: < 0.001***
- **Significant at α = 0.05**: Yes

## Post-hoc Pairwise Comparisons

*Bonferroni-corrected α = 0.0167*

| Comparison | Test | Statistic | p-value | Cohen's d | Significant |
|------------|------|-----------|---------|-----------|-------------|
| RL Agent vs Fixed Schedule | Mann-Whitney U test | 58049837145.000 | < 0.001*** | 0.520 (medium) | ✓ |
| RL Agent vs Random Baseline | Mann-Whitney U test | 45575008181.500 | 0.029* | 0.031 (negligible) | — |
| Fixed Schedule vs Random Baseline | Mann-Whitney U test | 33820881245.000 | < 0.001*** | -0.471 (small) | ✓ |