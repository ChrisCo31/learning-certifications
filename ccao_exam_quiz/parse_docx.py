"""Parse the CCAO-F practice question set (pandoc plain text) into JSON."""
import json, re, subprocess, sys

def blocks(text):
    out, cur = [], []
    for line in text.splitlines():
        if line.strip():
            cur.append(line.strip())
        elif cur:
            out.append(" ".join(cur)); cur = []
    if cur:
        out.append(" ".join(cur))
    return out

def main(docx, dest):
    txt = subprocess.run(["pandoc", docx, "-t", "plain", "--wrap=none"],
                         capture_output=True, text=True, check=True).stdout
    bl = blocks(txt)
    key_i = next(i for i, b in enumerate(bl) if b.startswith("Answer Key"))
    sections, qs, section = [], {}, None
    q = None
    start = next(i for i, b in enumerate(bl) if re.match(r"Domain 1:", b))
    for b in bl[start:key_i]:
        m = re.match(r"(Domain (\d+)): (.+?) \((\d+)%\)$", b)
        mb = re.match(r"(Bonus \d+) — (.+)$", b)
        mq = re.match(r"Question (\S+) · (.+?) · select (\w+)", b)
        if m:
            section = {"id": f"D{m[2]}", "name": m[3], "label": m[1], "weight": int(m[4])}
            sections.append(section)
        elif mb:
            section = {"id": mb[1].replace(" ", ""), "name": mb[2], "label": mb[1], "weight": None}
            sections.append(section)
        elif mq:
            q = {"id": mq[1], "section": section["id"], "type": mq[2],
                 "select": {"ONE": 1, "TWO": 2, "THREE": 3}[mq[3]],
                 "stem": [], "options": []}
            qs[q["id"]] = q
        elif re.match(r"[A-F]\. ", b):
            q["options"].append({"k": b[0], "t": b[3:].strip()})
        elif re.match(r"\d+\. ", b):
            q["stem"].append({"li": b.split(". ", 1)[1], "n": int(b.split(".")[0])})
        else:
            q["stem"].append({"p": b})
    cur = None
    for b in bl[key_i + 1:]:
        mk = re.match(r"(\S+) — Correct : (.+)$", b)
        if mk:
            cur = qs[mk[1]]
            cur["answer"] = [x.strip() for x in mk[2].split(",")]
            cur["why"], cur["wrong"] = [], []
        elif cur is None or re.match(r"(Domain \d+:|Bonus \d+ —)", b):
            continue
        elif b.startswith("- "):
            cur["wrong"].append(b[1:].strip())
        else:
            cur["why"].append(b)
    for q in qs.values():
        assert "answer" in q and len(q["answer"]) == q["select"], q["id"]
        assert len(q["options"]) >= 4, q["id"]
    json.dump({"sections": sections, "questions": list(qs.values())}, open(dest, "w"),
              ensure_ascii=False, indent=1)
    print(len(qs), "questions,", len(sections), "sections")

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
