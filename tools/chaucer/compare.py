"""Compare the lines with other transcriptions of the same edition, and list every line where they differ.

`compare` in tale.yaml names the other texts (a proofread one, the text layer of a scan). Each line is looked for in order
in the other text, by its letters. What a difference means is settled on an image of the printed page, never by counting
votes: two transcriptions can share a slip.
"""
import difflib
import re

import tale

NOISE = re.compile(r"[^a-zëæœ,.;:!?'()\-]")


def norm(s: str) -> str:
    s = re.sub(r"\[\d+:[^\]]*\]|_|\s+\(?\d+[\dl]*\)?\W*$", "", s.strip()).replace("’", "'").replace("‘", "'")
    s = s.replace("--", "—").replace("&c.", "etc.")
    return NOISE.sub("", s.lower())


def letters(s: str) -> str:
    """The letters alone, for the text layer of a scan: no stops, no margin number, and the letters that a scan reads for
    one another (i, l, j and I; ë and e) taken as one."""
    s = re.sub(r"\s{2,}\(?[\dliIo^.'O]{1,5}\)?\s*$|\s+\([^()\s]{1,5}\)?\s*$", "", s.strip())
    return re.sub(r"[^a-zæœ]", "", norm(s).replace("ë", "e")).replace("j", "i").replace("l", "i")


def division(s: str) -> str:
    """The words with the spaces kept, hyphens and stops aside: "convey en" and "conveyen" are the same letters."""
    return " ".join(w for w in (NOISE.sub("", x).strip(",.;:!?'()-") for x in re.sub(r"\[\d+:[^\]]*\]|_|\s+\(?\d+[\dl]*\)?\W*$", "", s.strip().replace("’", "'").replace("--", " ")).lower().replace("-", " ").split()) if w)


def other_lines(text: str, first: str, last: str) -> list[str]:
    """The rows of the other text from the one that looks most like the tale's first line to the most like its last."""
    raw = [r for r in text.split("\n") if r.strip()]
    near = lambda want, rows: max(range(len(rows)), key=lambda i: difflib.SequenceMatcher(None, norm(want), norm(rows[i])).ratio())
    want = norm(first)[:12]
    starts = [i for i, r in enumerate(raw) if norm(r).startswith(want[:6])] or list(range(len(raw)))
    a = starts[near(first, [raw[i] for i in starts])]
    ends = [i for i in range(a, len(raw)) if norm(raw[i])[:6] == norm(last)[:6]] or list(range(a, len(raw)))
    return raw[a:ends[near(last, [raw[i] for i in ends])] + 1]


def match(L: list[dict], other: list[str], window: int = 40) -> list[tuple[dict, str | None]]:
    out, at = [], 0
    for l in L:
        want = norm(l["t"])
        best, score = None, 0.0
        for i in range(at, min(at + window, len(other))):
            r = 1.0 if norm(other[i]) == want else difflib.SequenceMatcher(None, want, norm(other[i])).ratio()
            if r > score:
                best, score = i, r
            if r == 1.0:
                break
        if best is None or score < 0.6:
            out.append((l, None))
        else:
            out.append((l, other[best]))
            at = best + 1
    return out


if __name__ == "__main__":
    a, cfg = tale.args(__doc__, ("--letters", dict(action="store_true", help="ignore punctuation, for the text layer of a scan")))
    L = tale.lines(a.dir)
    marks = [f"{l['n']} {w}" for l in L for w in l["t"].split() if re.search(r"[A-Za-zë][^A-Za-zëéèæœ-]+[A-Za-zë]", w)]
    print("== words with a mark inside them, to be looked at on the page:", *(marks or ["none"]), sep="\n")
    jays = [f"{l['n']} {w}" for l in L for w in l["t"].split() if "j" in w.lower()]
    print("== words with a j: Skeat prints I, and --letters takes the two as one, so each is a slip of the transcription:", *(jays or ["none"]), sep="\n")
    for c in cfg["compare"]:
        rows = match(L, other_lines(tale.path(a.dir, c["file"]).read_text(encoding="utf-8", errors="replace"), L[0]["t"], L[-1]["t"]))
        same = letters if a.letters or c.get("letters") else norm
        diff = [(l, o) for l, o in rows if o is None or same(o) != same(l["t"])]
        if same is norm:
            cut = [(l, o) for l, o in rows if o and norm(o) == norm(l["t"]) and division(o) != division(l["t"])]
            print("== lines with the same letters and other spaces:", *([f"{l['n']}\n   {l['t']}\n   {o.strip()}" for l, o in cut] or ["none"]), sep="\n")
        print(f"== {c['name']}: {len(diff)} of {len(L)} lines differ")
        for l, o in diff:
            print(f"{l['n']}\n   {l['t']}\n   {(o or '(not found)').strip()}")
