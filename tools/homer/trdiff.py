"""trdiff.py BOOK SHORT [WORDS] [--scan FILE] [--work W]: where the electronic translation differs from the printed one.

SHORT is `butler` or `lang`. Reads tr/<short>.txt (the electronic text of the book, with any passages already restored) and the
scan text of the printed book: --scan FILE, or the source in the manifest's `sources_extra` whose id has SHORT in it
and ends in `-scan`. Prints every place where one of the two has more than WORDS words that the other lacks (4 unless given;
0 shows single words too, most of them misreadings of the scan). A scan text is read by a machine: before you change
anything, look at the page image."""
import difflib, re
from hlib import *


def bare_words(ws): return [re.sub(r"[^a-z]", "", w.lower()) for w in ws]


def stretch(scan, book):
    """first and last index in the scan of the book's words, found by the first and the last run of four words that match"""
    at = {}
    for i in range(len(scan) - 3): at.setdefault(tuple(scan[i:i + 4]), []).append(i)
    hit = lambda k: at.get(tuple(book[k:k + 4]), [])
    first = [(i, k) for k in range(60) for i in hit(k)]
    last = [(i + len(book) - k, k) for k in range(len(book) - 4, max(0, len(book) - 64), -1) for i in hit(k)]
    # of the pairs about one book apart, the one that holds the most runs of four words of the book: a formula such as
    # "then Odysseus of many counsels" stands in many books, so the distance alone can begin at the wrong one. Every ten
    # words more cost one run, or a formula in the book before or after would stretch the match into it
    pairs = {(a - ka, b) for a, ka in first for b, _ in last if 0.6 * len(book) < b - a < 1.5 * len(book)}
    if not pairs: sys.exit("the book was not found in the scan text")
    runs = {tuple(book[k:k + 4]) for k in range(len(book) - 3)}
    seen = [0]
    for i in range(len(scan) - 3): seen.append(seen[-1] + (tuple(scan[i:i + 4]) in runs))
    held = lambda a, b: seen[min(b, len(seen) - 1)] - seen[max(0, a)]
    a, b = min(pairs, key=lambda p: ((p[1] - p[0]) / 10 - held(*p), p[1] - p[0]))
    return max(0, a), min(len(scan), b)


if __name__ == "__main__":
    scan = None
    if "--scan" in sys.argv:
        i = sys.argv.index("--scan"); scan = pathlib.Path(sys.argv[i + 1]); del sys.argv[i:i + 2]
    work, book, rest = args(1, "butler|lang [WORDS] [--scan FILE]")
    short, least = rest[0], int(rest[1]) if len(rest) > 1 else 4
    if scan is None:
        row = next((s for s in manifest(work).get("sources_extra") or [] if short in s["id"] and s["id"].endswith("-scan")), None)
        if row is None: sys.exit(f"no scan of {short} in the manifest's sources_extra; give one with --scan FILE")
        scan = wdir(work) / row["file"]
    G = (bdir(work, book) / "tr" / f"{short}.txt").read_text().split()
    P = re.sub(r"-\s*\n\s*(?=[a-z])", "", scan.read_text()).split()      # words divided at a line end are joined
    a, b = stretch(bare_words(P), bare_words(G))
    P = P[a:b]
    print(f"electronic text {len(G)} words, print about {len(P)} (with page headings)")
    for op, i, j, k, l in difflib.SequenceMatcher(None, bare_words(P), bare_words(G), autojunk=False).get_opcodes():
        if op != "equal" and max(j - i, l - k) > least:
            print(f"\nafter “{' '.join(P[max(0, i - 6):i])}”\n  print:      {' '.join(P[i:j]) or '-'}\n  electronic: {' '.join(G[k:l]) or '-'}")
