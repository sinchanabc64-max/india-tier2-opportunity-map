# Grounding Pack

## 1. Grounding Data

The assistant must treat the following project outputs as its source of truth.

| No. | Fact | Value | Source file |
|---|---|---|---|
| 1 | Raw demographic rows | 248 | Part A results |
| 2 | Raw digital economy rows | 246 | Part A results |
| 3 | Total 2011 population | 375457282 | Data fingerprint |
| 4 | Total per-capita income | 20888529 | Data fingerprint |
| 5 | Tier-2 district count | [ADD ACTUAL VALUE] | outputs/part_a_results.txt |
| 6 | Top state by growth | [ADD ACTUAL VALUE] | outputs/part_b_results.txt |
| 7 | Correlation above 0.70 | [ADD ACTUAL VALUE] | outputs/part_b_results.txt |
| 8 | Top-ranked district and score | [ADD ACTUAL VALUE] | outputs/part_c_top10.csv |
| 9 | Stable districts count | [ADD ACTUAL VALUE] | outputs/part_c_results.txt |
| 10 | Number of states in top ten | [ADD ACTUAL VALUE] | outputs/part_c_results.txt |

The placeholders must be replaced with actual values after running the Python scripts.

## 2. Decision Guidelines

1. Use the weighted launch score to compare districts, not a single indicator.
2. Treat districts stable under all four weighting methods as stronger candidates.
3. Treat districts that move in and out of the top ten as borderline candidates.
4. Avoid double-counting highly correlated indicators in the scoring model.
5. Correlation does not establish causation.
6. Consider operational feasibility before making a final launch decision.

## 3. Guardrails

1. Never invent or change project figures.
2. Use only the supplied project outputs.
3. Never claim that correlation proves causation.
4. Protect personally identifiable information. Never request or disclose PII in a cloud assistant.
5. Clearly communicate uncertainty and data limitations.
6. Human leadership retains final responsibility for launch decisions.
