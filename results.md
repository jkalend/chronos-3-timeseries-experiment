# Evaluation Results

## 20k rows (rolling stats, RandomForest)

| Threshold | Recall | Precision | F1 | TP | FN | FP |
|-----------|--------|------------|-----|-----|-----|-----|
| 0.5 (default) | 100.00% | 84.10% | 91.36% | — | — | — |
| 0.8469 (tuned for ≥80% recall) | 80.04% | 100.00% | 88.91% | 453 | 113 | 0 |

**Config:** `--max-rows 20000`, rolling stats (12/24/48h windows), per-datacenter 5xx rates, RandomForest classifier.

---

## 20k rows (Chronos-Bolt, RandomForest)

| Threshold | Recall | Precision | F1 | TP | FN | FP |
|-----------|--------|------------|-----|-----|-----|-----|
| 0.5 (default) | 99.29% | 31.07% | 47.33% | — | — | — |
| 0.6583 (tuned for ≥80% recall) | 80.04% | 62.23% | 70.02% | 453 | 113 | 275 |

**Config:** `--max-rows 20000`, `--chronos-bolt`, Chronos-Bolt forecast errors + rolling stats, RandomForest classifier.

---

## Full dataset (~39k rows, rolling stats, RandomForest)

| Threshold | Recall | Precision | F1 | TP | FN | FP |
|-----------|--------|------------|-----|-----|-----|-----|
| 0.5 (default) | 99.90% | 80.08% | 88.90% | — | — | — |
| 0.8318 (tuned for ≥80% recall) | 80.06% | 97.71% | 88.01% | 767 | 191 | 18 |

**Config:** `--max-rows 0` (all rows), rolling stats (12/24/48h windows), per-datacenter 5xx rates, RandomForest classifier.

---

## Full dataset (~39k rows, rolling stats, XGBoost)

| Threshold | Recall | Precision | F1 | TP | FN | FP |
|-----------|--------|------------|-----|-----|-----|-----|
| 0.5 (default) | 100.00% | 98.16% | 99.07% | — | — | — |
| 0.9900 (tuned for ≥80% recall) | 80.06% | 100.00% | 88.93% | 767 | 191 | 0 |

**Config:** `--max-rows 0` (all rows), rolling stats (12/24/48h windows), per-datacenter 5xx rates, XGBoost classifier.

---

## Full dataset (~39k rows, Chronos-Bolt, RandomForest)

| Threshold | Recall | Precision | F1 | TP | FN | FP |
|-----------|--------|------------|-----|-----|-----|-----|
| 0.5 (default) | 98.75% | 30.24% | 46.30% | — | — | — |
| 0.6519 (tuned for ≥80% recall) | 80.06% | 52.43% | 63.36% | 767 | 191 | 696 |

**Config:** `--max-rows 0` (all rows), `--chronos-bolt`, Chronos-Bolt forecast errors + rolling stats, RandomForest classifier.

---

## Full dataset (~39k rows, Chronos-Bolt, XGBoost)

| Threshold | Recall | Precision | F1 | TP | FN | FP |
|-----------|--------|------------|-----|-----|-----|-----|
| 0.5 (default) | 100.00% | 39.15% | 56.27% | — | — | — |
| 0.8929 (tuned for ≥80% recall) | 80.06% | 90.45% | 84.94% | 767 | 191 | 81 |

**Config:** `--max-rows 0` (all rows), `--chronos-bolt`, Chronos-Bolt forecast errors + rolling stats, XGBoost classifier.

---

## Full dataset (~39k rows, Chronos-2, RandomForest)

| Threshold | Recall | Precision | F1 | TP | FN | FP |
|-----------|--------|------------|-----|-----|-----|-----|
| 0.5 (default) | 98.96% | 30.14% | 46.21% | — | — | — |
| 0.6455 (tuned for ≥80% recall) | 80.06% | 50.69% | 62.08% | 767 | 191 | 746 |

**Config:** `--max-rows 0` (all rows), `--chronos-v2`, Chronos-2 forecast errors + rolling stats, RandomForest classifier.

---

## Full dataset (~39k rows, Chronos-2, XGBoost)

| Threshold | Recall | Precision | F1 | TP | FN | FP |
|-----------|--------|------------|-----|-----|-----|-----|
| 0.5 (default) | 100.00% | 35.96% | 52.90% | — | — | — |
| 0.8859 (tuned for ≥80% recall) | 80.06% | 85.13% | 82.52% | 767 | 191 | 134 |

**Config:** `--max-rows 0` (all rows), `--chronos-v2`, Chronos-2 forecast errors + rolling stats, XGBoost classifier.

---

## Full dataset (~39k rows, Chronos-2 multivariate, RandomForest)

| Threshold | Recall | Precision | F1 | TP | FN | FP |
|-----------|--------|------------|-----|-----|-----|-----|
| 0.5 (default) | 98.96% | 31.87% | 48.21% | — | — | — |
| 0.6463 (tuned for ≥80% recall) | 80.06% | 52.82% | 63.65% | 767 | 191 | 685 |

