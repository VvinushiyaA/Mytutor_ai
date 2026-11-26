"""MyTutor AI – Prototyp (Streamlit).

Start:  streamlit run app.py
Die Tutor-Logik kommt unverändert aus mytutor_core.py (= Notebook 05, Prompts V6/V7/V8).
"""
import html
import re
import uuid

import streamlit as st

st.set_page_config(page_title="MyTutor AI", page_icon=":material/menu_book:", layout="wide", initial_sidebar_state="expanded")

# ---------------------------------------------------------------- Farben und Stil
NAVY, NAVY_2, GREEN, GREEN_DARK, GREEN_SOFT, BG = "#0F2A3A", "#163747", "#4CAF50", "#2E7D32", "#EAF5E4", "#F5F7F4"

st.markdown(f"""
<style>
  .stApp {{ background: {BG}; }}
  .block-container {{ padding-top: 3.2rem; max-width: 1150px; }}
  header[data-testid="stHeader"] {{ background: transparent; }}
  .stAppDeployButton {{ display: none; }}
  section[data-testid="stSidebar"] .stButton, section[data-testid="stSidebar"] .stButton > div {{ width: 100%; }}
  section[data-testid="stSidebar"] {{ background: linear-gradient(180deg, {NAVY} 0%, {NAVY} 72%, #1f4a2e 100%); }}
  section[data-testid="stSidebar"] * {{ color: #E8EEF2; }}
  section[data-testid="stSidebar"] .stButton button {{
      width: 100%; justify-content: flex-start; background: transparent; border: none; color: #E8EEF2;
      padding: 0.55rem 0.9rem; border-radius: 10px; font-size: 0.98rem; }}
  section[data-testid="stSidebar"] .stButton button:hover {{ background: {NAVY_2}; color: #fff; }}
  section[data-testid="stSidebar"] .nav-active button {{ background: {GREEN} !important; color: #fff !important; font-weight: 600; }}
  section[data-testid="stSidebar"] input, section[data-testid="stSidebar"] [data-baseweb="select"] * {{ color: #0F2A3A !important; }}
  section[data-testid="stSidebar"] [data-testid="stButtonGroup"] button {{ background: transparent; border-color: #4C6A7A; }}
  section[data-testid="stSidebar"] [data-testid="stButtonGroup"] button * {{ color: #E8EEF2 !important; }}
  section[data-testid="stSidebar"] [data-testid="stButtonGroup"] button[kind="segmented_controlActive"] {{ background: {GREEN}; border-color: {GREEN}; }}
  @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
  html, body, .stApp, .stApp p, .stApp div, .stApp label, .stApp input, .stApp textarea, .stApp button {{
      font-family: 'Inter', 'Source Sans Pro', 'Segoe UI', sans-serif; }}
  .stApp [data-testid="stIconMaterial"], .stApp .material-symbols-rounded {{ font-family: 'Material Symbols Rounded' !important; }}
  .mt-user {{ margin-bottom: .9rem; }}
  .mt-hero {{ background: linear-gradient(120deg, {NAVY} 0%, #17405A 60%, #1F5A3A 100%); border-radius: 22px;
             padding: 2rem 2.2rem; color: #fff; display: flex; justify-content: space-between; align-items: flex-end;
             gap: 2rem; flex-wrap: wrap; margin-bottom: 1.4rem; box-shadow: 0 8px 24px rgba(15,42,58,.18); }}
  .mt-hero .kicker {{ font-size: .78rem; letter-spacing: .08em; text-transform: uppercase; color: #A9D8A0; font-weight: 600; }}
  .mt-hero h1 {{ color: #fff; font-size: 2.1rem; font-weight: 800; margin: .3rem 0 .4rem 0; padding: 0; }}
  .mt-hero .slogan {{ color: #D6E4EA; font-size: 1.02rem; }}
  .mt-hero .slogan b {{ color: #fff; font-weight: 600; }}
  .mt-stats {{ display: flex; gap: .8rem; }}
  .mt-stat {{ background: rgba(255,255,255,.09); border: 1px solid rgba(255,255,255,.16); border-radius: 14px;
             padding: .7rem 1rem; min-width: 112px; }}
  .mt-stat .v {{ font-size: 1.5rem; font-weight: 800; color: #fff; line-height: 1.1; }}
  .mt-stat .l {{ font-size: .78rem; color: #C9D9E0; }}
  .mt-section {{ font-size: .8rem; letter-spacing: .07em; text-transform: uppercase; color: #6B7C86; font-weight: 700;
                margin: 1.6rem 0 .6rem 0; }}
  div[data-testid="stHorizontalBlock"]:has(.st-key-card_ai) {{ align-items: stretch; }}
  div[data-testid="stHorizontalBlock"]:has(.st-key-card_ai) > div[data-testid="stColumn"] > div {{ height: 100%; }}
  div[data-testid="stHorizontalBlock"]:has(.st-key-card_ai) [data-testid="stLayoutWrapper"] {{ height: 100%; flex: 1 1 auto; }}
  .st-key-card_ai, .st-key-card_mat {{ height: 100%; background: #fff; border: 1px solid #E6ECE4; border-radius: 18px;
      padding: 1.5rem 1.6rem 1.3rem 1.6rem; box-shadow: 0 2px 10px rgba(15,42,58,.06); justify-content: space-between;
      transition: box-shadow .15s ease, transform .15s ease; }}
  .st-key-card_ai:hover, .st-key-card_mat:hover {{ box-shadow: 0 8px 22px rgba(15,42,58,.10); transform: translateY(-1px); }}
  .st-key-card_ai {{ background: linear-gradient(180deg, {GREEN_SOFT} 0%, #F3FAF0 100%); border-color: #D5EBCB; }}
  .mt-step {{ display:block; }}
  .st-key-card_ai .stButton, .st-key-card_mat .stButton {{ margin-top: .6rem; }}
  .mt-step .n {{ margin-bottom:.7rem; width:34px; height:34px; border-radius:10px; background:{NAVY}; color:#fff; font-weight:700;
                display:flex; align-items:center; justify-content:center; }}
  .mt-step .t {{ font-weight: 700; color: {NAVY}; margin-bottom: .15rem; }}
  div[data-testid="stHorizontalBlock"]:has([class*="st-key-tc_"]) {{ align-items: stretch; }}
  div[data-testid="stHorizontalBlock"]:has([class*="st-key-tc_"]) > div[data-testid="stColumn"] > div {{ height: 100%; }}
  div[data-testid="stHorizontalBlock"]:has([class*="st-key-tc_"]) [data-testid="stLayoutWrapper"] {{ height: 100%; }}
  [class*="st-key-tc_"] {{ height: 100%; background: #fff; border: 1px solid #E6ECE4; border-radius: 16px; padding: 1.1rem 1.2rem;
      box-shadow: 0 2px 10px rgba(15,42,58,.05); justify-content: space-between; gap: .55rem; transition: box-shadow .15s ease; }}
  [class*="st-key-tc_"]:hover {{ box-shadow: 0 8px 22px rgba(15,42,58,.10); }}
  .mt-grid {{ display: grid; gap: 4rem; align-items: stretch; margin-bottom: .8rem; }}
  .mt-grid.two {{ grid-template-columns: 1fr 1fr; }}
  .mt-grid.three {{ grid-template-columns: 1fr 1fr 1fr; gap: 1rem; margin-top: .5rem; }}
  @media (max-width: 640px) {{ .mt-grid.two, .mt-grid.three {{ grid-template-columns: 1fr; }} }}
  .mt-card {{ background: #fff; border-radius: 18px; padding: 1.4rem 1.5rem; box-shadow: 0 2px 10px rgba(15,42,58,.06);
             border: 1px solid #E6ECE4; height: 100%; }}
  .mt-card.green {{ background: {GREEN_SOFT}; border-color: #D5EBCB; }}
  .mt-icon {{ width: 52px; height: 52px; border-radius: 14px; background: #D9EFCF; display: flex; align-items: center;
             justify-content: center; font-size: 26px; margin-bottom: .6rem; }}
  .mt-num {{ width:34px; height:34px; border-radius:50%; background:{GREEN_SOFT}; color:{GREEN_DARK}; font-weight:800;
             display:flex; align-items:center; justify-content:center; margin-bottom:.4rem; }}
  .verdict {{ border-radius: 10px; padding: .6rem .85rem; margin: .1rem 0 .65rem 0; border-left: 5px solid; }}
  .verdict .vh {{ font-weight: 800; font-size: 1.02rem; }}
  .verdict .vd {{ font-size: .9rem; margin-top: .2rem; color: #33434C; }}
  .v-ok {{ background: #E8F5E9; border-color: {GREEN_DARK}; }} .v-ok .vh {{ color: {GREEN_DARK}; }}
  .v-part {{ background: #FFF6E0; border-color: #D99A00; }} .v-part .vh {{ color: #8A5A00; }}
  .v-no {{ background: #FDECEA; border-color: #C0392B; }} .v-no .vh {{ color: #A23A22; }}
  .v-none {{ background: #EEF2F4; border-color: #78909C; }} .v-none .vh {{ color: #455A64; }}
  .diag.ok {{ background:#E8F5E9; border-left-color:{GREEN_DARK}; color:{GREEN_DARK}; font-size:.98rem; }}
  .diag .good {{ color:{GREEN_DARK}; }}
  .mt-title {{ font-size: 1.25rem; font-weight: 700; color: {NAVY}; margin: 0 0 .2rem 0; }}
  .mt-sub {{ color: #5B6B75; font-size: .95rem; }}
  .mt-h1 {{ font-size: 2.1rem; font-weight: 800; color: {NAVY}; margin-bottom: .1rem; }}
  .mt-lead {{ color: #5B6B75; font-size: 1.05rem; margin-bottom: 1.4rem; }}
  .mt-user {{ display:flex; justify-content:flex-end; align-items:center; gap:.6rem; color:{NAVY}; }}
  .mt-avatar {{ width: 38px; height: 38px; border-radius: 50%; background: #D9EFCF; color: {GREEN_DARK}; font-weight: 700;
               display:flex; align-items:center; justify-content:center; }}
  .bubble-user {{ background: {GREEN_SOFT}; border: 1px solid #D5EBCB; border-radius: 16px 16px 4px 16px; padding: .8rem 1rem;
                 margin: .4rem 0 .4rem 18%; color: #1d2b33; }}
  .bubble-tutor {{ background: #fff; border: 1px solid #E3E9E1; border-radius: 16px 16px 16px 4px; padding: .9rem 1.1rem;
                  margin: .4rem 18% .4rem 0; color: #1d2b33; box-shadow: 0 1px 6px rgba(15,42,58,.05); }}
  .who {{ font-size: .78rem; color: #7A8A93; margin-bottom: .25rem; font-weight: 600; letter-spacing: .02em; }}
  .diag {{ background: #F6FAF4; border-left: 4px solid {GREEN}; border-radius: 8px; padding: .55rem .8rem; margin-bottom: .6rem;
          font-size: .92rem; }}
  .diag .open {{ color: #9A6B00; }}
  .badge {{ display:table; padding: .12rem .6rem; border-radius: 999px; font-size: .75rem; font-weight: 700; margin-bottom:.45rem; }}
  .b-ASK {{ background:#E3F0FB; color:#1F5F95; }} .b-HINT {{ background:#FFF3D6; color:#8A5A00; }}
  .b-SOLUTION {{ background:#FDE7E3; color:#A23A22; }} .b-CHECK {{ background:#E3F4E1; color:{GREEN_DARK}; }}
  .b-START {{ background:#ECEFF1; color:#455A64; }} .b-TASK {{ background:#ECEFF1; color:#455A64; }}
  .chip {{ display:inline-block; background:{GREEN_SOFT}; border:1px solid #D5EBCB; color:{GREEN_DARK}; border-radius: 8px;
          padding: .15rem .55rem; font-size: .8rem; margin: .45rem .35rem 0 0; }}
  .steps {{ display:flex; gap:.4rem; flex-wrap:wrap; margin: .2rem 0 1rem 0; }}
  .step {{ padding:.3rem .75rem; border-radius:999px; background:#E9EEE8; color:#5B6B75; font-size:.82rem; }}
  .step.on {{ background:{NAVY}; color:#fff; font-weight:600; }}
  div.stButton > button[kind="primary"] {{ background: {NAVY}; border-color: {NAVY}; border-radius: 10px; }}
  div.stButton > button[kind="primary"]:hover {{ background: {NAVY_2}; border-color: {NAVY_2}; }}
  div.stButton > button[kind="secondary"] {{ border-radius: 10px; }}
  .stProgress > div > div > div > div {{ background-color: {GREEN}; }}
</style>
""", unsafe_allow_html=True)

