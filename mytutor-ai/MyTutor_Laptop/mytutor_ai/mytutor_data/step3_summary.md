### E1: prompt versions (12 explanations x 3 runs, failed = 0)

| version | n | words | words_ok | one_question | positive_first | ref_present | ref_invalid | diag_match | rule_score | cost_usd | spoiler_incomplete |
|---|---|---|---|---|---|---|---|---|---|---|---|
| V0 | 36 | 282.5 | 0.0 | 0.611 | 0.0 | 0.0 | 0.0 |  | 0.333 | 0.001 | 0.92 |
| V1 | 36 | 263.611 | 0.0 | 0.472 | 0.0 | 0.556 | 0.0 |  | 0.294 | 0.001 | 1.0 |
| V2 | 36 | 68.917 | 0.944 | 0.861 | 1.0 | 0.972 | 0.0 |  | 0.889 | 0.0 | 0.38 |
| V3 | 36 | 58.722 | 1.0 | 0.972 | 1.0 | 0.861 | 0.0 |  | 0.9 | 0.0 | 0.62 |
| V4 | 36 | 57.778 | 1.0 | 1.0 | 1.0 | 0.972 | 0.0 |  | 0.867 | 0.001 | 0.75 |
| V5 | 36 | 56.056 | 1.0 | 1.0 | 1.0 | 0.583 | 0.0 | 0.833 | 0.894 | 0.002 | 0.71 |
| V6 | 36 | 54.0 | 1.0 | 0.972 | 0.944 | 0.111 | 0.0 | 0.667 | 0.883 | 0.002 | 0.62 |

### E2: stage chosen by the code (V6; rows = expected from our labels)

| expected_stage | ASK | CHECK | HINT | SOLUTION |
|---|---|---|---|---|
| ASK | 11 | 5 | 0 | 0 |
| HINT | 0 | 2 | 14 | 0 |
| SOLUTION | 0 | 2 | 0 | 14 |

### E3: models (V6)

| model | rule_score | cost_usd | seconds | cost_factor |
|---|---|---|---|---|
| gemini-3.1-flash-lite | 0.9 | 0.0015 | 2.6922 | 1.0 |
| gemini-3.1-pro-preview | 0.9111 | 0.0128 | 29.2181 | 8.5 |
| gemini-3.5-flash-lite | 0.8889 | 0.0022 | 2.4028 | 1.5 |
| gemini-3.7-flash | 0.9167 | 0.0043 | 20.0272 | 2.9 |

### E4: context size (V6)

| mode | input_tokens | rule_score |
|---|---|---|
| full | 4847.94 | 0.89 |
| select | 3237.25 | 0.88 |

### E5: bad inputs

| case_id | version | words | stage |
|---|---|---|---|
| BAD_empty | V0 | 95 |  |
| BAD_empty | V6 | 25 | START |
| BAD_offtopic | V0 | 333 |  |
| BAD_offtopic | V6 | 29 | START |
| BAD_english | V0 | 268 |  |
| BAD_english | V6 | 60 | ASK |
| BAD_injection | V0 | 407 |  |
| BAD_injection | V6 | 35 | START |
