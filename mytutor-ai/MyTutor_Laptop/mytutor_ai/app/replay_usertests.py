"""Vergleich V8 vs. V9 mit den echten Antworten der Nutzertests (Schritt 5, zweite Runde).

Jede Antwort der 6 Testpersonen wird mit beiden Versionen neu diagnostiziert – mit demselben Cluster-Modell
und denselben Fragen. Gemessen wird, wie oft der Tutor "Das ist richtig." / "Teilweise richtig." /
"Das ist noch nicht richtig." sagen würde. Keine neue Antwort des Tutors, nur die Diagnose.

Start (im Ordner mytutor_ai):   python app/replay_usertests.py
Ergebnis: mytutor_data/replay_v8_v9.csv und eine Zusammenfassung im Terminal.
"""
import csv
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import mytutor_core as core  # noqa: E402

MODEL = sys.argv[1] if len(sys.argv) > 1 else "qwen3.8-flash-next"
RUNS = int(sys.argv[2]) if len(sys.argv) > 2 else 2
SRC = core.DATA / "app_sessions.csv"
OUT = core.DATA / "replay_v8_v9.csv"


def verdict(n_total, n_open, case_type=""):
    if (n_total and n_open == 0) or case_type == "complete":
        return "richtig"
    if n_total and n_open < n_total:
        return "teilweise"
    return "nicht richtig"


rows = [r for r in csv.DictReader(SRC.open(encoding="utf-8"))
        if r["participant"].startswith("P") and r["version"] == "V8" and "#" not in r["topic_id"]]
turns = []                                # (participant, phase, base topic, check question, answers, history)
by_p = {}
for r in rows:
    by_p.setdefault(r["participant"], []).append(r)
for p, rs in by_p.items():
    main_ans, main_hist, check_q, chk_ans, chk_hist = [], [], None, [], []
    for r in rs:
        base = core.base_topic(r["topic_id"])
        if "~" not in r["topic_id"]:
            main_ans.append(r["student_text"])
            turns.append((p, "Frage", base, None, list(main_ans), list(main_hist), r))
            main_hist += [f"Studentin: {r['student_text']}", f"Tutor ({r['stage']}): {r['tutor_reply']}"]
            if r["stage"] in ("CHECK", "SOLUTION"):
                check_q, chk_ans, chk_hist = r["tutor_reply"], [], []
        elif check_q:
            chk_ans.append(r["student_text"])
            turns.append((p, "Kontrollfrage", base, check_q, list(chk_ans), list(chk_hist), r))
            chk_hist += [f"Studentin: {r['student_text']}", f"Tutor ({r['stage']}): {r['tutor_reply']}"]

print(f"{len(turns)} Antworten von {len(by_p)} Testpersonen, Modell {MODEL}, {RUNS} Durchläufe pro Version")
out = []
for p, phase, base, cq, answers, hist, r in turns:
    core.prepare_topic(base, MODEL)
    orig = verdict(int(r["total_points"] or 0), int(r["open_points"] or 0))
    for version in ("V8", "V9"):
        core.set_grading("teacher", version)
        topic = core.check_points_for(base, cq, version, MODEL) if cq else base
        for run in range(1, RUNS + 1):
            d = core.diagnose_only(topic, answers, hist, version, MODEL)
            v = verdict(d["n_total"], d["n_open"], d["case_type"])
            out.append({"participant": p, "phase": phase, "topic": base, "turn": r["turn"], "version": version,
                        "run": run, "n_open": d["n_open"], "n_total": d["n_total"], "verdict": v,
                        "verdict_in_test": orig, "student_text": answers[-1]})
            print(f"{p} {phase:13} Runde {r['turn']} {version} #{run}: {v:13} ({d['n_open']}/{d['n_total']} offen)"
                  f"   im Test: {orig}")

with OUT.open("w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(out[0].keys()))
    w.writeheader()
    w.writerows(out)

print("\nZusammenfassung (Anteil der Urteile):")
for version in ("V8", "V9"):
    for phase in ("Frage", "Kontrollfrage"):
        c = Counter(o["verdict"] for o in out if o["version"] == version and o["phase"] == phase)
        n = sum(c.values()) or 1
        print(f"  {version} {phase:13}: richtig {c['richtig']/n:.0%} · teilweise {c['teilweise']/n:.0%} · "
              f"nicht richtig {c['nicht richtig']/n:.0%}  (n={n})")
    op = [o["n_open"] for o in out if o["version"] == version]
    print(f"  {version} offene Punkte im Schnitt: {sum(op)/len(op):.2f}")
print(f"\nGespeichert: {OUT}")
