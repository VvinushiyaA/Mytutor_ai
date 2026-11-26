"""MyTutor AI – Chat im Notebook (für JupyterHub ohne Web-Proxy).

Gleiche Logik wie app.py: mytutor_core.tutor_turn (Diagnose -> Stufe im Code -> Antwort),
gleiche Protokolle (mytutor_data/app_sessions.csv, app_feedback.csv).

Im Notebook:
    %cd ~/work/notebooks/mytutor_ai
    import sys; sys.path.insert(0, "app")
    import notebook_chat as nc
    nc.chat()              # Chat mit Knöpfen
    nc.feedback()          # Fragebogen nach dem Test
"""
import html
import re
import uuid

import mytutor_core as core

try:
    import ipywidgets as w
    from IPython.display import display, HTML
except ImportError:            # ohne ipywidgets: chat_text() benutzen
    w = None

NAVY, GREEN, GREEN_DARK, GREEN_SOFT = "#0F2A3A", "#4CAF50", "#2E7D32", "#EAF5E4"
STAGE = {"ASK": "Rückfrage", "HINT": "Hinweis", "SOLUTION": "Lösung", "CHECK": "Kontrollfrage", "TASK": "Aufgabe"}
STAGE_COLORS = {"ASK": ("#E3F0FB", "#1F5F95"), "HINT": ("#FFF3D6", "#8A5A00"), "SOLUTION": ("#FDE7E3", "#A23A22"),
                "CHECK": ("#E3F4E1", GREEN_DARK), "TASK": ("#ECEFF1", "#455A64")}

CSS = f"""<style>
.mt-wrap {{ font-family: 'Source Sans Pro', 'Segoe UI', sans-serif; background:#F5F7F4; padding:14px; border-radius:14px; }}
.mt-bar {{ background:{NAVY}; color:#fff; padding:10px 16px; border-radius:12px; display:flex; align-items:center;
          justify-content:space-between; font-size:18px; font-weight:800; }}
.mt-bar span.ai {{ color:{GREEN}; }}
.mt-av {{ width:32px; height:32px; border-radius:50%; background:#D9EFCF; color:{GREEN_DARK}; font-size:14px;
         display:inline-flex; align-items:center; justify-content:center; font-weight:700; }}
.mt-u {{ background:{GREEN_SOFT}; border:1px solid #D5EBCB; border-radius:14px 14px 4px 14px; padding:9px 12px;
        margin:8px 0 8px 18%; }}
.mt-t {{ background:#fff; border:1px solid #E3E9E1; border-radius:14px 14px 14px 4px; padding:10px 13px;
        margin:8px 18% 8px 0; }}
.mt-who {{ font-size:11px; color:#7A8A93; font-weight:600; margin-bottom:3px; }}
.mt-badge {{ display:table; padding:1px 9px; border-radius:999px; font-size:11px; font-weight:700; margin-bottom:5px; }}
.mt-diag {{ background:#F6FAF4; border-left:4px solid {GREEN}; border-radius:6px; padding:6px 9px; margin-bottom:6px;
           font-size:13px; }}
.mt-open {{ color:#9A6B00; }}
.mt-chip {{ display:inline-block; background:{GREEN_SOFT}; border:1px solid #D5EBCB; color:{GREEN_DARK}; border-radius:7px;
           padding:1px 7px; font-size:12px; margin:6px 5px 0 0; }}
.mt-steps span {{ display:inline-block; padding:2px 10px; border-radius:999px; background:#E9EEE8; color:#5B6B75;
                 font-size:12px; margin:8px 4px 4px 0; }}
.mt-steps span.on {{ background:{NAVY}; color:#fff; font-weight:600; }}
</style>"""


def _fmt(text):
    t = html.escape(text or "")
    t = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t)
    return t.replace("\n", "<br>")


def _bubble(m):
    if m["role"] == "user":
        return f'<div class="mt-u"><div class="mt-who">DU</div>{_fmt(m["text"])}</div>'
    bg, fg = STAGE_COLORS.get(m.get("stage"), ("#ECEFF1", "#455A64"))
    out = [f'<div class="mt-t"><div class="mt-who">MYTUTOR AI</div>']
    if m.get("stage"):
        out.append(f'<span class="mt-badge" style="background:{bg};color:{fg}">{STAGE.get(m["stage"], m["stage"])}</span>')
    if m.get("n_total"):
        if m["n_open"] == 0:
            out.append('<div class="mt-diag"><b>Das ist richtig.</b> Deine Antwort enthält alle Kernpunkte.</div>')
        else:
            out.append(f'<div class="mt-diag"><b>Richtig:</b> {_fmt(m.get("correct") or "–")}<br>'
                       f'<span class="mt-open"><b>Noch offen:</b> {m["n_open"]} von {m["n_total"]} Punkten</span></div>')
    out.append(_fmt(m["text"]))
    for r in m.get("refs", []):
        out.append(f'<span class="mt-chip">Quelle: Lernmaterial {r} – {html.escape(core.MATERIAL[r][0])}</span>')
    out.append("</div>")
    return "".join(out)


