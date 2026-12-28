"""Write the work's files into texts/<work>/ from the working folder: edition.yaml, and in curated/, notes/ and sense/ one
file each. The comment at the top of each file is yours: head/edition.txt, head/curated.txt, head/notes.txt and
head/sense.txt are copied as they stand. The manifest, the About text and the image are not made here."""
import json

import align
import tale

q = lambda s: json.dumps(s, ensure_ascii=False)

if __name__ == "__main__":
    a, cfg = tale.args(__doc__)
    L = tale.lines(a.dir)
    A, p1 = tale.annotations(a.dir)
    N, p2 = tale.notes(a.dir)
    marks, _, p3 = tale.fixes(a.dir)
    S, p4 = align.spans(a.dir, cfg)
    empty = [k for k, t in A.items() if not (t["gloss"] and t["lemma"] and t["morph"])]
    if problems := p1 + p2 + p3 + p4 + ([f"no annotation: {empty[:10]}"] if empty else []):
        raise SystemExit("\n".join(problems[:40]) + f"\n{len(problems)} problems; nothing written")
    work, head = tale.REPO / "texts" / cfg["work"], lambda n: (a.dir / "head" / f"{n}.txt").read_text(encoding="utf-8").rstrip("\n") + "\n"
    ident = lambda n: f"{cfg['prefix']}.{tale.section_of(cfg, n)}.{tale.number(cfg, n)}"
    ed, cur = [], []
    for l in L:
        if any(s["first"] == l["n"] for s in cfg["sections"]):
            s = next(s for s in cfg["sections"] if s["first"] == l["n"])
            ed += [f"  - id: {q(s['id'])}", f"    title: {q(s['title'])}", f"    first: {tale.number(cfg, s['first'])}", "    lines:"]
        T = tale.tokens(l, marks)
        ed.append("      - tokens: [" + ", ".join("{" + ", ".join(f"{k}: {q(v)}" for k, v in t.items()) + "}" for t in T) + "]")
        for j, t in enumerate(T, 1):
            x = A[f"{l['n']}.{j}"]
            cur.append(f"    {ident(l['n'])}.{j}: {{lemma: {q(x['lemma'])}, morph: {q(tale.ud(x['morph']))}, gloss: {q(x['gloss'])}}}   # {t['t']}")
    top = ['joiner: " "', f"verify_in: {cfg['source'].split(cfg['work'] + '/')[-1]}", f"verify_strip: {q(cfg['strip'])}"]
    if cfg.get("corrections"):
        top += ["verify_corrections:", *(f"  - {{ocr: {q(c['from'])}, print: {q(c['to'])}}}" for c in cfg["corrections"])]
    top += [f"metre: {{name: pentameter, rhyme: {q(cfg['rhyme']) if cfg.get('rhyme') else 'couplet'}}}", "sections:"]
    (work / "edition.yaml").write_text(head("edition") + "\n".join(top + ed) + "\n", encoding="utf-8")
    for sub in ("curated", "notes", "sense"):
        (work / sub).mkdir(exist_ok=True)
    (work / "curated" / f"{cfg['file']}.yaml").write_text(head("curated") + "\n".join(cur) + "\n", encoding="utf-8")
    out, seen = [], {}
    for (n, j), x in N:
        i = ident(n) + (f".{j}" if j else "")
        seen[i] = seen.get(i, 0) + 1
        out += [f"- id: n.{i}" + (f".{chr(96 + seen[i])}" if seen[i] > 1 else ""), f"  attach: {i}", "  kind: editorial", "  status: draft"]
        out += ([f"  leans_on: {q(x['source'])}"] if x["source"] else []) + [f"  text: {q(x['text'])}"]
    (work / "notes" / f"{cfg['file']}.yaml").write_text(head("notes") + "\n".join(out) + "\n", encoding="utf-8")
    out = [f"- lines: [{ident(x)}, {ident(y)}]\n  text: {q(e)}" for x, y, e in S if e]
    (work / "sense" / f"{cfg['translation']['id']}.yaml").write_text(head("sense") + "spans:\n" + "\n".join(out) + "\n", encoding="utf-8")
    print(f"{len(L)} lines, {len(cur)} words, {len(N)} notes, {len(out)} spans of translation, {len(marks)} words with a sound mark")
