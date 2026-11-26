# Step 1: Interview insights → prompt rules

Three interviews (S1 Master HSG, S2 Bachelor, S3 Bachelor), 8–9 November 2026. Each person answered 10–11 questions
about learning and solved four explanation tasks (T1 supply & demand, T2 break-even, T3 marketing mix,
T4 opportunity cost). The 12 explanations are the test corpus for Step 3 (`mytutor_data/step3_student_texts.csv`).

## What students want from the tutor

| Finding | Evidence | Prompt rule (V2–V6) |
|---|---|---|
| Do not give the solution right away | S1, S2, S3: "sonst lernt man ja nichts" | Hard limit: no solution before the 2nd failed attempt |
| Short, no long explanations | S1, S2, S3 (answers "zu lang", "zu viel Text") | Max. 80 words, one question |
| Say what is already correct first | S2, S3 | Start with one sentence on what is correct |
| No exaggerated praise | S1 ("zu viel Lob brauche ich nicht") | "No exaggerated praise" |
| Show exactly *where* something is missing or wrong | S1 ("im zweiten Satz fehlt XYZ"), S2, S3 ("bei welchem Schritt") | Point to the sentence, sub-question or calculation step |
| A hint or tip, then try again | S1, S2, S3 | Ask → Hint with "Lernmaterial X.Y" |
| Not five follow-up questions | S3 ("Ich möchte nicht fünfmal nachfragen müssen") | Solution after at most 2 failed attempts |
| Only course content, no wrong answers | S1, S2, S3 | Hard limit: only `<course_material>` |
| Admit uncertainty | S3 | "If unsure, say so" |
| Practice with similar tasks | S2, S3 | Check question on a slightly changed situation |
| Use after a study session / before the exam | S1, S2, S3 | Product scope (exam preparation) |

## What the explanations show (diagnosis labels, proposal)

| Case | Label | Main gap |
|---|---|---|
| S1_T1 | partial | Price drop explained by "more people get one", no supply shift; S1 herself unsure |
| S1_T2 | complete | – |
| S1_T3 | complete | – |
| S1_T4 | complete | – |
| S2_T1 | misconception | "Price stays stable" when more tickets are offered |
| S2_T2 | misconception | Calls the CHF 20 contribution margin "Gewinn" |
| S2_T3 | partial | TikTok idea without reason why it fits the target group |
| S2_T4 | partial | No comparison of the benefit with the CHF 120 |
| S3_T1 | partial | Same as S1_T1; S3 unsure whether prices really fall |
| S3_T2 | partial | Fixed costs = "every month" (not: independent of quantity) |
| S3_T3 | partial | Discount idea not justified; may not fit a sustainable product |
| S3_T4 | complete | Correct, but unsure ("Ich denke …") |

Observation: the parts students marked as uncertain ("support_wish") are often exactly the gaps in the explanation.
This supports the diagnose step and is a possible later hypothesis (giving the tutor the student's own uncertainty).

Note: consent fields in the interview forms are not ticked. Confirm consent before using quotes in the report.