class Session:
    """Eine Lern-Session: gleiche Logik wie im KI-Chat der App."""

    def __init__(self, topic, version=None, model=None, participant=""):
        self.topic, self.version, self.model, self.participant = topic, version or core.APP_VERSION, model, participant
        self.id = uuid.uuid4().hex[:8]
        self.messages, self.answers, self.history = [], [], []
        self.failed, self.summary = 0, ""
        t = core.prepare_topic(topic, model)
        self.messages.append({"role": "tutor", "stage": "TASK", "text": t["task"] or "Erkläre das Thema in eigenen Worten."})

    def send(self, text):
        self.answers.append(text)
        self.messages.append({"role": "user", "text": text})
        try:
            res = core.tutor_turn(self.topic, self.answers, self.history, self.failed, self.id,
                                  self.participant, self.version, self.model)
        except Exception:
            self.answers.pop(); self.messages.pop()
            raise
        self.messages.append({"role": "tutor", "stage": res.get("stage") or "", "text": res["reply"],
                              "n_open": res["n_open"], "n_total": res["n_total"],
                              "correct": res["correct_summary"], "refs": res["refs"]})
        self.history += [f"Studentin: {text}", f"Tutor ({res.get('stage')}): {res['reply']}"]
        if res.get("stage") in ("ASK", "HINT"):
            self.failed += 1
        return res

    def end(self):
        self.summary = core.run_summary("\n".join(self.history), self.topic, self.model)
        return self.summary

    def stages(self):
        return " > ".join(m["stage"] for m in self.messages if m["role"] == "tutor" and m.get("stage") not in ("TASK", ""))

    def html(self, name="Gast"):
        last = next((m.get("stage") for m in reversed(self.messages) if m["role"] == "tutor"), "TASK")
        steps = "".join(f'<span class="{"on" if k == last else ""}">{lab}</span>' for k, lab in
                        (("TASK", "1 Erklären"), ("ASK", "2 Rückfrage"), ("HINT", "3 Hinweis"),
                         ("SOLUTION", "4 Lösung"), ("CHECK", "Kontrollfrage")))
        ini = "".join(p[0] for p in name.split()[:2]).upper() or "S"
        body = "".join(_bubble(m) for m in self.messages)
        if self.summary:
            body += f'<div class="mt-t"><div class="mt-who">MYTUTOR AI · LERNZUSAMMENFASSUNG</div>{_fmt(self.summary)}</div>'
        return (f'{CSS}<div class="mt-wrap"><div class="mt-bar"><div>MyTutor <span class="ai">AI</span> · KI-Chat · '
                f'{html.escape(core.TOPICS[self.topic]["name"])}</div><span class="mt-av">{ini}</span></div>'
                f'<div class="mt-steps">{steps}</div>{body}</div>')


LAST = {"session": None}       # damit feedback() die letzte Session kennt


def chat(topic=None, version=None, model=None, participant="", name="Gast"):
    """Chat mit Knöpfen im Notebook anzeigen."""
    if w is None:
        print("ipywidgets fehlt: zuerst  %pip install ipywidgets  ausführen oder nc.chat_text() benutzen.")
        return
    ex, slides = core.course_topics()
    topics = ex + slides
    pick = w.Dropdown(options=[(core.TOPICS[t]["name"], t) for t in topics], value=topic or topics[0],
                      description="Thema:", layout=w.Layout(width="60%"))
    pid = w.Text(value=participant, description="Code:", placeholder="P1", layout=w.Layout(width="25%"))
    view = w.HTML()
    box = w.Textarea(placeholder="Erkläre in deinen eigenen Worten …", layout=w.Layout(width="100%", height="90px"))
    send = w.Button(description="Senden", button_style="success", icon="send")
    end = w.Button(description="Session beenden", icon="flag-checkered")
    new = w.Button(description="Neue Session", icon="refresh")
    status = w.HTML()
    state = {}

    def start(_=None):
        status.value = "Aufgabe wird vorbereitet …"
        try:
            state["s"] = Session(pick.value, version, model, pid.value.strip())
        except Exception as exc:
            status.value = f"Aufgabe nicht geladen: {html.escape(str(exc))}"
            return
        if LAST["session"] is None or not LAST["session"].answers:
            LAST["session"] = state["s"]
        box.value, status.value = "", ""
        view.value = state["s"].html(name)
        send.disabled = end.disabled = False

    def on_send(_):
        text = box.value.strip()
        if not text:
            return
        s = state["s"]
        s.participant = pid.value.strip()
        send.disabled = True
        status.value = "MyTutor AI denkt nach …"
        try:
            s.send(text)
            LAST["session"] = s
            box.value, status.value = "", ""
        except Exception as exc:
            status.value = f"Keine Antwort: {html.escape(type(exc).__name__ + ': ' + str(exc))}"
        view.value = s.html(name)
        send.disabled = False

    def on_end(_):
        s = state["s"]
        if not s.answers:
            status.value = "Schreib zuerst eine Erklärung."
            return
        status.value = "Lernzusammenfassung …"
        try:
            s.end()
            status.value = "Session beendet. Jetzt  nc.feedback()  ausführen."
        except Exception as exc:
            status.value = f"{html.escape(str(exc))}"
        view.value = s.html(name)
        send.disabled = end.disabled = True

    send.on_click(on_send); end.on_click(on_end); new.on_click(start)
    pick.observe(lambda ch: start(), names="value")
    display(w.VBox([w.HBox([pick, pid]), view, box, w.HBox([send, end, new]), status]))
    start()


