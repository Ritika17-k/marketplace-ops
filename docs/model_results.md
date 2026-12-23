# Delivery delay model

Predicts at order approval whether an order will arrive late.
Data is split by purchase date: 70% train, 15% validation, 15% test.

| Experiment | Validation PR-AUC |
|---|---|
| Logistic regression | 0.126 |
| XGBoost (chosen) | 0.135 |
| XGBoost with seller history | 0.133 |

## Test result, chosen model
PR-AUC 0.065 against a 0.043 late rate, ROC-AUC 0.602,
precision 0.068, recall 0.21.

## Conclusion
The model is only slightly better than no skill and is not ready for
operational use. Seller history did not improve validation results.

## Limitations
- No carrier capacity, distance or weather information.
- Only delivered orders are included.