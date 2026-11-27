#!/usr/bin/env python3
"""TechScreen Flashcards: technical interview Q&A for QA and data roles.

  python src/build.py --html                 # out/deck.html (flip cards, topic filter, self-score)
  python src/build.py --anki                 # out/anki.tsv for Anki import
  python src/build.py --svg sql-01           # out/card-sql-01-front.svg and -back.svg
  python src/build.py --mock 5 --seed 7      # a random mock interview sheet in out/mock.md
"""
import argparse, json, os, random
import html, textwrap
FONT = "Segoe UI, Helvetica, Arial, sans-serif"

def esc(s):
    return html.escape(str(s), quote=True)

def wrap(s, width):
    return textwrap.wrap(str(s), width=width, break_long_words=False) or [""]

def text(x, y, s, size=32, fill="#fff", weight=400, width=None, lh=1.3, anchor="start"):
    """Draw text; wrap to `width` characters if given. Returns (svg, next_y)."""
    lines = wrap(s, width) if width else [str(s)]
    out = []
    for i, ln in enumerate(lines):
        out.append(f'<text x="{x}" y="{round(y + i * size * lh)}" font-family="{FONT}" font-size="{size}" '
                   f'font-weight="{weight}" fill="{fill}" text-anchor="{anchor}">{esc(ln)}</text>')
    return "".join(out), round(y + len(lines) * size * lh)

def fit_width(s, px, size, factor=0.55):
    """Characters per line that fit in `px` pixels at `size` font size."""
    return max(8, int(px / (size * factor)))


COL = {"SQL": "#4cc9f0", "QA": "#f5b942", "Data": "#2ecc9a"}


def load(path="data/questions.json"):
    qs = json.load(open(path, encoding="utf-8"))
    ids = [q["id"] for q in qs]
    assert len(ids) == len(set(ids)), "duplicate ids"
    for q in qs:
        for k in ("id", "topic", "level", "question", "answer", "follow_up", "red_flag"):
            assert q.get(k), f"{q.get('id')} is missing {k}"
    return qs


def card_svg(q, side):
    W, H = 1080, 1350
    c = COL.get(q["topic"], "#4cc9f0")
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">',
         f'<rect width="{W}" height="{H}" fill="#0f1220"/><rect x="40" y="40" width="1000" height="1270" rx="36" fill="#171b30" stroke="{c}" stroke-width="4"/>',
         f'<rect x="80" y="90" width="{60 + 18 * len(q["topic"])}" height="52" rx="26" fill="{c}"/>']
    t, _ = text(104, 127, f'{q["topic"]}', 28, "#0f1220", 700)
    o.append(t)
    t, _ = text(W - 80, 127, f'{q["level"].upper()}  |  {side.upper()}', 26, "#8f98c4", 600, anchor="end")
    o.append(t)
    if side == "front":
        t, y = text(80, 330, q["question"], 62, "#ffffff", 700, fit_width(q["question"], 900, 62, 0.52), 1.25)
        o.append(t)
        t, _ = text(80, H - 120, "Answer out loud first, then flip.", 30, "#8f98c4")
        o.append(t)
    else:
        t, y = text(80, 230, "Answer", 34, c, 700)
        o.append(t)
        t, y = text(80, y + 10, q["answer"], 36, "#ffffff", 400, fit_width(q["answer"], 900, 36, 0.52), 1.35)
        o.append(t)
        t, y = text(80, y + 50, "Likely follow-up", 30, c, 700)
        o.append(t)
        t, y = text(80, y + 6, q["follow_up"], 32, "#dfe5ff", 400, fit_width(q["follow_up"], 900, 32, 0.52), 1.3)
        o.append(t)
        t, y = text(80, y + 50, "Red flag", 30, "#ff6b6b", 700)
        o.append(t)
        t, y = text(80, y + 6, q["red_flag"], 30, "#dfe5ff", 400, fit_width(q["red_flag"], 900, 30, 0.52), 1.3)
        o.append(t)
    t, _ = text(80, H - 70, f'TechScreen Flashcards by Khaled Dawod  |  {q["id"]}', 24, "#6f78a8")
    o.append(t)
    o.append("</svg>")
    return "".join(o)


