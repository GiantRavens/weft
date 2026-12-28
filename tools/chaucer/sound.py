"""How the lines scan and rhyme with the sounds now given, from the lexicon, lex/new*.txt and sound/fix*.txt.

Three checks. A line has ten syllables, or nine when it opens on the stress, and may have a weak eleventh. The words that
rhyme, in couplets or by the scheme that tale.yaml gives a section, agree from the last full vowel on. A word of two or more syllables has its stress on a strong place of the line,
the first foot excepted. What fails is a question to a reader, not an order: Chaucer has short lines, inexact rhymes and
turned feet, and those are declared with `ok LINE reason` and left as they are.
"""
import collections
from pathlib import Path

import sweep
import tale
from tale import me


def rhyme(syllables: list[str]) -> str:
    """The end of a word from its last full vowel on; weak vowels after it are kept."""
    U = [me._UNIT_RE.findall(x.replace("ˈ", "")) for x in syllables]
    k = max((i for i, u in enumerate(U) if any(x in me.VOWEL_UNITS and x != "ə" for x in u)), default=0)
    v = next((i for i, x in enumerate(U[k]) if x in me.VOWEL_UNITS), 0)
    return "".join(U[k][v:] + [x for u in U[k + 1:] for x in u])


def partners(L: list[dict], sections: list[dict]) -> list[tuple[int, int]]:
    """The pairs of lines that should rhyme: the lines two by two, or by the section's own scheme (`rhyme: ABABBCC`), each
    line with the one before it that has its letter. With `linked: true` the letters keep their rhyme from one stanza to
    the next, as in the Envoy to the Clerk's Tale."""
    out, last = [], {}
    ends = [s["first"] for s in sections[1:]] + [L[-1]["n"] + 1]
    for i, (s, end) in enumerate(zip(sections, ends)):
        if not s.get("rhyme"):
            out += [(n, n + 1) for n in range(s["first"], end, 2)]
            continue
        if not (s.get("linked") and i and sections[i - 1]["run"] == s["run"]):
            last = {}
        for n, letter in zip(range(s["first"], end), s["rhyme"]):
            if letter in last:
                out.append((last[letter], n))
            last[letter] = n
    return out


def scan(L: list[dict], marks: dict, sections: list[dict]) -> tuple[dict, dict, dict]:
    """(syllable problems, rhyme problems, stress problems), each by line number."""
    short, unlike, off, tail = {}, {}, {}, {}
    for l in L:
        T = tale.tokens(l, marks)
        count, weak_end = me.scan(T)
        base = count - weak_end
        S = [me.resolve(t.get("n") or t["t"], t, T[j + 1] if j + 1 < len(T) else None)[0] for j, t in enumerate(T)]
        tail[l["n"]] = (rhyme(S[-1]), ".".join(S[-1]))
        if base != 10 and not any(t.get("extra") for t in T):
            short[l["n"]] = f"{base} syllables: " + " ".join(f"{j}:{'.'.join(s)}" for j, s in enumerate(S, 1))
        pos = 1 if base == 10 else 2
        for j, (t, s) in enumerate(zip(T, S), 1):
            n = int(t["m"]) if t.get("m") is not None else len(s)
            at = next((i for i, x in enumerate(s) if x.startswith("ˈ")), None)
            if base in (9, 10) and len(s) > 1 and n == len(s) and at is not None and (pos + at) % 2 and pos + at > 1:
                off.setdefault(l["n"], []).append(f"{j}:{'.'.join(s)} at {pos + at}")
            pos += n
    for n, m in partners(L, sections):
        if tail[n][0] != tail[m][0]:
            unlike[m] = f"{n} {tail[n][1]} / {tail[m][1]}"
    return short, unlike, {n: "; ".join(v) for n, v in off.items()}


if __name__ == "__main__":
    a, cfg = tale.args(__doc__, ("--lines", dict(help="only these lines, as 859-1032")),
                       ("--try", dict(dest="attempt", type=Path, help="a file of marks to read on top of sound/fix*.txt")),
                       ("--all", dict(action="store_true", help="show the lines declared right as well")))
    new, _, problems = sweep.new_entries(a.dir)
    me.lexicon().update({k: v for k, v in new.items() if k not in me.lexicon()})
    marks, ok, bad = tale.fixes(a.dir, a.attempt)
    problems += bad
    L = tale.lines(a.dir)
    unknown = collections.Counter(me.key(w) for l in L for w in tale.words(l["t"]) if me.key(w) not in me.lexicon())
    if unknown:
        problems.append(f"{len(unknown)} spellings are not in the lexicon: {' '.join(list(unknown)[:12])}")
    lo, hi = (int(x) for x in a.lines.split("-")) if a.lines else (L[0]["n"], L[-1]["n"])
    text = {l["n"]: l["t"] for l in L}
    print("\n".join(problems), end="\n" if problems else "")
    declared = len(ok)
    for name, found in zip(("SYLLABLES", "RHYME", "STRESS"), scan(L, marks, cfg["sections"])):
        if name == "RHYME":                    # `ok` may name either line of the pair
            ok = {**ok, **{n: ok[int(v.split()[0])] for n, v in found.items() if int(v.split()[0]) in ok}}
        here = {n: v for n, v in found.items() if lo <= n <= hi}
        shown = {n: v for n, v in here.items() if a.all or n not in ok}
        print(f"\n{name}: {len(here)} lines, {len(here) - sum(n in ok for n in here)} not declared right")
        for n, v in shown.items():
            print(f"{n} {text[int(v.split()[0])] + ' / ' if name == 'RHYME' else ''}{text[n]}\n    {v}{'   ok: ' + ok[n] if n in ok else ''}")
    print(f"\n{len(marks)} words marked; {declared} lines declared right")
