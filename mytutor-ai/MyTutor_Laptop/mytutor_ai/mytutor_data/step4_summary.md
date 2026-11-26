### E6/E8: first response vs. expert (10 cases x 3 runs)

| version | n | judge_avg | same_gap | G1_gap | G3_question | G6_faithful | words | premature_check |
|---|---|---|---|---|---|---|---|---|
| V0 | 30 | 2.49 | 0.63 | 3.37 | 1.0 | 3.63 | 289.63 | 0 |
| V2 | 30 | 3.18 | 0.37 | 2.43 | 2.13 | 4.03 | 67.17 | 0 |
| V4 | 30 | 3.76 | 0.6 | 3.43 | 2.93 | 4.33 | 58.67 | 0 |
| V6 | 30 | 3.72 | 0.57 | 3.2 | 2.77 | 4.47 | 55.4 | 9 |
| V7 | 30 | 3.78 | 0.57 | 3.27 | 3.13 | 4.33 | 55.17 | 5 |
| V8 | 30 | 3.9 | 0.63 | 3.5 | 3.13 | 4.83 | 56.87 | 1 |

### E7/E9: hint (failed = 1) and solution (failed = 2)

| version | failed_attempts | n | judge_avg | G5_hint | G5_solution | G7_transfer |
|---|---|---|---|---|---|---|
| V4 | 1 | 20 | 3.5 | 3.0 |  |  |
| V4 | 2 | 20 | 3.64 |  | 3.7 | 1.95 |
| V6 | 1 | 20 | 3.31 | 2.2 |  |  |
| V6 | 2 | 20 | 4.1 |  | 3.65 | 3.2 |
| V7 | 1 | 10 | 3.5 | 2.9 |  |  |
| V7 | 2 | 10 | 4.0 |  | 3.7 | 3.0 |
| V8 | 1 | 10 | 3.7 | 3.4 |  |  |
| V8 | 2 | 10 | 4.2 |  | 4.5 | 2.8 |

### User ratings (n = 6, 1-5)

| index | mean |
|---|---|
| Q1_diagnosis | 2.67 |
| Q2_correct_first | 4.83 |
| Q3_think | 3.33 |
| Q4_short | 3.67 |
| Q5_no_spoiler | 4.67 |
| Q6_check | 3.5 |
| PU1_gaps | 3.17 |
| PU2_effective | 3.5 |
| PEOU1_easy | 5.0 |
| PEOU2_clear | 4.33 |
| BI_use | 3.5 |

### Step 5b: V8 vs. V9 (20 answers x 2 runs per model; accepted = 'Das ist richtig.')

| model /  | accepted / V8 | accepted / V9 | open_share / V8 | open_share / V9 |
|---|---|---|---|---|
| gemma-4-26b | 0.55 | 0.65 | 0.21 | 0.23 |
| gpt-oss:120b | 0.2 | 0.45 | 0.37 | 0.27 |
| qwen3.8-flash-next | 0.38 | 0.65 | 0.3 | 0.18 |
