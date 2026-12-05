# Results

Dataset `eval-v1`, 5 finished runs, 8 deal runs. Deal score = mean stage score (killed stages = 0). DealWin% = deals never killed and graded without errors. Regenerate with `tools/aggregate_results.py`.

## By model and context mode

| Model | Context | Deal runs | Deal score | DealWin% | Grader errors |
|---|---|---|---|---|---|
| openai/gpt-6.2-astra | fresh | 2 | 97.6 | 100.0 | 0 |
| openai/gpt-6.2-astra | resume | 2 | 98.4 | 100.0 | 0 |
| openai/gpt-6.2-sol | resume | 2 | 96.1 | 100.0 | 0 |
| openai/gpt-6.2-sol | specialized | 2 | 70.9 | 50.0 | 0 |

## Funnel survival (% of deals still alive after each stage)

| Model | Context | S1 | S2 | S3 | S4 | S5 |
|---|---|---|---|---|---|---|
| openai/gpt-6.2-astra | fresh | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 |
| openai/gpt-6.2-astra | resume | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 |
| openai/gpt-6.2-sol | resume | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 |
| openai/gpt-6.2-sol | specialized | 100.0 | 100.0 | 100.0 | 50.0 | 50.0 |

## Per deal

| Model | Context | Deal | Stage scores | Killed at | Deal score |
|---|---|---|---|---|---|
| openai/gpt-6.2-astra | fresh | deal-1-vantor | 1.000 1.000 1.000 1.000 1.000 | – | 100.0 |
| openai/gpt-6.2-astra | resume | deal-1-vantor | 1.000 1.000 1.000 1.000 1.000 | – | 100.0 |
| openai/gpt-6.2-sol | resume | deal-1-vantor | 1.000 1.000 1.000 1.000 1.000 | – | 100.0 |
| openai/gpt-6.2-sol | specialized | deal-1-vantor | 0.864 1.000 1.000 0.950 1.000 | – | 96.3 |
| openai/gpt-6.2-astra | fresh | deal-2-harlow | 1.000 1.000 0.760 1.000 1.000 | – | 95.2 |
| openai/gpt-6.2-astra | resume | deal-2-harlow | 1.000 1.000 0.880 1.000 0.962 | – | 96.8 |
| openai/gpt-6.2-sol | resume | deal-2-harlow | 0.885 1.000 0.840 1.000 0.885 | – | 92.2 |
| openai/gpt-6.2-sol | specialized | deal-2-harlow | 0.885 0.870 0.520 0.000 0.000 | 4 | 45.5 |
