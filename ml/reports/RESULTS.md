# Results on the frozen test set

Made by `ml/src/evaluate.py`. Do not edit by hand. *Flagged* means the level was Suspicious or High risk.

1388 scam reports and 965 genuine messages. No synthetic messages.

| Approach | Precision | Recall | F1 (95% range) | PR-AUC | False alarms |
|---|---|---|---|---|---|
| Flag everything (baseline) | 59.0% | 100.0% | 0.742 (0.719 to 0.765) | 0.590 | 100.0% |
| Rules only | 98.8% | 12.0% | 0.213 (0.177 to 0.256) | 0.667 | 0.2% |
| Model only | 98.8% | 81.6% | 0.893 (0.875 to 0.910) | 0.987 | 1.5% |
| Rules + model | 97.8% | 73.3% | 0.838 (0.816 to 0.856) | 0.985 | 2.4% |

## Confusion matrix: rules + model

| | Flagged | Not flagged |
|---|---|---|
| Scam | 1017 | 371 |
| Genuine | 23 | 942 |

## By language

| Group | Scams | Caught | Genuine | False alarms | Called High risk |
|---|---|---|---|---|---|
| english | 1355 | 73.6% | 932 | 1.7% | 1 |
| hindi | 23 | 52.2% | 28 | 21.4% | 0 |
| hinglish | 10 | 80.0% | 5 | 20.0% | 0 |

## Genuine messages by source

| Group | Scams | Caught | Genuine | False alarms | Called High risk |
|---|---|---|---|---|---|
| bank_format_akhilnarang | 0 | n/a | 32 | 0.0% | 0 |
| bank_format_omoi | 0 | n/a | 41 | 2.4% | 0 |
| bank_format_saurabhgupta | 0 | n/a | 11 | 0.0% | 0 |
| bank_format_swaraj | 0 | n/a | 11 | 0.0% | 0 |
| bank_format_tinward | 0 | n/a | 10 | 0.0% | 0 |
| bank_format_tvr | 0 | n/a | 34 | 0.0% | 0 |
| bank_format_xpenc | 0 | n/a | 28 | 0.0% | 0 |
| imc2025 | 0 | n/a | 42 | 33.3% | 0 |
| imc2025_hindi | 0 | n/a | 37 | 18.9% | 0 |
| mishra_soni | 0 | n/a | 719 | 0.1% | 1 |

## Scams caught, by type

| Type (label from the dataset) | Messages | Rules | Rules + model |
|---|---|---|---|
| authority_threat | 1 | 0.0% | 100.0% |
| bank_kyc | 569 | 10.5% | 74.3% |
| courier | 204 | 10.3% | 77.5% |
| family_emergency | 5 | 40.0% | 60.0% |
| investment | 21 | 14.3% | 71.4% |
| job_internship | 42 | 11.9% | 83.3% |
| loan_app | 5 | 0.0% | 60.0% |
| lottery_prize | 96 | 35.4% | 78.1% |
| other | 88 | 3.4% | 60.2% |
| phishing_link | 171 | 9.4% | 74.9% |
| refund_support | 19 | 0.0% | 73.7% |
| utility_bill | 124 | 4.8% | 66.9% |

Advertising (neither scam nor genuine): 37.2% of 172 flagged.