LOGO = f"""
<div style="display:flex;align-items:center;gap:.6rem;margin:.2rem 0 1.4rem .2rem;">
  <svg width="40" height="34" viewBox="0 0 40 34" xmlns="http://www.w3.org/2000/svg" aria-label="MyTutor AI Logo">
    <path d="M3 9 C9 6 15 7 20 11 L20 31 C15 27 9 26 3 29 Z" fill="none" stroke="#FFFFFF" stroke-width="2.2" stroke-linejoin="round"/>
    <path d="M37 9 C31 6 25 7 20 11 L20 31 C25 27 31 26 37 29 Z" fill="none" stroke="{GREEN}" stroke-width="2.2" stroke-linejoin="round"/>
    <path d="M31 1 L32.4 4.6 L36 6 L32.4 7.4 L31 11 L29.6 7.4 L26 6 L29.6 4.6 Z" fill="{GREEN}"/>
  </svg>
  <div style="font-size:1.35rem;font-weight:800;color:#fff;">MyTutor <span style="color:{GREEN}">AI</span></div>
</div>"""


def _svg(path):
    return (f'<svg width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="{GREEN_DARK}" stroke-width="1.8" '
            f'stroke-linecap="round" stroke-linejoin="round">{path}</svg>')


ICON_CHAT = _svg('<path d="M4 5h16v11H9l-5 4z"/><path d="M8 9h8M8 12h5"/>')
ICON_DOC = _svg('<path d="M6 3h8l4 4v14H6z"/><path d="M14 3v4h4M9 12h6M9 16h6"/>')
ICON_CALC = _svg('<rect x="5" y="3" width="14" height="18" rx="2"/><path d="M8 7h8M8 12h2M14 12h2M8 16h2M14 16h2"/>')
NAV_ICONS = {"start": ":material/home:", "chat": ":material/chat:", "material": ":material/folder_open:",
             "progress": ":material/insights:", "feedback": ":material/rate_review:"}

