# MyTutor AI – Prototyp (Streamlit)

The app uses the same pipeline as notebook 05 (`mytutor_core.py`): diagnosis → stage in code
(failed 0 → ASK, 1 → HINT, ≥ 2 → SOLUTION, all key points correct → CHECK) → tutor reply.
LLM calls go through the course client `llm.py`.

## Folder layout

```
<course folder>/            ← where llm.py lives
├── llm.py
└── mytutor-ai/
    ├── course_material/    ← mytutor_material.json + BWL_KWnn_*.pdf
    ├── mytutor_data/       ← logs are written here
    └── app/
        ├── app.py
        ├── mytutor_core.py
        ├── requirements.txt
        └── .streamlit/config.toml
```

## Start on JupyterHub (only if the hub offers a `/proxy/` address; the course hub in HS 2026 did not)

1. Upload the `app` folder into `mytutor-ai/` (the folder `.streamlit` must be included).
2. Open a terminal (File → New → Terminal):
   ```bash
   cd ~/<course folder>/mytutor-ai
   pip install -r app/requirements.txt
   streamlit run app/app.py --server.port 8501 --server.enableCORS false --server.enableXsrfProtection false
   ```
3. In the browser, replace the end of the JupyterHub address (`/lab/...`) with `/proxy/8501/`,
   e.g. `https://<hub>/user/<name>/proxy/8501/`.
4. Stop with `Ctrl + C` in the terminal.

## Start on your own laptop (BFH cluster key)

1. Create your own key at https://access.mlmp.ti.bfh.ch (BFH login → Virtual keys, starts with `sk-`).
2. Copy the course files `llm.py` and `course_config.py` (from `/home/jovyan/work/` on JupyterHub)
   into the folder `mytutor_ai`.
3. In `mytutor_ai` create a text file `.env` with one line: `BFH_LLM_API_KEY=sk-...`
   (never in code or a notebook; delete `.env` before handing in).
4. Double-click `app/start_windows.bat` (Windows) or `app/start_mac.command` (Mac).
   The app opens at http://localhost:8501. If the cluster does not answer, connect to the BFH VPN.

The app uses the same course client as the experiments. Without the course Gemini key it offers the
open-weight cluster models (default `gemma-4-26b`, others in Settings). The cluster is self-hosted:
no cost, `cost_usd` stays empty. For the paper: report which model the prototype and the user tests used.

## Questions

Settings → Questions:
- **Always new questions** (default): the app goes through the material of a topic in steps of 3 slides/sections
  and asks a new question each time (history in `mytutor_data/app_question_history.json`). After a correct answer:
  "Das ist richtig." and the button "Nächste Frage".
- **Fixed question per topic**: same task for every participant (use this for the user tests, so results are comparable).

## Grading

Settings → Grading: **Like a teacher** (default) replaces the strict diagnosis rule of V7/V8 with a fair-teacher rule (the idea counts, also in own words); **Strict** uses the Step 5 diagnosis. Reason: with the cluster model, the strict rule judged more harshly than a teacher in trial sessions. The choice is logged in `app_sessions.csv` (column `grading`). In the app, the "getting started" stage (START) is only possible at the first attempt, so the solution comes after at most three attempts.

## Settings (sidebar → "Einstellungen")

| Setting | Default | Note |
|---|---|---|
| Name | Gast | greeting and avatar |
| Participant code | empty | P1–P6 in the user tests (no real names) |
| Prompt version | V9 | V6 = chosen in steps 3/4, V7/V8 = step 5, V9 = step 5b (less strict, after the user tests) |
| Model | gemini-3.1-flash-lite / gemma-4-26b | list depends on the keys found |

Defaults can also be set via environment variables `MYTUTOR_MODEL` and `MYTUTOR_VERSION`.

## Data written by the app (for the paper)

- `mytutor_data/app_sessions.csv` – one row per chat turn (stage, open points, words, cost, time)
- `mytutor_data/app_feedback.csv` – questionnaire (Q1–Q6, TAM: PU1, PU2, PEOU1, PEOU2, BI, open questions)
- `mytutor_data/app_prompt_log.csv` – every LLM call (prompt, answer, tokens)
- `mytutor_data/app_topic_cache.json` – task and key points for slide topics (generated once, then fixed,
  so all participants get the same task)

Do not hand in student texts with real names. The slide PDFs stay private (copyright).
