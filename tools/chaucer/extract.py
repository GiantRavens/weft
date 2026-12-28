"""Cut a tale out of its pinned source page into numbered lines, and write lines.json.

The verse is what stands between `start` and `end` in the source. Lines matching `drop` (titles, Latin headings) are left
out, `strip` removes the markup inside a line, and `corrections` puts Skeat's own later readings in place. The numbers in
the margin are checked against the count: a page that lost or doubled a line shows it here.
"""
import json
import re

import tale


def cut(cfg: dict, source: str) -> tuple[list[dict], list[str]]:
    s = ""
    starts, ends = (x if isinstance(x, list) else [x] for x in (cfg["start"], cfg.get("end")))
    for start, end in zip(starts, ends):        # a page may hold the verse in more than one place
        source = source[source.index(start) + len(start):]
        s += (source[:source.index(end)] if end else source) + "\n\n"
    out, problems, para, n = [], [], True, cfg["sections"][0]["first"]
    for raw in s.split("\n"):
        text = re.sub(cfg["strip"], "", raw).strip()
        if not text or re.search(cfg.get("drop") or r"(?!)", raw):
            para = True
            continue
        for m in re.findall(cfg.get("margin") or r"(?!)", raw):
            if int(m) != n:
                problems.append(f"margin number {m} stands on line {n}: {text}")
        out.append({"n": n, "t": text, "para": para or raw.startswith("  ")})
        para, n = False, n + 1
    by = {l["n"]: l for l in out}
    for c in cfg.get("corrections") or []:
        l = by[c["line"]]
        if c["from"] not in l["t"]:
            problems.append(f"correction at {c['line']}: {c['from']!r} is not in {l['t']!r}")
        l["t"] = l["t"].replace(c["from"], c["to"], 1)
    if out and out[-1]["n"] != cfg["last"]:
        problems.append(f"the last line is {out[-1]['n']}, not {cfg['last']}")
    return out, problems


if __name__ == "__main__":
    a, cfg = tale.args(__doc__)
    L, problems = cut(cfg, tale.path(a.dir, cfg["source"]).read_text(encoding="utf-8"))
    (a.dir / "lines.json").write_text("[\n" + ",\n".join(json.dumps(l, ensure_ascii=False) for l in L) + "\n]\n", encoding="utf-8")
    toks = [w for l in L for w in tale.words(l["t"])]
    print(f"{len(L)} lines, {L[0]['n']} to {L[-1]['n']}; {len(toks)} words; {len({tale.me.key(w) for w in toks})} spellings")
    print("characters that are not letters:", " ".join(sorted({c for w in toks for c in w if not c.isalpha()})))
    for s in [s for i, s in enumerate(cfg["sections"]) if not i or s["run"] != cfg["sections"][i - 1]["run"]]:
        l = L[s["first"] - L[0]["n"]]
        print(f"  {s['id']}  {l['n']}  {'' if l['para'] else '(not a new paragraph) '}{s['title']}: {l['t']}")
    print("\n".join(problems) or "OK")