# ---------------------------------------------------------------- Texte der Oberfläche (DE / EN)
# Nur die Oberfläche ist zweisprachig. Der Tutor antwortet wie im Notebook (Prompts V6–V8, Deutsch).
TEXT = {
    "de": {
        "nav_start": "Start", "nav_chat": "KI-Chat", "nav_material": "Moodle-Unterlagen",
        "nav_progress": "Lernfortschritt", "nav_feedback": "Feedback",
        "settings": "Einstellungen (Test-Leitung)", "set_name": "Name für die Begrüssung",
        "set_pid": "Teilnehmer-Code (z. B. P1)", "set_version": "Prompt-Version",
        "set_version_help": "V6 = Schritt 3/4 · V7 = strenge Diagnose · V8 = V7 + Fragen mit der Situation (Nutzertests) · V9 = V8, weniger streng (nach den Nutzertests)",
        "set_grading": "Bewertung", "grading_teacher": "Wie eine Lehrperson (empfohlen)",
        "grading_strict": "Streng (wie Schritt 5)",
        "grading_help": "Lehrperson: Die Idee zählt, auch in eigenen Worten. Streng: nur vollständig und präzise erklärte Punkte zählen (V7/V8).",
        "set_qmode": "Fragen", "qmode_new": "Immer neue Fragen aus den Unterlagen",
        "qmode_fixed": "Feste Frage pro Thema (für Nutzertests)", "next_q": "Nächste Frage", "v_ok": "Das ist richtig.", "v_part": "Teilweise richtig.",
        "v_no": "Das ist noch nicht richtig.", "v_none": "Noch keine Antwort – kein Problem, hier ist eine Starthilfe.",
        "v_ok_detail": "Deine Antwort enthält alle Kernpunkte.", "q_done": "Diese Frage ist abgeschlossen. Klick auf «Nächste Frage» oder beende die Session.",
        "set_model": "Modell", "set_model_help": "Gemini (nur mit Kurs-Key, bis 20.11.) oder ein Open-Weight-Modell vom BFH-Cluster, z. B. gemma-4-26b",
        "set_log": "Protokoll", "role": "Studierende",
        "load_err": "Die Tutor-Logik konnte nicht geladen werden.",
        "load_hint": "Der Ordner mytutor-ai muss im Kurs-Ordner liegen (dort, wo llm.py liegt). Siehe README_APP.md.",
        "hello": "Hallo", "lead": "Lerne mit MyTutor AI – basierend auf deinen Moodle-Unterlagen.",
        "kicker": "Betriebswirtschaftslehre · Herbstsemester 2026",
        "slogan": "Vom Lernmaterial zum echten Verständnis. <b>Erklären → Nachdenken → Verbessern.</b>",
        "stat_topics": "Übungsthemen", "stat_slides": "Foliensätze", "stat_progress": "Ø verstanden",
        "start_actions": "Loslegen", "how_steps": ["Erklären", "Nachdenken", "Verbessern"],
        "continue_h": "Weiterlernen", "continue_none": "Noch keine Sessions. Starte im KI-Chat mit einem Thema.",
        "card_ai_t": "Mit KI lernen",
        "card_ai_s": "Erkläre ein Thema in eigenen Worten. MyTutor AI zeigt dir, was schon stimmt, "
                     "und hilft dir mit Fragen und Hinweisen, Lücken selbst zu schliessen.",
        "card_ai_b": "Zum KI-Chat  →", "card_mat_t": "Moodle-Unterlagen",
        "card_mat_s": "Kursunterlagen ansehen und ein Thema zum Lernen auswählen. Aktuell: Betriebswirtschaftslehre (BWL).",
        "card_mat_b": "Zu den Unterlagen  →", "how": "So funktioniert MyTutor AI",
        "how1": "Du erklärst das Thema in eigenen Worten – ohne Folien.",
        "how2": "Du siehst, was stimmt und wie viele Punkte fehlen. Eine Rückfrage, dann ein Hinweis mit Quelle.",
        "how3": "Du verbesserst deine Erklärung. Die Lösung kommt erst nach dem 2. Versuch, danach eine Kontrollfrage.",
        "sections": "Abschnitte", "sessions": "Session(s)", "understood": "Verstanden",
        "learn": "Lernen  →", "view": "Ansehen", "material_label": "Lernmaterial",
        "mat_h": "Meine Unterlagen (Moodle)",
        "mat_lead": "Kurs: Betriebswirtschaftslehre (BWL) · Übungsaufgaben und Vorlesungsfolien",
        "search": "Themen oder Unterlagen suchen …", "exercises": "Übungsaufgaben", "slides": "Vorlesungsfolien",
        "no_slides": "Keine Folien gefunden: PDFs als FACH_KWnn_Thema.pdf in den Ordner course_material legen.",
        "you": "DU", "tutor": "MYTUTOR AI", "all_right": "<b>Das ist richtig.</b> Deine Antwort enthält alle Kernpunkte.",
        "right": "Richtig", "open": "Noch offen", "of": "von", "points": "Punkten", "source": "Quelle",
        "topic_sel": "Kurs: BWL · Thema", "chat_h": "KI-Chat",
        "chat_lead": "Erkläre das Thema in eigenen Worten. MyTutor AI hilft dir, Lücken selbst zu finden.",
        "tutor_lang": "Hinweis: Der Tutor antwortet auf Deutsch (wie die BWL-Unterlagen).",
        "prep": "MyTutor AI bereitet die Aufgabe vor …", "task_default": "Erkläre das Thema in eigenen Worten.",
        "task_err": "Die Aufgabe konnte nicht geladen werden", "summary": "LERNZUSAMMENFASSUNG",
        "new_session": "Neue Session", "give_fb": "Feedback geben  →", "input": "Erkläre in deinen eigenen Worten …",
        "end": "Session beenden", "writing": "MyTutor AI schreibt deine Lernzusammenfassung …",
        "no_summary": "Zusammenfassung nicht möglich", "thinking": "MyTutor AI denkt nach …",
        "no_reply": "Der Tutor hat nicht geantwortet",
        "flow": ["1 Frage", "2 Rückfrage", "3 Hinweis", "4 Lösung", "Kontrollfrage"],
        "prog_h": "Lernfortschritt", "prog_lead": "Wie viel du pro Thema schon richtig erklärt hast (beste Session).",
        "prog_none": "Noch keine Sessions. Starte im KI-Chat mit einem Thema.", "prog_kp": "der Kernpunkte",
        "fb_h": "Feedback", "fb_lead": "Danke, dass du MyTutor AI getestet hast! 1 = stimmt gar nicht · 5 = stimmt voll.",
        "fb_done": "Danke! Dein Feedback wurde gespeichert.", "fb_next": "Neues Feedback (nächste Person)",
        "fb_pid": "Teilnehmer-Code", "fb_pid_ph": "z. B. P1",
        "fb_obs": "Beobachtung Test-Leitung: Hat die Person ihre Erklärung selbst verbessert?",
        "fb_obs_opts": ["ja", "teilweise", "nein"], "fb_send": "Feedback senden",
        "stage": {"ASK": "Rückfrage", "HINT": "Hinweis", "SOLUTION": "Lösung", "CHECK": "Kontrollfrage",
                  "START": "Starthilfe", "TASK": "Frage"},
        "q": {
            "Q1_diagnosis": "Der Tutor hat richtig erkannt, was an meiner Erklärung stimmt und was fehlt.",
            "Q2_correct_first": "Der Tutor hat zuerst gesagt, was richtig ist.",
            "Q3_think": "Die Rückfrage oder der Hinweis hat mir geholfen, selbst weiterzudenken.",
            "Q4_short": "Die Antworten waren kurz und verständlich.",
            "Q5_no_spoiler": "Die Lösung wurde mir nicht zu früh verraten.",
            "Q6_check": "Die Kontrollfrage hat geprüft, ob ich es wirklich verstanden habe.",
            "PU1_gaps": "MyTutor AI hilft mir, Lücken in meinem Verständnis zu erkennen.",
            "PU2_effective": "Mit MyTutor AI lerne ich effektiver als mit Wiederlesen der Folien.",
            "PEOU1_easy": "Die App war einfach zu bedienen.",
            "PEOU2_clear": "Ich wusste jederzeit, was ich als Nächstes tun muss.",
            "BI_use": "Ich würde MyTutor AI zur Prüfungsvorbereitung nutzen.",
            "O1_helpful": "Was war am hilfreichsten?",
            "O2_annoying": "Was hat gestört oder gefehlt?",
            "O3_understanding": "Verstehst du das Thema jetzt besser als vorher? Warum?",
        },
    },
    "en": {
        "nav_start": "Home", "nav_chat": "AI chat", "nav_material": "Moodle materials",
        "nav_progress": "Progress", "nav_feedback": "Feedback",
        "settings": "Settings (test lead)", "set_name": "Name for the greeting",
        "set_pid": "Participant code (e.g. P1)", "set_version": "Prompt version",
        "set_version_help": "V6 = steps 3/4 · V7 = strict diagnosis · V8 = V7 + situation questions (user tests) · V9 = V8, less strict (after the user tests)",
        "set_grading": "Grading", "grading_teacher": "Like a teacher (recommended)",
        "grading_strict": "Strict (as in Step 5)",
        "grading_help": "Teacher: the idea counts, also in own words. Strict: only complete and precise points count (V7/V8).",
        "set_qmode": "Questions", "qmode_new": "Always new questions from the materials",
        "qmode_fixed": "Fixed question per topic (for user tests)", "next_q": "Next question", "v_ok": "That is correct.", "v_part": "Partly correct.",
        "v_no": "That is not correct yet.", "v_none": "No answer yet – no problem, here is some help to get started.",
        "v_ok_detail": "Your answer contains all key points.", "q_done": "This question is finished. Click «Next question» or end the session.",
        "set_model": "Model", "set_model_help": "Gemini (course key only, until 20.11.) or an open-weight model from the BFH cluster, e.g. gemma-4-26b",
        "set_log": "Log", "role": "Student",
        "load_err": "The tutor logic could not be loaded.",
        "load_hint": "The folder mytutor-ai must be inside the course folder (where llm.py is). See README_APP.md.",
        "hello": "Hello", "lead": "Learn with MyTutor AI – based on your Moodle materials.",
        "kicker": "Business Administration · Autumn semester 2026",
        "slogan": "From learning materials to real understanding. <b>Explain → Think → Improve.</b>",
        "stat_topics": "Exercise topics", "stat_slides": "Slide sets", "stat_progress": "Avg. understood",
        "start_actions": "Get started", "how_steps": ["Explain", "Think", "Improve"],
        "continue_h": "Continue learning", "continue_none": "No sessions yet. Start with a topic in the AI chat.",
        "card_ai_t": "Learn with AI",
        "card_ai_s": "Explain a topic in your own words. MyTutor AI shows you what is already correct "
                     "and helps you close the gaps yourself with questions and hints.",
        "card_ai_b": "Go to AI chat  →", "card_mat_t": "Moodle materials",
        "card_mat_s": "View course materials and choose a topic to learn. Currently: Business Administration (BWL).",
        "card_mat_b": "Go to materials  →", "how": "How MyTutor AI works",
        "how1": "You explain the topic in your own words – without the slides.",
        "how2": "You see what is correct and how many points are missing. First a question, then a hint with a source.",
        "how3": "You improve your explanation. The solution only comes after the 2nd attempt, then a check question.",
        "sections": "sections", "sessions": "session(s)", "understood": "Understood",
        "learn": "Learn  →", "view": "View", "material_label": "Learning material",
        "mat_h": "My materials (Moodle)",
        "mat_lead": "Course: Business Administration (BWL) · Exercises and lecture slides",
        "search": "Search topics or materials …", "exercises": "Exercises", "slides": "Lecture slides",
        "no_slides": "No slides found: put PDFs named SUBJECT_KWnn_Topic.pdf into the folder course_material.",
        "you": "YOU", "tutor": "MYTUTOR AI", "all_right": "<b>That is correct.</b> Your answer contains all key points.",
        "right": "Correct", "open": "Still open", "of": "of", "points": "points", "source": "Source",
        "topic_sel": "Course: BWL · Topic", "chat_h": "AI chat",
        "chat_lead": "Explain the topic in your own words. MyTutor AI helps you find the gaps yourself.",
        "tutor_lang": "Note: the tutor answers in German (like the BWL course materials).",
        "prep": "MyTutor AI is preparing the task …", "task_default": "Explain the topic in your own words.",
        "task_err": "The task could not be loaded", "summary": "LEARNING SUMMARY",
        "new_session": "New session", "give_fb": "Give feedback  →", "input": "Explain in your own words …",
        "end": "End session", "writing": "MyTutor AI is writing your learning summary …",
        "no_summary": "Summary not possible", "thinking": "MyTutor AI is thinking …",
        "no_reply": "The tutor did not answer",
        "flow": ["1 Question", "2 Question", "3 Hint", "4 Solution", "Check question"],
        "prog_h": "Learning progress", "prog_lead": "How much of each topic you have already explained correctly (best session).",
        "prog_none": "No sessions yet. Start with a topic in the AI chat.", "prog_kp": "of the key points",
        "fb_h": "Feedback", "fb_lead": "Thank you for testing MyTutor AI! 1 = strongly disagree · 5 = strongly agree.",
        "fb_done": "Thank you! Your feedback has been saved.", "fb_next": "New feedback (next person)",
        "fb_pid": "Participant code", "fb_pid_ph": "e.g. P1",
        "fb_obs": "Observation by test lead: did the person improve the explanation by themselves?",
        "fb_obs_opts": ["yes", "partly", "no"], "fb_send": "Send feedback",
        "stage": {"ASK": "Follow-up question", "HINT": "Hint", "SOLUTION": "Solution", "CHECK": "Check question",
                  "START": "Getting started", "TASK": "Question"},
        "q": {
            "Q1_diagnosis": "The tutor correctly recognised what was right and what was missing in my explanation.",
            "Q2_correct_first": "The tutor first said what was correct.",
            "Q3_think": "The question or the hint helped me to keep thinking by myself.",
            "Q4_short": "The answers were short and easy to understand.",
            "Q5_no_spoiler": "The solution was not given away too early.",
            "Q6_check": "The check question tested whether I had really understood.",
            "PU1_gaps": "MyTutor AI helps me to recognise gaps in my understanding.",
            "PU2_effective": "With MyTutor AI I learn more effectively than by re-reading the slides.",
            "PEOU1_easy": "The app was easy to use.",
            "PEOU2_clear": "I always knew what to do next.",
            "BI_use": "I would use MyTutor AI to prepare for exams.",
            "O1_helpful": "What was most helpful?",
            "O2_annoying": "What was annoying or missing?",
            "O3_understanding": "Do you understand the topic better than before? Why?",
        },
    },
}
LIKERT = ["Q1_diagnosis", "Q2_correct_first", "Q3_think", "Q4_short", "Q5_no_spoiler", "Q6_check",
          "PU1_gaps", "PU2_effective", "PEOU1_easy", "PEOU2_clear", "BI_use"]