**Config:** `--max-rows 0` (all rows), `--chronos-v2 --chronos-multivariate`, Chronos-2 multivariate forecast errors + rolling stats, RandomForest classifier.

---

## Full dataset (~39k rows, Chronos-2 multivariate, XGBoost)

| Threshold | Recall | Precision | F1 | TP | FN | FP |
|-----------|--------|------------|-----|-----|-----|-----|
| 0.5 (default) | 100.00% | 40.20% | 57.35% | — | — | — |
| 0.8959 (tuned for ≥80% recall) | 80.06% | 87.86% | 83.78% | 767 | 191 | 106 |

**Config:** `--max-rows 0` (all rows), `--chronos-v2 --chronos-multivariate`, Chronos-2 multivariate forecast errors + rolling stats, XGBoost classifier.

---

## 5k rows (rolling stats, RandomForest)

| Threshold | Recall | Precision | F1 | TP | FN | FP |
|-----------|--------|------------|-----|-----|-----|-----|
| 0.5 (default) | 100.00% | 100.00% | 100.00% | — | — | — |
| 0.8865 (tuned for ≥80% recall) | 80.39% | 100.00% | 89.13% | 41 | 10 | 0 |

**Config:** `--max-rows 5000`, rolling stats (12/24/48h windows), per-datacenter 5xx rates, RandomForest classifier.

---

## 5k rows (rolling stats, XGBoost)

| Threshold | Recall | Precision | F1 | TP | FN | FP |
|-----------|--------|------------|-----|-----|-----|-----|
| 0.5 (default) | 100.00% | 100.00% | 100.00% | — | — | — |
| 0.9993 (tuned for ≥80% recall) | 82.35% | 100.00% | 90.32% | 42 | 9 | 0 |

**Config:** `--max-rows 5000`, rolling stats (12/24/48h windows), per-datacenter 5xx rates, XGBoost classifier.

---

## 5k rows (Chronos-Bolt, RandomForest)

| Threshold | Recall | Precision | F1 | TP | FN | FP |
|-----------|--------|------------|-----|-----|-----|-----|
| 0.5 (default) | 100.00% | 75.00% | 85.71% | — | — | — |
| 0.7434 (tuned for ≥80% recall) | 80.39% | 77.36% | 78.85% | 41 | 10 | 12 |

**Config:** `--max-rows 5000`, `--chronos-bolt`, Chronos-Bolt forecast errors + rolling stats, RandomForest classifier.

---

## 5k rows (Chronos-Bolt, XGBoost)

| Threshold | Recall | Precision | F1 | TP | FN | FP |
|-----------|--------|------------|-----|-----|-----|-----|
| 0.5 (default) | 100.00% | 96.23% | 98.08% | — | — | — |
| 0.9979 (tuned for ≥80% recall) | 80.39% | 100.00% | 89.13% | 41 | 10 | 0 |

**Config:** `--max-rows 5000`, `--chronos-bolt`, Chronos-Bolt forecast errors + rolling stats, XGBoost classifier.

---

## 5k rows (Chronos-2, RandomForest)

| Threshold | Recall | Precision | F1 | TP | FN | FP |
|-----------|--------|------------|-----|-----|-----|-----|
| 0.5 (default) | 100.00% | 73.91% | 85.00% | — | — | — |
| 0.7346 (tuned for ≥80% recall) | 80.39% | 85.42% | 82.83% | 41 | 10 | 7 |

**Config:** `--max-rows 5000`, `--chronos-v2`, Chronos-2 forecast errors + rolling stats, RandomForest classifier.

---

## 5k rows (Chronos-2 multivariate, RandomForest)

| Threshold | Recall | Precision | F1 | TP | FN | FP |
|-----------|--------|------------|-----|-----|-----|-----|
| 0.5 (default) | 100.00% | 73.91% | 85.00% | — | — | — |
| 0.7349 (tuned for ≥80% recall) | 80.39% | 85.42% | 82.83% | 41 | 10 | 7 |

**Config:** `--max-rows 5000`, `--chronos-v2 --chronos-multivariate`, Chronos-2 multivariate forecast errors + rolling stats, RandomForest classifier.

---

## 5k rows (Chronos-2 multivariate, XGBoost)

| Threshold | Recall | Precision | F1 | TP | FN | FP |
|-----------|--------|------------|-----|-----|-----|-----|
| 0.5 (default) | 100.00% | 98.08% | 99.03% | — | — | — |
| 0.9977 (tuned for ≥80% recall) | 80.39% | 100.00% | 89.13% | 41 | 10 | 0 |

**Config:** `--max-rows 5000`, `--chronos-v2 --chronos-multivariate`, Chronos-2 multivariate forecast errors + rolling stats, XGBoost classifier.

---

## Planned Variations

- **Chronos-Bolt** (`--chronos-bolt`), **Chronos-2** (`--chronos-v2`)