QUESTIONS = [
    ("Q1_diagnosis", "Der Tutor hat richtig erkannt, was an meiner Erklärung stimmt und was fehlt."),
    ("Q2_correct_first", "Der Tutor hat zuerst gesagt, was richtig ist."),
    ("Q3_think", "Die Rückfrage oder der Hinweis hat mir geholfen, selbst weiterzudenken."),
    ("Q4_short", "Die Antworten waren kurz und verständlich."),
    ("Q5_no_spoiler", "Die Lösung wurde mir nicht zu früh verraten."),
    ("Q6_check", "Die Kontrollfrage hat geprüft, ob ich es wirklich verstanden habe."),
    ("PU1_gaps", "MyTutor AI hilft mir, Lücken in meinem Verständnis zu erkennen."),
    ("PU2_effective", "Mit MyTutor AI lerne ich effektiver als mit Wiederlesen der Folien."),
    ("PEOU1_easy", "Die App war einfach zu bedienen."),
    ("PEOU2_clear", "Ich wusste jederzeit, was ich als Nächstes tun muss."),
    ("BI_use", "Ich würde MyTutor AI zur Prüfungsvorbereitung nutzen."),
]
OPEN = [("O1_helpful", "Was war am hilfreichsten?"), ("O2_annoying", "Was hat gestört oder gefehlt?"),
        ("O3_understanding", "Verstehst du das Thema jetzt besser als vorher? Warum?")]


def feedback():
    """Fragebogen (1 = stimmt gar nicht · 5 = stimmt voll). Speichert in mytutor_data/app_feedback.csv."""
    if w is None:
        print("ipywidgets fehlt: zuerst  %pip install ipywidgets  ausführen.")
        return
    s = LAST["session"]
    pid = w.Text(value=s.participant if s else "", description="Code:", placeholder="P1")
    likert = {k: w.ToggleButtons(options=["1", "2", "3", "4", "5"], value=None, style={"button_width": "42px"})
              for k, _ in QUESTIONS}
    texts = {k: w.Textarea(layout=w.Layout(width="90%", height="60px")) for k, _ in OPEN}
    obs = w.ToggleButtons(options=["ja", "teilweise", "nein"], value=None)
    save = w.Button(description="Feedback speichern", button_style="success", icon="save")
    msg = w.HTML()
    rows = [w.HTML(f"{CSS}<div class='mt-bar'>Feedback · 1 = stimmt gar nicht · 5 = stimmt voll</div>"), pid]
    for k, q in QUESTIONS:
        rows += [w.HTML(f"<b>{html.escape(q)}</b>"), likert[k]]
    for k, q in OPEN:
        rows += [w.HTML(f"<b>{html.escape(q)}</b>"), texts[k]]
    rows += [w.HTML("<b>Beobachtung Test-Leitung: Hat die Person ihre Erklärung selbst verbessert?</b>"), obs, save, msg]

    def on_save(_):
        row = {"participant": pid.value.strip(), "session_id": s.id if s else "", "topic_id": s.topic if s else "",
               "version": s.version if s else "", "model": (s.model or core.MODEL) if s else "", "ui_lang": "de-notebook",
               "turns": len(s.answers) if s else 0, "stages": s.stages() if s else "",
               "reached_check": "CHECK" in (s.stages() if s else "")}
        row.update({k: likert[k].value or "" for k, _ in QUESTIONS})
        row.update({k: texts[k].value for k, _ in OPEN})
        row["observer_improved"] = obs.value or ""
        core.save_feedback(row)
        save.disabled = True
        msg.value = "Gespeichert in mytutor_data/app_feedback.csv. Danke!"

    save.on_click(on_save)
    display(w.VBox(rows))


def chat_text(topic="T1", version=None, model=None, participant=""):
    """Notlösung ohne ipywidgets: Chat mit input(). Leere Eingabe = Session beenden."""
    s = Session(topic, version, model, participant)
    LAST["session"] = s
    print("Aufgabe:", s.messages[0]["text"])
    while True:
        text = input("\nDu (leer = beenden): ").strip()
        if not text:
            print("\nZusammenfassung:", s.end())
            return s
        r = s.send(text)
        print(f"\n[{STAGE.get(r.get('stage'), r.get('stage'))}] Noch offen: {r['n_open']} von {r['n_total']}")
        print("Tutor:", r["reply"])