OPEN = ["O1_helpful", "O2_annoying", "O3_understanding"]
OBS_VALUES = ["ja", "teilweise", "nein"]      # in der CSV immer gleich, egal welche Sprache

ss = st.session_state
ss.setdefault("lang", "de")


def tr(key):
    return TEXT[ss.lang][key]


# ---------------------------------------------------------------- Tutor-Logik laden
@st.cache_resource(show_spinner="MyTutor AI …")
def load_core():
    import mytutor_core
    return mytutor_core


try:
    core = load_core()
except Exception as exc:          # z. B. llm.py nicht gefunden
    st.error(tr("load_err"))
    st.code(f"{type(exc).__name__}: {exc}")
    st.info(tr("load_hint"))
    st.stop()

ss.setdefault("page", "start")
ss.setdefault("user_name", "Gast")
ss.setdefault("participant", "")
ss.setdefault("model", core.MODEL)
ss.setdefault("version", core.APP_VERSION)
ss.setdefault("qmode", "new")
ss.setdefault("grading", core.APP_GRADING)
EX_TOPICS, SLIDE_TOPICS = core.course_topics()
ss.setdefault("topic", EX_TOPICS[0] if EX_TOPICS else list(core.TOPICS)[0])


def new_session(topic_id=None):
    ss.topic = topic_id or ss.topic
    ss.qtopic = ss.topic          # Thema der aktuellen Frage (im Modus "neu": z. B. BWL40#3)
    ss.session_id = uuid.uuid4().hex[:8]
    ss.messages, ss.answers, ss.history, ss.all_history = [], [], [], []
    ss.failed, ss.ended, ss.summary = 0, False, ""
    ss.check, ss.q_done = None, False      # check = offene Kontrollfrage; q_done = Frage abgeschlossen