def deck_html(qs):
    data = json.dumps(qs, ensure_ascii=False, indent=1).replace("</", "<\\/")
    return f'''<!doctype html>
<html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>TechScreen Flashcards</title>
<style>
body{{margin:0;background:#0f1220;color:#e8ebff;font-family:{FONT};display:flex;flex-direction:column;align-items:center;padding:24px}}
.bar button{{background:#171b30;color:#e8ebff;border:1px solid #2c3260;border-radius:99px;padding:8px 16px;margin:4px;cursor:pointer}}
.bar button.on{{background:#4cc9f0;color:#0f1220;font-weight:700}}
.card{{width:min(680px,92vw);min-height:360px;background:#171b30;border:2px solid #4cc9f0;border-radius:24px;padding:28px;margin:20px;cursor:pointer;box-sizing:border-box}}
.tag{{font-size:13px;color:#8f98c4;letter-spacing:.08em}}.q{{font-size:28px;font-weight:700;margin:16px 0}}
.a{{font-size:18px;line-height:1.5}}.h{{color:#4cc9f0;font-weight:700;margin-top:16px}}.r{{color:#ff6b6b;font-weight:700;margin-top:16px}}
.row button{{margin:6px;padding:10px 20px;border-radius:12px;border:0;font-weight:700;cursor:pointer}}
</style>
<h1>TechScreen Flashcards</h1>
<div class="bar" id="bar"></div>
<div class="card" id="card" onclick="flip()"></div>
<div class="row"><button onclick="mark(1)" style="background:#2ecc9a">I knew it</button><button onclick="mark(0)" style="background:#ff6b6b">Review again</button><button onclick="step(1)">Next</button></div>
<p id="stat"></p>
<script>
const ALL={data};
let topic="All",i=0,open=false;
const score=JSON.parse(localStorage.getItem("tsf")||"{{}}");
const list=()=>ALL.filter(q=>topic==="All"||q.topic===topic);
function bar(){{document.getElementById("bar").innerHTML=["All","SQL","QA","Data"].map(t=>`<button class="${{t===topic?"on":""}}" onclick="setT('${{t}}')">${{t}}</button>`).join("")}}
function setT(t){{topic=t;i=0;open=false;bar();draw()}}
function flip(){{open=!open;draw()}}
function step(d){{i=(i+d+list().length)%list().length;open=false;draw()}}
function mark(v){{score[list()[i].id]=v;localStorage.setItem("tsf",JSON.stringify(score));step(1)}}
function draw(){{const q=list()[i];
let h=`<div class="tag">${{q.topic}} | ${{q.level}} | ${{q.id}}</div><div class="q">${{q.question}}</div>`;
if(open)h+=`<div class="a">${{q.answer}}</div><div class="h">Likely follow-up</div><div class="a">${{q.follow_up}}</div><div class="r">Red flag</div><div class="a">${{q.red_flag}}</div>`;
else h+=`<div class="tag">Tap to show the answer</div>`;
document.getElementById("card").innerHTML=h;
const k=Object.values(score).filter(x=>x===1).length;
document.getElementById("stat").textContent=`Card ${{i+1}} of ${{list().length}}. Known: ${{k}} of ${{ALL.length}} (saved in this browser).`}}
bar();draw();
</script></html>
'''


def anki(qs):
    rows = []
    for q in qs:
        back = f'{q["answer"]}<br><br><b>Follow-up:</b> {q["follow_up"]}<br><b>Red flag:</b> {q["red_flag"]}'
        rows.append("\t".join([q["question"].replace("\t", " "), back.replace("\t", " "), f'{q["topic"]} {q["level"]}']))
    return "\n".join(rows) + "\n"


def mock(qs, n, seed):
    rnd = random.Random(seed)
    pick = rnd.sample(qs, min(n, len(qs)))
    out = [f"# Mock interview ({len(pick)} questions, seed {seed})", ""]
    for k, q in enumerate(pick, 1):
        out += [f"{k}. [{q['topic']} / {q['level']}] {q['question']}", f"   Follow-up: {q['follow_up']}", ""]
    out += ["Answers: run with --html and open the deck.", ""]
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default="data/questions.json")
    ap.add_argument("--out", default="out")
    ap.add_argument("--html", action="store_true")
    ap.add_argument("--anki", action="store_true")
    ap.add_argument("--svg")
    ap.add_argument("--mock", type=int)
    ap.add_argument("--seed", type=int, default=1)
    a = ap.parse_args()
    qs = load(a.data)
    os.makedirs(a.out, exist_ok=True)
    w = lambda n, s: (open(os.path.join(a.out, n), "w", encoding="utf-8").write(s), print("wrote", os.path.join(a.out, n)))
    if a.html:
        w("deck.html", deck_html(qs))
    if a.anki:
        w("anki.tsv", anki(qs))
    if a.svg:
        q = next(x for x in qs if x["id"] == a.svg)
        w(f"card-{q['id']}-front.svg", card_svg(q, "front"))
        w(f"card-{q['id']}-back.svg", card_svg(q, "back"))
    if a.mock:
        w("mock.md", mock(qs, a.mock, a.seed))
    if not (a.html or a.anki or a.svg or a.mock):
        ap.print_help()


if __name__ == "__main__":
    main()
