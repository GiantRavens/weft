"""Cut the prose translation into numbered pieces, and check the alignment files that set the pieces under the lines.

Without --check: writes english.txt (E1, E2, ... one clause or sentence each) and english.json.
With --check: reads align/*.txt, whose rows say which pieces render which lines:

    859-862 = E1
    863-869 = E2-E3
    1500 = none          the translation leaves this line out

A sentence that jumps over lines the translators left out can be cut in two: name the words where the new piece begins under
`cut` in tale.yaml.

Every line must be covered once and in order, and every piece used once and in order.
"""
import json
import re

import tale


def pieces(cfg: dict, d) -> list[str]:
    t = cfg["translation"]
    s = tale.path(d, t["file"]).read_text(encoding="utf-8")
    s = s[s.index(t["start"]) + len(t["start"]):]
    s = s[:s.index(t["end"])]
    s = re.sub(t.get("strip") or r"_|\[Illustration[^\]]*\]", "", s)
    out = []
    for para in re.split(r"\n\s*\n", s):
        para = re.sub(r"\s+", " ", para).strip()
        for c in t.get("cut") or []:
            para = para.replace(c, "\x00" + c)
        for x in re.findall(r"[^\x00]+?(?:[.!?;:][”’)]*(?=\s)|--(?=\S)|(?=\x00)|$)", para):
            if not (x := x.strip()):
                continue
            if out and re.search(r"\b(?:St|Sir|etc)\.$", out[-1]) and para.find(x):
                out[-1] += " " + x
            else:
                out.append(x)
    return out


def spans(d, cfg: dict):
    """([(first line, last line, English or None)], problems)"""
    E = json.loads((d / "english.json").read_text(encoding="utf-8"))
    L = tale.lines(d)
    skip = {i for i, x in enumerate(E, 1) if re.search(cfg["translation"].get("rubric") or r"(?!)", x)}   # headings, not verse
    step = lambda u: step(u + 1) if u + 1 in skip else u + 1
    out, problems, line, unit = [], [], L[0]["n"] - 1, 0
    for f in sorted((d / "align").glob("*.txt")):
        for k, ln in tale.rows(f):
            m = re.fullmatch(r"(\d+)(?:-(\d+))?\s*=\s*(?:E(\d+)(?:-E(\d+))?|none)", ln)
            at = f"align/{f.name}:{k}: {ln}"
            if not m:
                problems.append(f"{at}: unreadable")
                continue
            a, b = int(m[1]), int(m[2] or m[1])
            if a != line + 1 or b < a:
                problems.append(f"{at}: line {line + 1} should come next")
            line = b
            if m[3]:
                x, y = int(m[3]), int(m[4] or m[3])
                if x != step(unit) or y < x or y > len(E):
                    problems.append(f"{at}: E{step(unit)} should come next")
                unit = y
            run = lambda n: [s["run"] for s in cfg["sections"] if s["first"] <= n][-1]      # a sentence may run on into the next stanza
            if run(a) != run(b):
                problems.append(f"{at}: runs over the end of a section")
            out.append((a, b, " ".join(E[i - 1] for i in range(x, y + 1) if i not in skip) if m[3] else None))
    if line != L[-1]["n"] or unit != len(E):
        problems.append(f"the alignment ends at line {line} of {L[-1]['n']} and at E{unit} of E{len(E)}")
    return out, problems


if __name__ == "__main__":
    a, cfg = tale.args(__doc__, ("--check", dict(action="store_true")))
    if a.check:
        S, problems = spans(a.dir, cfg)
        long = [f"{x}-{y}" for x, y, _ in S if y - x > 7]
        print("\n".join(problems[:40]) or "OK")
        print(f"{len(S)} spans; {sum(1 for s in S if s[2] is None)} with no English; over eight lines long: {' '.join(long) or 'none'}")
    else:
        E = pieces(cfg, a.dir)
        (a.dir / "english.json").write_text(json.dumps(E, ensure_ascii=False, indent=0) + "\n", encoding="utf-8")
        (a.dir / "english.txt").write_text("".join(f"E{i} {x}\n" for i, x in enumerate(E, 1)), encoding="utf-8")
        print(f"{len(E)} pieces, {sum(len(x.split()) for x in E)} words; first: {E[0][:80]!r}; last: {E[-1][:80]!r}")