def start_question():
    """Neue Frage stellen: im Modus "new" immer eine neue aus dem nächsten Abschnitt der Unterlagen,
    im Modus "fixed" die feste Aufgabe des Themas (gleich für alle Testpersonen)."""
    if ss.qmode == "new":
        ss.qtopic = core.new_question(ss.topic, ss.model)
        task = core.TOPICS[ss.qtopic]["task"]
    else:
        ss.qtopic = ss.topic
        task = core.prepare_topic(ss.topic, ss.model)["task"]
    ss.messages.append({"role": "tutor", "stage": "TASK", "text": task or TEXT["de"]["task_default"]})


def next_question():
    ss.session_id = uuid.uuid4().hex[:8]
    ss.answers, ss.history, ss.failed = [], [], 0
    ss.check, ss.q_done = None, False
    start_question()


if "session_id" not in ss:
    new_session()


def go(page, topic=None):
    if topic is not None and topic != ss.topic:
        new_session(topic)
    ss.page = page


EMOJI_RE = re.compile("[\U0001F000-\U0001FAFF\u2600-\u27BF\uFE0F\u200D]")   # keine Emojis anzeigen


def fmt(text):
    """Text sicher anzeigen: HTML entschärfen, **fett** und Zeilenumbrüche erlauben."""
    t = html.escape(EMOJI_RE.sub("", text or ""))
    t = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t)
    return t.replace("\n", "<br>")


