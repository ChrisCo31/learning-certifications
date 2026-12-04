"""Build the two mixed quizzes and inject the data into template.html -> index.html."""
import json, random
from collections import defaultdict
from pathlib import Path

here = Path(__file__).parent
data = json.loads((here / "questions.json").read_text(encoding="utf-8"))

def split(questions, n_quiz=2):
    """Deal each section's questions alternately between quizzes; odd leftovers rotate."""
    by_sec = defaultdict(list)
    for q in questions:
        by_sec[q["section"]].append(q)
    quizzes, extra = [defaultdict(list) for _ in range(n_quiz)], 0
    for sec in data["sections"]:
        qs = by_sec[sec["id"]]
        for i, q in enumerate(qs):
            quizzes[(i + extra) % n_quiz][sec["id"]].append(q["id"])
        extra += len(qs) % n_quiz
    return quizzes

def interleave(pools, rng):
    """Mix themes evenly: draw from the section furthest behind its share, never twice in a row."""
    total = {k: len(v) for k, v in pools.items()}
    pools = {k: rng.sample(v, len(v)) for k, v in pools.items()}
    order, prev = [], None
    while any(pools.values()):
        left = [k for k, v in pools.items() if v]
        cands = [k for k in left if k != prev] or left
        pos = len(order) + 1
        lag = {k: (total[k] - len(pools[k]) + 0.5) / total[k] - pos / sum(total.values()) for k in cands}
        best = min(lag.values())
        prev = rng.choice([k for k in cands if abs(lag[k] - best) < 1e-9])
        order.append(pools[prev].pop())
    return order

rng = random.Random(2026)
data["quizzes"] = [{"id": f"Q{i+1}", "name": f"Quiz {i+1}", "ids": interleave(p, rng)}
                   for i, p in enumerate(split(data["questions"]))]
for qz in data["quizzes"]:
    print(qz["name"], len(qz["ids"]), qz["ids"][:10])

blob = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
for tpl, out in [("template.html", "index.html"), ("template_noir.html", "index_noir.html")]:
    html = (here / tpl).read_text(encoding="utf-8").replace("/*__DATA__*/null", blob)
    (here / out).write_text(html, encoding="utf-8")
    print(out, len(html), "bytes")
