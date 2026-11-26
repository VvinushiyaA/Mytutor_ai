# MyTutor AI

**From learning materials to real understanding. Explain → Think → Improve.**

Course project for *SAI2 Innovation through Generative AI* (BFH, HS 2026).
Team: Bavalan Baskar, Rabia Rajput Qamar, Vinushiya Sivaruban, Thanush Suresh.

MyTutor AI is a course-grounded generative AI tutor. Students explain a topic in their own words; the tutor
diagnoses the explanation against the course material, says what is correct and how many points are still open,
and guides with a question, then a hint, and only after the second failed attempt with the solution. When the
answer is correct, it says "Das ist richtig." and asks a control question on a new situation.

## Repository structure

```
mytutor-ai/
├── notebooks/05_mytutor_steps3-5.ipynb   prompts V0–V9, experiments E1–E9, judge, Step 5b, Part 12 (all results)
├── app/                                  prototype (Streamlit web app, German UI), see app/README_APP.md
│   ├── app.py                            pages: start, AI chat, course materials, progress, questionnaire
│   ├── mytutor_core.py                   prompts and pipeline (diagnosis → stage in code → reply), final version V9
│   ├── replay_usertests.py               Step 5b: re-grades the user-test answers with V8 and V9
│   └── start_windows.bat / start_mac.command
├── course_material/                     simulated course material (mytutor_material.json) and the BWL lecture slides (PDF)
├── mytutor_data/                         all saved data (see below)
├── docs/step1_interview_insights.md      interview findings → prompt rules
└── requirements.txt
```

| File in `mytutor_data/` | Content |
|---|---|
| `step3_student_texts.csv` | 12 real student explanations from the interviews (anonymised S1–S3) |
| `step3_prompts.md` | full text of all prompt versions V0–V9 |
| `step3_results.csv`, `step3_outputs.md`, `step3_prompt_log.csv` | Step 3: metrics, all generated replies, every model call (584 replies) |
| `step4_gold_standard.csv`, `step4_extra_cases.csv` | gold standard GS-01 to GS-10 (experts 1–3) |
| `step4_results.csv` | Steps 4–5: 300 tutor outputs with judge scores (E6–E9) |
| `step4_human_rating.csv`, `step4_human_rating_key.csv` | blind human rating of 19 responses and the matching judge scores |
| `app_sessions.csv`, `app_feedback.csv` | user tests of 22 November 2026 (P1–P6): every turn and the questionnaire |
| `replay_v8_v9_qwen.csv`, `_gemma.csv`, `_gptoss.csv` | Step 5b: V8 vs. V9 on the user-test answers, three cluster models |
| `app_prompt_log.csv` | every model call of the prototype during the user tests (prompt, output, tokens, latency) |
| `app_prompt_log_step5b.csv` | every model call of the V8 vs. V9 comparison (Step 5b) |
| `app_topic_cache.json` | questions and key points the app generated from the lecture slides (incl. the V9 key points) |
| `step3_summary.md`, `step4_summary.md` | result tables, written by Part 12 of the notebook |

## How to reproduce

**Results without any model call.** Open the notebook, run Parts 0–3 and then Part 12. Part 12 recomputes every
number reported in the paper from the saved data; no API key is needed.

**Re-running the experiments.**
1. Place `mytutor-ai/` in the course folder, so that the course client `llm.py` (and `course_config.py`) is in the
   same or a parent folder. On the course JupyterHub: `work/notebooks/`.
2. Steps 3–5 used `gemini-3.1-flash-lite` (tutor) and `gemini-3.1-pro-preview` (judge) through the course key,
   which was available until 20 November 2026. To re-run later, set `MODEL` and `JUDGE_MODEL` to a model of the BFH
   inference cluster and enter your own cluster key in the key cell (it is not stored). Outputs will differ in
   wording, because the course client exposes no temperature.
3. Step 5b: `python app/replay_usertests.py qwen3.8-flash-next` (likewise `gemma-4-26b`, `gpt-oss:120b`), with
   `BFH_LLM_API_KEY` in a `.env` file next to `llm.py`.

**Running the prototype.** See `app/README_APP.md`: install the requirements, put `llm.py`, `course_config.py` and a
`.env` with your cluster key next to the `app/` folder, start `start_windows.bat` or `start_mac.command`
(or `streamlit run app/app.py`). The app runs the final prompt V9 with `qwen3.8-flash-next` by default.

## Data protection and copyright

- No API keys are stored in this repository; `.env` files are ignored by git.
- All interview and test participants are anonymised (S1–S4, experts 1–3, P1–P6).
- The simulated course material was written by the team. The BWL lecture slides in `course_material/` are used
  with the permission of the lecturer; they remain the property of their author and may not be reused outside this course.