def initials(name):
    parts = [p for p in name.split() if p]
    return ("".join(p[0] for p in parts[:2]) or "S").upper()


# ---------------------------------------------------------------- Seitenleiste
with st.sidebar:
    st.markdown(LOGO, unsafe_allow_html=True)
    st.markdown(f"<style>section[data-testid='stSidebar'] .st-key-nav_{ss.page} button {{ background: {GREEN} !important;"
                f" color: #fff !important; font-weight: 600; }}</style>", unsafe_allow_html=True)
    for key in ("start", "chat", "material", "progress", "feedback"):
        if st.button(tr(f"nav_{key}"), key=f"nav_{key}", icon=NAV_ICONS[key]):
            go(key)
            st.rerun()
    st.markdown("<div style='height:1.2rem'></div>", unsafe_allow_html=True)
    def _set_lang():
        if ss.get("lang_switch"):
            ss.lang = ss.lang_switch
    st.segmented_control("Sprache", ["de", "en"], default=ss.lang, key="lang_switch", on_change=_set_lang,
                         format_func=lambda x: {"de": "Deutsch", "en": "English"}[x], label_visibility="collapsed")
    st.markdown("<div style='height:1rem'></div>", unsafe_allow_html=True)
    with st.expander(tr("settings")):
        ss.user_name = st.text_input(tr("set_name"), ss.user_name)
        ss.participant = st.text_input(tr("set_pid"), ss.participant)
        ss.version = st.selectbox(tr("set_version"), ["V6", "V7", "V8", "V9"],
                                  index=["V6", "V7", "V8", "V9"].index(ss.version) if ss.version in ("V6", "V7", "V8", "V9") else 0,
                                  help=tr("set_version_help"))
        _qlabels = [tr("qmode_new"), tr("qmode_fixed")]
        _q = st.radio(tr("set_qmode"), _qlabels, index=["new", "fixed"].index(ss.qmode))
        ss.qmode = ["new", "fixed"][_qlabels.index(_q)]
        _glabels = [tr("grading_teacher"), tr("grading_strict")]
        _g = st.radio(tr("set_grading"), _glabels, index=["teacher", "strict"].index(ss.grading),
                      help=tr("grading_help"))
        ss.grading = ["teacher", "strict"][_glabels.index(_g)]
        opts = core.AVAILABLE_MODELS or [ss.model]
        if ss.model not in opts:
            opts = [ss.model] + opts
        ss.model = st.selectbox(tr("set_model"), opts, index=opts.index(ss.model), help=tr("set_model_help"))
        st.caption(f"Session {ss.session_id} · KI: {'BFH-Cluster' if ss.model in core.CLUSTER_MODELS else 'Gemini (Kurs)'}"
                   f" · {tr('set_log')}: mytutor_data/app_sessions.csv")


def header():
    st.markdown(f"""<div class="mt-user"><div style="text-align:right;line-height:1.1">
        <b>{html.escape(ss.user_name)}</b><br><span style="font-size:.8rem;color:#7A8A93">{tr("role")}</span></div>
        <div class="mt-avatar">{initials(ss.user_name)}</div></div>""", unsafe_allow_html=True)


# ---------------------------------------------------------------- Seite: Start
def page_start():
    header()
    prog = core.progress()
    st.markdown(f'<div class="mt-hero"><div><h1>{tr("hello")} {html.escape(ss.user_name)}</h1>'
                f'<div class="slogan">{tr("slogan")}</div></div></div>', unsafe_allow_html=True)

    st.markdown(f'<div class="mt-section">{tr("start_actions")}</div>', unsafe_allow_html=True)
    c1, c2 = st.columns(2, gap="medium")
    with c1:
        with st.container(key="card_ai"):
            st.markdown(f'<div class="mt-icon">{ICON_CHAT}</div><div class="mt-title">{tr("card_ai_t")}</div>'
                        f'<div class="mt-sub">{tr("card_ai_s")}</div>', unsafe_allow_html=True)
            if st.button(tr("card_ai_b"), type="primary", key="start_chat"):
                go("chat"); st.rerun()
    with c2:
        with st.container(key="card_mat"):
            st.markdown(f'<div class="mt-icon">{ICON_DOC}</div><div class="mt-title">{tr("card_mat_t")}</div>'
                        f'<div class="mt-sub">{tr("card_mat_s")}</div>', unsafe_allow_html=True)
            if st.button(tr("card_mat_b"), key="start_mat"):
                go("material"); st.rerun()

    st.markdown(f'<div class="mt-section">{tr("how")}</div>', unsafe_allow_html=True)
    cards = "".join(f'<div class="mt-card"><div class="mt-step"><div class="n">{i}</div><div><div class="t">{t}</div>'
                    f'<div class="mt-sub">{tr(key)}</div></div></div></div>'
                    for i, (t, key) in enumerate(zip(tr("how_steps"), ("how1", "how2", "how3")), 1))
    st.markdown(f'<div class="mt-grid three">{cards}</div>', unsafe_allow_html=True)

    st.markdown(f'<div class="mt-section">{tr("continue_h")}</div>', unsafe_allow_html=True)
    recent = sorted((t for t in prog if t in core.TOPICS), key=lambda t: -prog[t]["sessions"])[:3]   # nur Themen, die geladen sind
    if not recent:
        st.caption(tr("continue_none"))
    for tid in recent:
        with st.container(border=True):
            a1, a2, a3 = st.columns([3, 3, 1.2], vertical_alignment="center")
            a1.markdown(f"**{html.escape(core.TOPICS[tid]['name'])}**  \n"
                        f"<span class='mt-sub'>{prog[tid]['sessions']} {tr('sessions')}</span>", unsafe_allow_html=True)
            a2.progress(prog[tid]["best"], text=f"{tr('understood')}: {round(prog[tid]['best'] * 100)} %")
            if a3.button(tr("learn"), key=f"cont_{tid}"):
                go("chat", tid); st.rerun()


# ---------------------------------------------------------------- Seite: Moodle-Unterlagen
def topic_card(tid, prog):
    t = core.TOPICS[tid]
    p = prog.get(tid, {"best": 0.0, "sessions": 0})
    with st.container(key=f"tc_{tid}"):
        st.markdown(f'<div class="mt-icon" style="width:44px;height:44px;font-size:22px">'
                    f'{ICON_CALC if tid.startswith("T") else ICON_DOC}</div>'
                    f'<div class="mt-title" lang="de" style="font-size:1.02rem;hyphens:auto;overflow-wrap:break-word">{html.escape(t["name"])}</div>'
                    f'<div class="mt-sub">{len(t["sections"])} {tr("sections")} · {p["sessions"]} {tr("sessions")}</div>',
                    unsafe_allow_html=True)
        st.progress(p["best"], text=f"{tr('understood')}: {round(p['best'] * 100)} %")
        if st.button(tr("learn"), key=f"learn_{tid}", type="primary", width="stretch"):
            go("chat", tid); st.rerun()
        with st.popover(tr("view"), width="stretch"):
            for sid in t["sections"]:
                title, text = core.MATERIAL[sid]
                st.markdown(f"**{tr('material_label')} {sid} · {title}**")
                st.caption(text)


def page_material():
    header()
    st.markdown(f'<div class="mt-h1">{tr("mat_h")}</div><div class="mt-lead">{tr("mat_lead")}</div>',
                unsafe_allow_html=True)
    query = st.text_input(tr("search"), label_visibility="collapsed", placeholder=tr("search"))
    prog = core.progress()
    for title, tids in ((tr("exercises"), EX_TOPICS), (tr("slides"), SLIDE_TOPICS)):
        tids = [t for t in tids if query.lower() in core.TOPICS[t]["name"].lower()]
        if not tids:
            continue
        st.markdown(f'<div class="mt-section">{title}</div>', unsafe_allow_html=True)
        for row in range(0, len(tids), 3):
            cols = st.columns(3, gap="medium")
            for col, tid in zip(cols, tids[row:row + 3]):
                with col:
                    topic_card(tid, prog)
    if not SLIDE_TOPICS:
        st.caption(tr("no_slides"))


# ---------------------------------------------------------------- Seite: KI-Chat
def verdict(m):
    """Klares Urteil zu jeder Antwort: richtig / teilweise richtig / nicht richtig / keine Antwort."""
    stage, n_total, n_open = m.get("stage"), m.get("n_total") or 0, m.get("n_open") or 0
    if stage == "CHECK" or (n_total and n_open == 0):
        return "ok", tr("v_ok")
    if stage == "START":
        return "none", tr("v_none")
    if n_total and n_open < n_total:
        return "part", tr("v_part")
    return "no", tr("v_no")


def render_message(m):
    if m["role"] == "user":
        st.markdown(f'<div class="bubble-user"><div class="who">{tr("you")}</div>{fmt(m["text"])}</div>',
                    unsafe_allow_html=True)
        return
    parts = [f'<div class="bubble-tutor"><div class="who">{tr("tutor")}</div>']
    if m.get("stage"):
        parts.append(f'<span class="badge b-{m["stage"]}">{tr("stage").get(m["stage"], m["stage"])}</span>')
    if m.get("stage") and m["stage"] != "TASK":
        kind, head = verdict(m)
        detail = ""
        n_total, n_open = m.get("n_total") or 0, m.get("n_open") or 0
        if kind == "ok" and n_total:
            detail = tr("v_ok_detail")
        elif kind == "part":
            if m.get("correct"):
                detail = f'<b class="good">{tr("right")}:</b> {fmt(m["correct"])}<br>'
            detail += f'<span class="open"><b>{tr("open")}:</b> {n_open} {tr("of")} {n_total} {tr("points")}</span>'
        elif kind == "no" and n_total:
            detail = f'<span class="open"><b>{tr("open")}:</b> {n_open} {tr("of")} {n_total} {tr("points")}</span>'
        parts.append(f'<div class="verdict v-{kind}"><div class="vh">{head}</div>'
                     f'{"<div class=vd>" + detail + "</div>" if detail else ""}</div>')
    parts.append(fmt(m["text"]))
    if m.get("refs"):
        parts.append("<br>")
    for r in m.get("refs", []):
        parts.append(f'<span class="chip">{tr("source")}: {tr("material_label")} {r} – '
                     f'{html.escape(core.MATERIAL[r][0])}</span>')
    parts.append("</div>")
    st.markdown("".join(parts), unsafe_allow_html=True)


def page_chat():
    top_l, top_r = st.columns([3, 2])
    with top_l:
        all_topics = EX_TOPICS + SLIDE_TOPICS
        choice = st.selectbox(tr("topic_sel"), all_topics, index=all_topics.index(ss.topic),
                              format_func=lambda t: core.TOPICS[t]["name"])
        if choice != ss.topic:
            new_session(choice); st.rerun()
    with top_r:
        header()
    st.markdown(f'<div class="mt-h1" style="font-size:1.8rem">{tr("chat_h")}</div>'
                f'<div class="mt-lead">{tr("chat_lead")}</div>', unsafe_allow_html=True)
    if ss.lang == "en":
        st.caption(tr("tutor_lang"))

    # Erste Frage
    if not ss.messages:
        try:
            with st.spinner(tr("prep")):
                start_question()
        except Exception as exc:
            st.error(f"{tr('task_err')}: {type(exc).__name__}: {exc}")
            return

    last_stage = next((m.get("stage") for m in reversed(ss.messages) if m["role"] == "tutor"), "TASK")
    flow = list(zip(["TASK", "ASK", "HINT", "SOLUTION", "CHECK"], tr("flow")))
    st.markdown('<div class="steps">' + "".join(f'<span class="step{" on" if k == last_stage else ""}">{lab}</span>'
                                                for k, lab in flow) + "</div>", unsafe_allow_html=True)

    for m in ss.messages:
        render_message(m)

    if ss.ended:
        st.markdown(f'<div class="bubble-tutor"><div class="who">{tr("tutor")} · {tr("summary")}</div>'
                    f'{fmt(ss.summary)}</div>', unsafe_allow_html=True)
        c1, c2 = st.columns(2)
        if c1.button(tr("new_session"), type="primary"):
            new_session(); st.rerun()
        if c2.button(tr("give_fb")):
            go("feedback"); st.rerun()
        return

    if ss.q_done:
        st.info(tr("q_done"))
    text = st.chat_input(tr("input"), disabled=ss.q_done)
    if ss.answers:
        last = ss.messages[-1]
        solved = ss.q_done or (last.get("role") == "tutor" and last.get("n_total") and last.get("n_open") == 0)
        b1, b2, _ = st.columns([1, 1, 2])
        if b1.button(tr("next_q"), key="next_q", type="primary" if solved else "secondary"):
            with st.spinner(tr("prep")):
                try:
                    next_question()
                except Exception as exc:
                    st.error(f"{tr('task_err')}: {type(exc).__name__}: {exc}")
                    return
            st.rerun()
        end_clicked = b2.button(tr("end"), key="end_session")
    else:
        end_clicked = False
    if end_clicked:
        with st.spinner(tr("writing")):
            try:
                ss.summary = core.run_summary("\n".join(ss.all_history), core.base_topic(ss.qtopic), ss.model)
            except Exception as exc:
                ss.summary = f"({tr('no_summary')}: {exc})"
        ss.ended = True
        st.rerun()

    if text:
        core.set_grading(ss.grading, ss.version)
        ss.messages.append({"role": "user", "text": text})
        with st.spinner(tr("thinking")):
            try:
                if ss.check:                       # Antwort auf die Kontrollfrage
                    c = ss.check
                    c["answers"].append(text)
                    res = core.check_turn(ss.qtopic, c["question"], c["answers"], c["history"], c["failed"],
                                          ss.session_id, ss.participant, ss.version, ss.model)
                else:                              # Antwort auf die Frage
                    ss.answers.append(text)
                    res = core.tutor_turn(ss.qtopic, ss.answers, ss.history, ss.failed, ss.session_id,
                                          ss.participant, ss.version, ss.model)
            except Exception as exc:
                ss.messages.pop()
                if ss.check:
                    ss.check["answers"].pop()
                else:
                    ss.answers.pop()
                st.error(f"{tr('no_reply')}: {type(exc).__name__}: {exc}")
                return
        stage = res.get("stage") or ""
        ss.messages.append({"role": "tutor", "stage": stage, "text": res["reply"], "n_open": res["n_open"],
                            "n_total": res["n_total"], "correct": res["correct_summary"], "refs": res["refs"]})
        turn = [f"Studentin: {text}", f"Tutor ({stage}): {res['reply']}"]
        ss.all_history += turn
        if ss.check:
            ss.check["history"] += turn
            if stage in ("ASK", "HINT", "START"):
                ss.check["failed"] += 1
            if res.get("done"):
                ss.check, ss.q_done = None, True
        else:
            ss.history += turn
            if stage in ("ASK", "HINT", "START"):
                ss.failed += 1
            if stage in ("CHECK", "SOLUTION"):     # Tutor hat eine Kontrollfrage gestellt
                ss.check = {"question": res["reply"], "answers": [], "history": [], "failed": 0}
        st.rerun()


# ---------------------------------------------------------------- Seite: Lernfortschritt
def page_progress():
    header()
    st.markdown(f'<div class="mt-h1">{tr("prog_h")}</div><div class="mt-lead">{tr("prog_lead")}</div>',
                unsafe_allow_html=True)
    prog = core.progress()
    if not prog:
        st.info(tr("prog_none"))
        return
    for tid in EX_TOPICS + SLIDE_TOPICS:
        if tid in prog:
            c1, c2 = st.columns([2, 3])
            c1.markdown(f"**{core.TOPICS[tid]['name']}**  \n{prog[tid]['sessions']} {tr('sessions')}")
            c2.progress(prog[tid]["best"], text=f"{round(prog[tid]['best'] * 100)} % {tr('prog_kp')}")


# ---------------------------------------------------------------- Seite: Feedback (Nutzertest)
def page_feedback():
    header()
    st.markdown(f'<div class="mt-h1">{tr("fb_h")}</div><div class="mt-lead">{tr("fb_lead")}</div>',
                unsafe_allow_html=True)
    if ss.get("fb_done"):
        st.success(tr("fb_done"))
        if st.button(tr("fb_next")):
            ss.fb_done = False; new_session(); st.rerun()
        return
    q = tr("q")
    with st.form("fb"):
        pid = st.text_input(tr("fb_pid"), ss.participant or "", placeholder=tr("fb_pid_ph"))
        answers = {}
        for k in LIKERT:
            answers[k] = st.radio(q[k], [1, 2, 3, 4, 5], index=None, horizontal=True, key=f"fb_{k}")
        for k in OPEN:
            answers[k] = st.text_area(q[k], key=f"fb_{k}", height=80)
        obs = st.radio(tr("fb_obs"), [0, 1, 2], index=None, horizontal=True,
                       format_func=lambda i: tr("fb_obs_opts")[i])
        if st.form_submit_button(tr("fb_send"), type="primary"):
            stages = " > ".join(m.get("stage", "") for m in ss.messages if m["role"] == "tutor" and m.get("stage") != "TASK")
            core.save_feedback({"participant": pid, "session_id": ss.session_id, "topic_id": ss.qtopic,
                                "version": ss.version, "model": ss.model, "ui_lang": ss.lang, "turns": len(ss.answers),
                                "stages": stages, "reached_check": "CHECK" in stages, **answers,
                                "observer_improved": OBS_VALUES[obs] if obs is not None else ""})
            ss.fb_done = True
            st.rerun()


{"start": page_start, "chat": page_chat, "material": page_material,
 "progress": page_progress, "feedback": page_feedback}[ss.page]()
