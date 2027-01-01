"""EPUB editions of the finished major works (`weft epub`).

A work earns an EPUB when its manifest says the whole work is done (extent: whole) and it is listed in SPEC below
(the major works: not inscriptions or short pieces). Each book carries a cover, the interlinear text divided as the
edition divides it, a contents list and an About page. A collection gathers finished works into one volume.

The build is incremental. index.json in the output folder records two fingerprints per book. `build_fp` covers the
content, the cover art and this file: the book is rewritten only when it changes. `fp` covers only what a reader
sees of the text (words, sound, gloss, translation, notes): the version printed in the book and on the page changes
only when it does. `--seed URL` fetches the published index and books first, so a deploy that starts from an empty
folder keeps the versions already in readers' hands.

The books are build output and are never committed. Cover art and its credits are in art/epub/; works without their
own entry in art/epub/credits.json are credited from art/works/credits.yaml. A new work whose title uses Chinese
or Japanese characters not yet in art/epub/NotoSerifTC-cover-subset.otf (Noto Serif CJK TC, SIL OFL 1.1) fails its cover with
the missing characters named."""
from __future__ import annotations
import colorsys, datetime, hashlib, html, io, json, re, urllib.request, uuid, zipfile
from pathlib import Path

import yaml

from . import __version__
from .build import PHON, assemble, pages_of

SITE = "https://weftlibrary.org/"
REPO = Path(__file__).resolve().parents[2]
ART = REPO / "art" / "epub"
TEXTS = REPO / "texts"          # public works only: this module never reads private/
W, H = 1600, 2560
ART_H, SEAM = 1480, 44
CREAM = (243, 236, 220)
LICENSE_URLS = {"CC BY 2.5": "https://creativecommons.org/licenses/by/2.5/",
                "CC BY 3.0": "https://creativecommons.org/licenses/by/3.0/",
                "CC BY-SA 2.5": "https://creativecommons.org/licenses/by-sa/2.5/",
                "CC BY 2.0": "https://creativecommons.org/licenses/by/2.0/",
                "CC BY-SA 4.0": "https://creativecommons.org/licenses/by-sa/4.0/",
                "CC0": "https://creativecommons.org/publicdomain/zero/1.0/"}

S = lambda *ws: [tuple(w.split("|")) for w in ws]

SPEC = {
    "marcus-meditations": dict(crop=(0.12, 0.10, 0.88, 0.56), focus=(0.5, 0.45), title=S("Τὰ|the-things", "εἰς|to", "ἑαυτόν|himself"), author="MARCUS AURELIUS", extent="All twelve books"),
    "snorri-gylfaginning": dict(title=S("Gylfaginning|the-beguiling-of-Gylfi"), author="SNORRI STURLUSON", extent="All 54 chapters"),
    "homer-iliad": dict(focus=(0.5, 0.78), title=S("Ἰλιάς|the-poem-of-Ilion"), author="HOMER", extent="All 24 books"),
    "homer-odyssey": dict(title=S("Ὀδύσσεια|the-poem-of-Odysseus"), author="HOMER", extent="All 24 books"),
    "beowulf": dict(title=S("Bēowulf|Beowulf"), author="ANONYMOUS  ·  OLD ENGLISH", extent="The whole poem"),
    "ragnars-saga": dict(title=S("Ragnars|Ragnar's", "saga|saga", "loðbrókar|of-hairy-breeches"), author="ANONYMOUS  ·  ICELAND, 13TH CENTURY", extent="All 20 chapters"),
    "sunzi-art-of-war": dict(crop=(0.0, 0.18, 1.0, 0.92), title=S("孫|Sun", "子|master", "兵|war", "法|method"), author="SUNZI", extent="All 13 chapters"),
    "daodejing": dict(title=S("道|way", "德|virtue", "經|classic"), author="LAOZI", extent="All 81 chapters"),
    "epictetus-enchiridion": dict(title=S("Ἐγχειρίδιον|handbook"), author="EPICTETUS", extent="All 53 chapters"),
    "yijing": dict(crop=(0.08, 0.04, 0.92, 0.80), focus=(0.5, 0.35), title=S("易|change", "經|classic"), author="ANONYMOUS  ·  ZHOU CHINA", extent="All 64 hexagrams"),
    "edda-havamal": dict(crop=(0.02, 0.02, 0.98, 0.98), title=S("Hávamál|the-High-One's-sayings"), author="POETIC EDDA", extent="All 164 stanzas"),
    "ragnarssona-thattr": dict(title=S("Þáttr|tale", "af|of", "Ragnars|Ragnar's", "sonum|sons"), author="ANONYMOUS  ·  ICELAND, ABOUT 1300", extent="All 5 chapters"),
    "gouges-droits-de-la-femme": dict(crop=(0.12, 0.04, 0.92, 0.70), focus=(0.5, 0.4), title=S("Droits|rights", "de|of", "la|the", "femme|woman"), author="OLYMPE DE GOUGES", extent="The whole Declaration"),
    "res-gestae-augusti": dict(crop=(0.0, 0.04, 1.0, 0.62), focus=(0.55, 0.35), title=S("Rēs|things", "Gestae|done", "Dīvī|of-the-divine", "Augustī|Augustus"), author="AUGUSTUS", extent="All 35 chapters"),
    "luther-95-theses": dict(crop=(0.0, 0.0, 1.0, 0.75), focus=(0.5, 0.42), title=S("Disputatio|disputation", "pro|for", "declaratione|the-declaring", "virtutis|of-the-power", "indulgentiarum|of-indulgences"), author="MARTIN LUTHER", extent="All 95 theses"),
    "edda-voluspa": dict(crop=(0.04, 0.10, 0.98, 0.80), focus=(0.45, 0.5), title=S("Völuspá|the-seeress's-prophecy"), author="POETIC EDDA", extent="All 66 stanzas"),
    "edda-lokasenna": dict(title=S("Lokasenna|Loki's-flyting"), author="POETIC EDDA", extent="All 65 stanzas"),
    "edda-fafnismal": dict(crop=(0.0, 0.0, 0.62, 0.70), focus=(0.5, 0.5), title=S("Fáfnismál|Fafnir's-sayings"), author="POETIC EDDA", extent="All 44 stanzas"),
    "inter-caetera-1493": dict(crop=(0.02, 0.03, 0.98, 0.97), focus=(0.4, 0.62), title=S("Inter|among", "caetera|other-things"), author="POPE ALEXANDER VI", extent="The whole bull"),
    "edda-vafthrudnismal": dict(crop=(0.12, 0.10, 0.88, 0.80), focus=(0.5, 0.4), title=S("Vafþrúðnismál|Vafthrudnir's-sayings"), author="POETIC EDDA", extent="All 55 stanzas"),
    "edda-grimnismal": dict(crop=(0.06, 0.06, 0.94, 0.80), focus=(0.5, 0.45), title=S("Grímnismál|Grimnir's-sayings"), author="POETIC EDDA", extent="All 54 stanzas"),
    "hyakunin-isshu": dict(crop=(0.02, 0.03, 0.98, 0.97), focus=(0.40, 0.5), title=S("百|hundred", "人|poets", "一|one", "首|poem-each"),
        sound={"百": "hyaku", "人": "nin", "一": "is", "首": "shu"},      # a title in kanji has no kana to compute the sound from
        author="FUJIWARA NO TEIKA, COMPILER", extent="All 100 poems"),
    "machiavelli-prince": dict(crop=(0.0, 0.03, 1.0, 0.80), focus=(0.5, 0.3), title=S("Il|the", "Principe|prince"), author="NICCOLÒ MACHIAVELLI", extent="The dedication and all 26 chapters"),
    "aeschylus-persians": dict(crop=(0.0, 0.02, 1.0, 0.72), focus=(0.4, 0.4), title=S("Πέρσαι|Persians"), author="AESCHYLUS", extent="The whole play"),
    "sophocles-ajax": dict(crop=(0.05, 0.02, 0.86, 0.88), focus=(0.4, 0.5), title=S("Αἴας|Ajax"), author="SOPHOCLES", extent="The whole play"),
    "sophocles-antigone": dict(crop=(0.03, 0.04, 0.97, 0.96), focus=(0.5, 0.5), title=S("Ἀντιγόνη|Antigone"), author="SOPHOCLES", extent="The whole play"),
    "sophocles-philoctetes": dict(crop=(0.06, 0.05, 0.96, 0.95), focus=(0.5, 0.35), title=S("Φιλοκτήτης|Philoctetes"), author="SOPHOCLES", extent="The whole play"),
    "plato-apology": dict(crop=(0.0, 0.0, 1.0, 0.92), focus=(0.5, 0.35), title=S("Ἀπολογία|defense", "Σωκράτους|of-Socrates"), lang="Ancient Greek", author="PLATO", extent="The whole work"),
    "passio-perpetuae": dict(crop=(0.045, 0.05, 0.955, 0.955), focus=(0.3, 0.5), title=S("Passiō|the-passion", "Sānctārum|of-the-saints", "Perpetuae|Perpetua", "et|and", "Fēlīcitātis|Felicity"), lang="Latin", author="PERPETUA, SATURUS AND AN UNNAMED EDITOR", extent="All 21 chapters"),
    "krakumal": dict(crop=(0.06, 0.06, 0.95, 0.93), focus=(0.4, 0.6), title=S("Krákumál|Kraka's-lay"), author="ANONYMOUS  ·  12TH CENTURY", extent="All 29 stanzas"),
}

COLLECTIONS = {
    "poetic-edda": dict(name="Poems of the Poetic Edda",
        members=["edda-voluspa", "edda-havamal", "edda-vafthrudnismal", "edda-grimnismal", "edda-lokasenna", "edda-thrymskvida", "edda-fafnismal"],
        crop=(0.0, 0.0, 1.0, 0.62), focus=(0.5, 0.42),
        title=S("Eddukvæði|the-Edda-poems"), author="POETIC EDDA", extent="Seven poems, each complete"),
    "ragnar-cycle": dict(name="The Ragnar Cycle",
        members=["ragnars-saga", "ragnarssona-thattr", "krakumal"],
        crop=(0.10, 0.10, 0.86, 0.90), focus=(0.5, 0.5),
        title=S("Ragnars|Ragnar's", "saga|saga", "ok|and", "sona|of-sons", "hans|his"), author="ANONYMOUS  ·  ICELAND, 12TH TO 14TH CENTURY",
        extent="The saga, the tale of the sons, and the death-song"),
}

CSS = """
@font-face { font-family: "Gentium Book Plus"; font-style: normal; font-weight: normal; src: url("../fonts/GentiumBookPlus-Regular.ttf"); }
@font-face { font-family: "Gentium Book Plus"; font-style: italic; font-weight: normal; src: url("../fonts/GentiumBookPlus-Italic.ttf"); }
@font-face { font-family: "Gentium Book Plus"; font-style: normal; font-weight: bold; src: url("../fonts/GentiumBookPlus-Bold.ttf"); }
body { font-family: "Gentium Book Plus", serif; line-height: 1.35; margin: 0 0.4em; }
h1 { font-size: 1.5em; font-weight: normal; margin: 1em 0 0.2em; }
h2 { font-size: 1.1em; font-weight: normal; font-style: italic; margin: 0 0 1.2em; }
p.about { font-size: 0.85em; margin: 0 0 1.4em; }
div.span { margin: 0 0 1.3em; }
div.line { margin: 0 0 0.35em; }
div.verse { margin-left: 1.2em; }
div.sung { margin-left: 2.6em; }
p.speaker { font-weight: bold; font-size: 0.9em; margin: 0.8em 0 0.25em; page-break-after: avoid; break-after: avoid; }
p.speaker span.orig { font-weight: normal; color: #555; margin-left: 0.4em; }
span.w { display: inline-block; vertical-align: top; margin: 0 0.45em 0.4em 0; text-align: left; }
span.w span { display: block; white-space: nowrap; }
span.src { font-size: 1.05em; }
span.num { font-size: 0.65em; color: #777; margin: 0 0.6em 0 0; vertical-align: top; }
span.snd { font-size: 0.72em; font-style: italic; color: #555; }
span.gls { font-size: 0.72em; color: #333; }
p.tr { white-space: pre-line; margin: 0.2em 0 0 0; padding-left: 0.6em; border-left: 2px solid #bbb; font-size: 0.92em; }
p.trby { font-size: 0.75em; color: #666; margin-top: -0.6em; }
a.nref { font-size: 0.7em; vertical-align: super; text-decoration: none; margin: 0 0.65em 0 -0.55em; }
a.nref + a.nref { margin-left: -0.2em; }
aside.note { font-size: 0.85em; }
section.colophon { font-size: 0.85em; }
section.colophon h1 { font-size: 1.3em; }
section.colophon h2 { font-size: 1em; font-style: normal; font-variant: small-caps; letter-spacing: 0.08em; margin: 1.6em 0 0.4em; }
section.colophon p { margin: 0 0 0.6em; }
section.colophon dl { margin: 0; }
section.colophon dt { font-style: italic; margin-top: 0.5em; }
section.colophon dd { margin: 0 0 0 1em; }
p.version { font-size: 1.05em; }
ul.versions { margin: 0 0 0.6em; padding-left: 1.2em; }
ul.versions li { margin: 0 0 0.3em; }
p.mark { text-align: center; letter-spacing: 0.3em; margin-top: 2em; }
"""

CSS_EXTRA = """
h3.sec { font-size: 1em; font-weight: normal; font-variant: small-caps; letter-spacing: 0.06em; margin: 1.6em 0 0.6em; }
section.contents h1 { font-size: 1.6em; margin: 1.5em 0 0.2em; }
p.byline { font-style: italic; margin: 0 0 2em; }
ol.contents { list-style: none; padding: 0; }
ol.contents li { margin: 0 0 0.55em; }
ol.contents a { text-decoration: none; }
h3.num { font-size: 0.85em; font-weight: normal; color: #777; margin: 1.2em 0 0.3em; }
:lang(zh), :lang(lzh), :lang(zh-Hant) { font-family: "Songti TC", "PingFang TC", "Noto Serif TC", serif; }
:lang(ja) { font-family: "Hiragino Mincho ProN", "Yu Mincho", "Noto Serif JP", "Songti TC", serif; }
:lang(he), :lang(arc), :lang(hbo) { font-family: "Noto Serif Hebrew", "Times New Roman", serif; }
"""

def esc(s): return html.escape(str(s or ""), quote=True)

CJK_FONT = "NotoSerifTC-cover-subset.otf"

_FONTS: dict[str, bytes] = {}


def fonts_ttf() -> dict[str, bytes]:
    """Gentium Book Plus as TTF, converted from the site's woff2 (embedded in every book, and used to draw covers)."""
    if not _FONTS:
        from fontTools.ttLib import TTFont
        for n in ("Regular", "Italic", "Bold"):
            f = TTFont(REPO / "site" / "fonts" / f"GentiumBookPlus-{n}.woff2"); f.flavor = None
            b = io.BytesIO(); f.save(b); _FONTS[f"GentiumBookPlus-{n}.ttf"] = b.getvalue()
    return _FONTS


def art_file(work: str) -> Path | None:
    for p in (ART / f"{work}.jpg", REPO / "art" / "works" / f"{work}.jpg"):
        if p.exists():
            return p
    return None


def minor_hue(art, mh, share=0.004):
    """the median hue of the art's pixels that are coloured (not grey, not black or white) and lie at least 0.2
    of the hue circle from the main hue; None if they make up less than `share` of the image"""
    small = art.resize((200, round(200 * art.height / art.width)))
    hues = []
    for r, g, b in small.getdata():
        h, l, s = colorsys.rgb_to_hls(r / 255, g / 255, b / 255)
        if s > 0.12 and 0.12 < l < 0.85 and min(abs(h - mh), 1 - abs(h - mh)) > 0.2:
            hues.append(h)
    if len(hues) < share * small.width * small.height:
        return None
    hues.sort(); return hues[len(hues) // 2]

def palette_from(art):
    """Colours from the image. Field: the art's own deepest substantial colour, kept in its hue. When that is only a
    dark shade of the art's main colour (a monochrome image), the field takes the art's contrasting accent instead.
    Thread: the art's strongest warm or bright accent, away from the field's hue."""
    small = art.resize((160, round(160 * art.height / art.width)))
    from PIL import Image
    q = small.quantize(colors=16, method=Image.Quantize.MEDIANCUT)
    pal = q.getpalette()[:48]; total = small.width * small.height
    cols = [(n / total, tuple(pal[i * 3:i * 3 + 3])) for n, i in q.getcolors()]
    hls = lambda c: colorsys.rgb_to_hls(*(v / 255 for v in c))
    hd = lambda a, b: min(abs(a - b), 1 - abs(a - b))
    main = max(cols)[1]; mh = hls(main)[0]
    mean_sat = sum(f * hls(c)[2] * (0.1 < hls(c)[1] < 0.9) for f, c in cols)
    if mean_sat < 0.15:                                # an engraving or a grey photograph: a deep ink, and a warm thread
        return dict(field=tuple(round(v * 255) for v in colorsys.hls_to_rgb(mh, 0.15, 0.12)),
                    thread=(206, 160, 86), soft=tuple(round(v * 255) for v in colorsys.hls_to_rgb(mh, 0.74, 0.08)))
    present = [(f, c) for f, c in cols if f > 0.02]
    deep = min(present, key=lambda fc: hls(fc[1])[1])[1]
    dh, dl, ds = hls(deep)
    if hd(dh, mh) < 0.12 or ds < 0.12:                 # the deep colour is the main colour in shadow
        minor = minor_hue(art, mh)
        if minor is not None:                          # a minor colour the art does contain (a helmet, a sleeve)
            dh, ds = minor, 0.42
        else:                                          # none: the complement, turned 0.12 back toward the main hue
            dh, ds = (mh + 0.5 - 0.12) % 1, 0.42
    field = tuple(round(v * 255) for v in colorsys.hls_to_rgb(dh, 0.16, min(max(ds, 0.3), 0.5)))
    warm = [(f, c) for f, c in cols if 0.3 < hls(c)[1] < 0.8 and hd(hls(c)[0], dh) > 0.15]
    th, tl, ts = hls(max(warm or cols, key=lambda fc: hls(fc[1])[2] + fc[0])[1])
    thread = tuple(round(v * 255) for v in colorsys.hls_to_rgb(th, 0.6, min(max(ts, 0.5), 0.75)))
    soft = tuple(round(v * 255) for v in colorsys.hls_to_rgb(dh, 0.76, 0.2))
    return dict(field=field, thread=thread, soft=soft)

def font(style, size):
    from PIL import ImageFont
    return ImageFont.truetype(io.BytesIO(fonts_ttf()[f"GentiumBookPlus-{style}.ttf"]), size)

def tw(d, text, f, track=0):
    return sum(d.textlength(c, font=f) for c in text) + track * (len(text) - 1)

def tracked(d, x, y, text, f, fill, track=0):
    for c in text:
        d.text((x, y), c, font=f, fill=fill); x += d.textlength(c, font=f) + track

def centred(d, y, text, f, fill, track=0):
    tracked(d, (W - tw(d, text, f, track)) / 2, y, text, f, fill, track)

def art_panel(work, c):
    from PIL import Image, ImageFilter
    art = Image.open(art_file(work)).convert("RGB")
    if c.get("crop"):
        l, t, r, b = c["crop"]; art = art.crop((round(l * art.width), round(t * art.height), round(r * art.width), round(b * art.height)))
    s = max(W / art.width, ART_H / art.height)
    art = art.resize((max(W, round(art.width * s)), max(ART_H, round(art.height * s))), Image.LANCZOS)
    fx, fy = c.get("focus", (0.5, 0.5))
    x = min(max(round(fx * art.width - W / 2), 0), art.width - W)
    y = min(max(round(fy * art.height - ART_H / 2), 0), art.height - ART_H)
    art = art.crop((x, y, x + W, y + ART_H))
    if s > 1.6:      # small source: sharpen and grain so the enlargement reads as print
        art = art.filter(ImageFilter.UnsharpMask(radius=3, percent=90, threshold=2))
        noise = Image.effect_noise((W, ART_H), 18).convert("RGB")
        art = Image.composite(art, noise, Image.new("L", (W, ART_H), 236))
    return art

def seam(d, y0, pal):
    """weft threads: four rows of thread passing over and under the warp, each row offset by half a step"""
    step, rows = 64, 4
    rh = SEAM / rows
    d.rectangle((0, y0, W, y0 + SEAM), fill=pal["field"])
    for r in range(rows):
        y = y0 + r * rh + rh / 2
        off = (step / 2) * (r % 2)
        x = -step + off
        while x < W:
            d.line((x + 6, y, x + step / 2 - 6, y), fill=pal["thread"], width=4)    # over
            x += step

def cover_text(work, spec, d, scheme):
    """every string the cover draws, with the font file that draws it"""
    lang = d["work"]["language"]; cjk = lang in ("lzh", "zh", "och", "ja")
    gent, ital = "GentiumBookPlus-Regular.ttf", "GentiumBookPlus-Italic.ttf"
    out = []
    for w, g in spec["title"]:
        try: snd = spec.get("sound", {}).get(w) or PHON[lang].phonemize(w, scheme).get("respell", "")
        except Exception: snd = ""
        out += [(w, CJK_FONT if cjk else gent), (snd, ital), (g, gent)]
    out += [("WEFT LIBRARY", gent), (spec["author"], gent), (spec["extent"].upper(), gent),
            (f"An interlinear reader in {spec.get('lang') or d['work']['lang_name']} and English", ital)]
    return out

def missing_glyphs(work, spec, d, scheme):
    from fontTools.ttLib import TTFont
    cmaps, bad = {}, []
    for text, name in cover_text(work, spec, d, scheme):
        if name not in cmaps:
            cmaps[name] = TTFont(ART / name if name == CJK_FONT else io.BytesIO(fonts_ttf()[name])).getBestCmap()
        bad += [f"{ch} (U+{ord(ch):04X}) in '{text}'" for ch in text if not ch.isspace() and ord(ch) not in cmaps[name]]
    return bad

def cover(work, spec, d, scheme, out_jpg):
    from PIL import Image, ImageDraw, ImageFont
    bad = missing_glyphs(work, spec, d, scheme)
    if bad: raise SystemExit(f"{work}: cover font lacks " + "; ".join(bad))
    c = dict(spec)
    if art_file(work):
        panel = art_panel(work, c); pal = palette_from(panel)
    else:
        panel = None; pal = dict(field=(33, 40, 52), thread=(201, 160, 74), soft=(182, 190, 204))
    img = Image.new("RGB", (W, H), pal["field"])
    if panel: img.paste(panel, (0, 0))
    d2 = ImageDraw.Draw(img)
    seam(d2, ART_H, pal)
    mark = Image.open(ART / "weft-mark-cream.png").convert("RGBA")
    lf = font("Regular", 38); lt = 16; label = "WEFT LIBRARY"
    total = mark.width + 34 + tw(d2, label, lf, lt); x0 = (W - total) / 2; ly = ART_H + SEAM + 96
    img.paste(mark, (round(x0), ly), mark); tracked(d2, x0 + mark.width + 34, ly + 12, label, lf, CREAM, lt)
    lang = d["work"]["language"]
    words = []
    for w, g in spec["title"]:
        try: snd = spec.get("sound", {}).get(w) or PHON[lang].phonemize(w, scheme).get("respell", "")
        except Exception: snd = ""
        words.append((w, snd, g))
    # fit the title: wrap the words into rows and shrink the type until the rows fit between the lockup and the author
    cjk = d["work"]["language"] in ("lzh", "zh", "och", "ja")
    tfont = (lambda z: ImageFont.truetype(str(ART / CJK_FONT), z)) if cjk else (lambda z: font("Regular", z))
    gap, maxw = 70, W - 200
    top, budget = ART_H + SEAM + 246, 444
    for size in range(150, 60, -6):
        big, small, gf = tfont(size), font("Italic", 42 if size > 110 else 36), font("Regular", 42 if size > 110 else 36)
        cw = [max(d2.textlength(w, font=big), d2.textlength(s, font=small), d2.textlength(g, font=gf)) for w, s, g in words]
        rows, cur, curw = [], [], 0
        for wd, w_ in zip(words, cw):
            if cur and curw + gap + w_ > maxw: rows.append(cur); cur, curw = [], 0
            cur.append((wd, w_)); curw += (gap if len(cur) > 1 else 0) + w_
        rows.append(cur)
        rh = size * 1.37 + (110 if size > 110 else 95)
        if max(cw) <= maxw and len(rows) * rh - (rh - size * 1.37 - 95) <= budget: break
    ty = top + max(0, (budget - len(rows) * rh) / 2) if len(rows) > 1 else top
    for row in rows:
        x = (W - sum(w_ for _, w_ in row) - gap * (len(row) - 1)) / 2
        for (w, s, g), w_ in row:
            d2.text((x, ty), w, font=big, fill=CREAM)
            d2.text((x + 4, ty + size * 1.37), s, font=small, fill=pal["soft"])
            d2.text((x + 4, ty + size * 1.37 + (60 if size > 110 else 48)), g, font=gf, fill=pal["thread"])
            x += w_ + gap
        ty += rh
    ay = max(ty + 20, top + 360)
    d2.line((W / 2 - 70, ay, W / 2 + 70, ay), fill=pal["thread"], width=3)
    centred(d2, ay + 44, spec["author"], font("Regular", 40), CREAM, 10)
    centred(d2, H - 196, f"An interlinear reader in {spec.get('lang') or d['work']['lang_name']} and English", font("Italic", 44), pal["soft"])
    centred(d2, H - 128, spec["extent"].upper(), font("Regular", 32), pal["soft"], 10)
    img.save(out_jpg, "JPEG", quality=88, optimize=True)

def colophon(work_dir, work, extent, fp, built, tr_used, draft=False, history=()):
    m = yaml.safe_load((work_dir / "manifest.yaml").read_text())
    art = (yaml.safe_load((REPO / "art/works/credits.yaml").read_text()) or {}).get(work) or {}
    own = json.loads((ART / "credits.json").read_text()).get(work)          # cover art chosen for the EPUBs
    art = own or art
    url = f"https://weftlibrary.org/{work}.html"
    def link(text, href): return f'<a href="{esc(href)}">{esc(text)}</a>' if href else esc(text)
    def lic(x):
        x = str(x or "").replace("public-domain", "public domain").strip()
        return x[:1].upper() + x[1:]
    def src(d): return f'{esc(d.get("name"))}. {link(lic(d.get("license")), d.get("license_url"))}.' if d else ""
    rows = []
    if m.get("edition"): rows.append(("Text", src(m["edition"])))
    if m.get("treebank"): rows.append(("Lemmas and grammar", src(m["treebank"])))
    for x in m.get("sources_extra") or []: rows.append(("Also from", src(x)))
    for t in m.get("translations") or []:
        if t.get("kind") == "reference" or t.get("id") != tr_used: continue
        rows.append(("Translation", f'{esc(t.get("translator"))}, {esc(t.get("year"))}. {link(lic(t.get("license")), t.get("license_url"))}.'))
    if art:
        rows.append(("Cover", f'{esc(art.get("caption"))} {esc(art.get("credit"))}{", " + esc(art.get("date")) if art.get("date") else ""}. {link(lic(art.get("license")), LICENSE_URLS.get(art.get("license")))}. {link("Source", art.get("source"))}. Cropped and resized for this cover.'))
    rows.append(("Type", 'Gentium Book Plus, by SIL International. <a href="https://openfontlicense.org/">SIL Open Font License</a>.'))
    dl = "".join(f"<dt>{k}</dt><dd>{v}</dd>" for k, v in rows)
    return f"""<?xml version="1.0" encoding="utf-8"?>
<!DOCTYPE html>
<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops" lang="en" xml:lang="en">
<head><meta charset="utf-8"/><title>About this edition</title><link rel="stylesheet" type="text/css" href="../css/weft.css"/></head>
<body><section class="colophon" epub:type="colophon"><h1>About this edition</h1>
<p>{esc(m.get("title"))}, {esc(extent)}. An interlinear reader from the Weft Library, <a href="https://weftlibrary.org/">weftlibrary.org</a>.</p>

<h2>This copy</h2>
<p class="version">Version {built} · content {fp}</p>
<p>Weft editions change as corrections are made. The newest version of this text is at <a href="{url}">{esc(url.removeprefix("https://"))}</a>.
The content code changes only when the text, glosses, translations or notes change, so two copies with the same code hold the same edition.
Built with Weft {__version__}.</p>
{history_html(history) if history else ""}

<h2>The Weft Library</h2>
<p>Weft is a library of interlinear editions. Each passage of a classical text is set in its original form, and under every word
come two further rows: how the word most likely sounded when the text was first written, and a literal word-for-word English gloss.
Under each passage come one or more published translations, each attributed to its translator. Notes attach to words and lines.</p>
<p>The weft is the thread carried back and forth across the warp. The source text is the warp; sound, gloss and sense are the weft
that turns it into cloth.</p>
<p>The gloss is a crib for following the original, not a translation. Glosses, corrections and notes marked as drafts have not yet been
reviewed by a scholar of the language, and the sound is a reconstruction, approximate where the evidence is thin.
Corrections are welcome at <a href="https://github.com/GiantRavens/weft/issues/new/choose">github.com/GiantRavens/weft</a>; readings from
readers of the language come first.</p>

{'<p><em>The annotation of this text is a draft: it has not been reviewed by a scholar of the language.</em></p>' if draft else ''}

<h2>Sources and credits</h2>
<dl>{dl}</dl>

<h2>License</h2>
<p>The Weft text layers (glosses, corrections, alignments and notes) are licensed under
<a href="https://creativecommons.org/licenses/by-sa/4.0/">Creative Commons Attribution-ShareAlike 4.0</a>, as are works built from them.
Each source keeps its own license, listed above.</p>
<p>Weft is an independent project by Skip Levens. It is dedicated to Neith, goddess of the loom, and to the author's mother.</p>
<p class="mark">WEFT LIBRARY</p>
</section></body></html>"""

# ---------------------------------------------------------------- version history
# Only the newest file of a book is published. Its About page lists the versions before it and what each one changed.
# The history travels in index.json. art/epub/history.json holds the versions made before 2026-12-30, when it began,
# and is also what a deploy falls back on when the published index cannot be fetched.
def contents(epub_file) -> dict:
    """what a reader meets in a finished book, read back from the file itself"""
    with zipfile.ZipFile(epub_file) as z:
        x = "".join(z.read(n).decode("utf-8") for n in sorted(z.namelist()) if re.search(r"/text/(m\d+-)?part\d+\.xhtml$", n))
    return {"words": re.findall(r'<span class="src"[^>]*>(.*?)</span>', x), "sounds": re.findall(r'<span class="snd">(.*?)</span>', x),
            "glosses": re.findall(r'<span class="gls">(.*?)</span>', x), "translation": re.findall(r'<p class="tr">(.*?)</p>', x, re.S),
            "notes": re.findall(r'<aside class="note"[^>]*><p>\d+\. (.*?)</p></aside>', x, re.S),
            "speakers": re.findall(r'<p class="speaker">(.*?)</p>', x)}


def describe(old: dict, new: dict) -> str:
    """The difference between two versions of a book, in plain words."""
    from collections import Counter
    def say(n, one, many, did): return f"{n:,} {one if n == 1 else many} {'was' if n == 1 else 'were'} {did}."
    out = []
    if old["words"] != new["words"]:
        gap = len(new["words"]) - len(old["words"])
        out.append(say(abs(gap), "word", "words", "added to the text" if gap > 0 else "taken out of the text") if gap else
                   say(sum(a != b for a, b in zip(old["words"], new["words"])), "word of the text", "words of the text", "corrected"))
    same = len(old["words"]) == len(new["words"])
    for k, one in (("glosses", "gloss"), ("sounds", "sound")):
        if old[k] != new[k]:
            n = sum(a != b for a, b in zip(old[k], new[k])) if same else 0
            if same: out.append(say(n, one, k, "changed"))
    for k, one, many in (("notes", "note", "notes"), ("translation", "passage of the translation", "passages of the translation"), ("speakers", "speaker's name", "speakers' names")):
        a, b = Counter(old[k]), Counter(new[k])
        came, went = (b - a).total(), (a - b).total()
        for n, did in ((min(came, went), "revised"), (came - went, "added"), (went - came, "taken out")):
            if n > 0: out.append(say(n, one, many, did))
    return " ".join(out) or "Small corrections."


def next_history(key, old, fp, today, out) -> tuple[str, list[dict], bool]:
    """(version, the versions before it, whether it is new) for a book about to be written"""
    past = json.loads((ART / "history.json").read_text()).get(key, [])
    past = list(old.get("history") or past)
    if old.get("version") and old["version"] not in [h["version"] for h in past]:
        past.append({"version": old["version"], "what": "An earlier version."})
    if past and past[-1]["version"].endswith("-" + fp):
        return past[-1]["version"], past, False
    return f"{today}-{fp}", past, True


def change(out: Path, parts, had_versions: bool) -> str:
    """what the new version changes: the parts about to be written against the published file they replace"""
    if not out.exists():
        return "A new version." if had_versions else "The first version."
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        for name, _, _, x in parts: z.writestr(f"OEBPS/text/{name}", x)
    return describe(contents(out), contents(buf))


def history_html(history) -> str:
    rows = "".join(f'<li><b>{esc(h["version"][:10])}</b> ({esc(h["version"][11:])}). {esc(h["what"])}</li>' for h in reversed(history))
    return f'<h2>Versions</h2>\n<ul class="versions">{rows}</ul>'


def sha(b): return hashlib.sha256(b).hexdigest()

def choose_translation(d):
    """the translation that covers the most lines, across all its alignment files; on a near tie (within 2 percent)
    the one the manifest lists first; a published translation before Weft's own editorial one"""
    ids = {l["id"]: k for k, l in enumerate(d["lines"])}
    cover = {}
    for s in d["sense"]:
        got = cover.setdefault(s["tr"], set())
        for sp in s["spans"]:
            a, b = ids.get(sp["lines"][0]), ids.get(sp["lines"][-1])
            if a is not None and b is not None: got.update(range(a, b + 1))
    trs = [t for t in d["translations"] if cover.get(t["id"])]
    pub = [t for t in trs if t.get("kind") != "editorial"] or trs
    if not pub: return None
    best = max(len(cover[t["id"]]) for t in pub)
    pick = next(t for t in pub if len(cover[t["id"]]) >= 0.98 * best)
    return pick

def heading(l, noun):
    t = l.get("stanza_title")
    if t: return "sec", str(t)
    s = str(l.get("stanza"))
    return ("sec", f"{noun.capitalize()} {s}") if noun else ("num", s)

def line_number(line_id: str) -> str:
    """every fifth line of a poem or a play carries its number, as printed editions do; other lines carry none"""
    n = line_id.rsplit(".", 1)[-1]
    return f'<span class="num">{n}</span>' if n.isdigit() and int(n) % 5 == 0 else ""


def render(work, d, m, tr, scheme):
    """the files of the book: [(name, label, sections[(anchor, title)], xhtml)]"""
    lines = d["lines"]; lang = d["work"]["lang_html"]; noun = d["work"].get("section_noun")
    number = (lambda l: line_number(l["id"])) if d["work"].get("unit") == "line" or any(l.get("delivery") for l in lines) else (lambda l: "")
    pos = {l["id"]: k for k, l in enumerate(lines)}
    spans = []
    if tr:
        for s in d["sense"]:
            if s["tr"] == tr["id"]:
                for sp in s["spans"]:
                    a, b = sp["lines"][0], sp["lines"][-1]
                    if a in pos and b in pos: spans.append((pos[a], pos[b], sp["text"]))
    spans.sort()
    # blocks: a translated span, or a single line with none
    blocks, k, si = [], 0, 0
    while k < len(lines):
        while si < len(spans) and spans[si][0] < k: si += 1
        if si < len(spans) and spans[si][0] == k:
            a, b, t = spans[si]; blocks.append((a, b, t)); k = b + 1; si += 1
        else:
            blocks.append((k, k, None)); k += 1
    # files: the manifest's pages, or runs of whole sections of about 450 lines
    sec_of = [str(l.get("stanza")) for l in lines]
    pages, _ = pages_of(m, lines) if m.get("pages") else ([], [])
    if pages:
        page_of_sec = {s: i for i, p in enumerate(pages) for s in p["sections"]}
        labels = [p["label"] for p in pages]
    else:
        page_of_sec, labels, n, cur = {}, [], 0, -1
        for i, s in enumerate(sec_of):
            if s in page_of_sec: continue
            if cur < 0 or n >= 450:
                cur += 1; n = 0; labels.append(None)
            page_of_sec[s] = cur
            n += sec_of.count(s) if len(lines) < 4000 else 1
    files = [[] for _ in labels]
    for b in blocks:
        files[page_of_sec[sec_of[b[0]]]].append(b)
    notes = {}
    for nt in d["notes"]:
        notes.setdefault(nt.get("attach"), []).append(nt)
    out, seen_sec = [], set()
    for fi, fblocks in enumerate(files):
        if not fblocks: continue
        body, asides, secs = [], [], []

        def refs_for(target):
            """the note numbers for a line or a word, their notes laid by for the end of the file"""
            refs = ""
            for nt in notes.get(target, []):
                nn = len(asides) + 1
                refs += f'<a class="nref" epub:type="noteref" href="#n{nn}">{nn}</a>'
                asides.append(f'<aside class="note" epub:type="footnote" id="n{nn}"><p>{nn}. {esc(nt["text"])}</p></aside>')
            return refs

        for a, b, text in fblocks:
            inner = []
            for i in range(a, b + 1):
                l = lines[i]; s = sec_of[i]
                if s not in seen_sec:
                    seen_sec.add(s); kind, title = heading(l, noun); anchor = f"s{len(seen_sec)}"
                    secs.append((anchor, title))
                    inner.append(f'<h3 class="{kind}" id="{anchor}">{esc(title)}</h3>')
                if l.get("speaker"):        # a play: the speaker stands above the first line of each speech
                    own = f' <span class="orig" lang="{lang}">{esc(l["speaker_printed"])}</span>' if l.get("speaker_printed") else ""
                    inner.append(f'<p class="speaker">{esc(l["speaker"])}{own}</p>')
                ws = []
                for t in l["tokens"]:
                    snd = ((t.get("sound") or {}).get(scheme) or {}).get("respell", "")
                    ws.append(f'<span class="w"><span class="src" lang="{lang}">{esc(t["surface"])}</span>'
                              f'<span class="snd">{esc(snd) or "&#160;"}</span><span class="gls">{esc(t.get("gloss")) or "&#160;"}</span></span>'
                              + refs_for(t["id"]))
                refs = refs_for(l["id"])
                verse = " verse" if (l.get("verse") or "line" in str(d["work"].get("unit"))) else ""
                if l.get("delivery") in ("chanted", "lyric"): verse += " sung"
                inner.append(f'<div class="line{verse}">{number(l)}{"".join(ws)}{refs}</div>')
            tr_html = f'<p class="tr">{esc(text)}</p>' if text else ""
            body.append(f'<div class="span">{"".join(inner)}{tr_html}</div>')
        if labels[fi]:
            label = labels[fi]
        elif secs and secs[0][1].isdigit():
            label = f"Stanzas {secs[0][1]} to {secs[-1][1]}" if len(secs) > 1 else f"Stanza {secs[0][1]}"
        else:
            label = secs[0][1].split(":")[0] + (f" to {secs[-1][1].split(':')[0]}" if len(secs) > 1 else "")
        intro = ""
        if fi == 0:
            sl = d["scheme_labels"].get(scheme, scheme)
            tline = f' The translation under each passage is {esc(tr["translator"])} ({tr["year"]}).' if tr else ""
            sung = " Lines set in from the margin are chanted or sung." if any(l.get("delivery") in ("chanted", "lyric") for l in lines) else ""
            intro = (f'<h1>{esc(m.get("title"))}</h1><p class="about">{esc(d["work"]["lang_name"])} text from '
                     f'{esc(m["edition"].get("name"))}. Under each word: its sound ({esc(sl)}) and a word-for-word gloss.{tline}{sung}</p>')
        name = f"part{fi + 1:02d}.xhtml"
        x = f"""<?xml version="1.0" encoding="utf-8"?>
<!DOCTYPE html>
<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops" lang="en" xml:lang="en">
<head><meta charset="utf-8"/><title>{esc(label)}</title><link rel="stylesheet" type="text/css" href="../css/weft.css"/></head>
<body><section epub:type="chapter">{intro}{"".join(body)}</section>{"".join(asides)}</body></html>"""
        out.append((name, label, secs, x))
    return out

def package(out, title, parts, cover_jpg, cover_alt, fonts, colo, version, lang_html, byline=""):
    now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    items = "".join(f'<item id="p{i}" href="text/{n}" media-type="application/xhtml+xml"/>' for i, (n, _, _, _) in enumerate(parts))
    spine = "".join(f'<itemref idref="p{i}"/>' for i in range(len(parts)))
    opf = f"""<?xml version="1.0" encoding="utf-8"?>
<package xmlns="http://www.idpf.org/2007/opf" version="3.0" unique-identifier="bookid" xml:lang="en" prefix="schema: http://schema.org/">
<metadata xmlns:dc="http://purl.org/dc/elements/1.1/">
<dc:identifier id="bookid">urn:uuid:{uuid.uuid4()}</dc:identifier><dc:title>{esc(title)}</dc:title>
<dc:creator>Weft</dc:creator><dc:language>en</dc:language><dc:language>{esc(lang_html)}</dc:language>
<dc:publisher>Weft Library, weftlibrary.org</dc:publisher><dc:rights>Weft text layers CC BY-SA 4.0; each source keeps its own license (see About this edition)</dc:rights>
<meta property="dcterms:modified">{now}</meta><meta property="rendition:layout">reflowable</meta><meta name="cover" content="cover-img"/>
<meta property="belongs-to-collection" id="series">Weft Library</meta><meta refines="#series" property="collection-type">series</meta>
<meta property="schema:version">{esc(version)}</meta>
</metadata>
<manifest>
<item id="nav" href="nav.xhtml" media-type="application/xhtml+xml" properties="nav"/>
<item id="css" href="css/weft.css" media-type="text/css"/>
<item id="cover-img" href="images/cover.jpg" media-type="image/jpeg" properties="cover-image"/>
<item id="cover" href="text/cover.xhtml" media-type="application/xhtml+xml" properties="svg"/>
<item id="contents" href="text/contents.xhtml" media-type="application/xhtml+xml"/>
{items}<item id="colo" href="text/colophon.xhtml" media-type="application/xhtml+xml"/>
{"".join(f'<item id="f{i}" href="fonts/{n}" media-type="font/ttf"/>' for i, n in enumerate(fonts))}
</manifest>
<spine><itemref idref="cover" linear="yes"/><itemref idref="contents"/>{spine}<itemref idref="colo"/></spine>
</package>"""
    cov = f"""<?xml version="1.0" encoding="utf-8"?>
<!DOCTYPE html>
<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops" lang="en" xml:lang="en">
<head><meta charset="utf-8"/><title>Cover</title><style>html,body{{margin:0;padding:0;height:100%}}svg{{display:block}}</style></head>
<body epub:type="cover"><svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" version="1.1"
 width="100%" height="100%" viewBox="0 0 1600 2560" preserveAspectRatio="xMidYMid meet" role="img" aria-label="{esc(cover_alt)}">
<image width="1600" height="2560" xlink:href="../images/cover.jpg"/></svg></body></html>"""
    toc = []
    for n, label, secs, _ in parts:
        sub = "".join(f'<li><a href="text/{n}#{a}">{esc(t)}</a></li>' for a, t in secs) if len(secs) > 1 else ""
        href = f"text/{n}#{secs[0][0]}" if secs else f"text/{n}"
        toc.append(f'<li><a href="{href}">{esc(label)}</a>{f"<ol>{sub}</ol>" if sub else ""}</li>')
    nav = f"""<?xml version="1.0" encoding="utf-8"?>
<!DOCTYPE html>
<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops" lang="en" xml:lang="en">
<head><meta charset="utf-8"/><title>Contents</title></head><body>
<nav epub:type="toc" id="toc"><h1>Contents</h1><ol>{"".join(toc)}<li><a href="text/colophon.xhtml">About this edition</a></li></ol></nav>
<nav epub:type="landmarks" hidden="hidden"><ol><li><a epub:type="cover" href="text/cover.xhtml">Cover</a></li>
<li><a epub:type="toc" href="text/contents.xhtml">Contents</a></li><li><a epub:type="bodymatter" href="text/{parts[0][0]}">Text</a></li></ol></nav></body></html>"""
    rows = "".join(f'<li><a href="{n}#{secs[0][0]}">{esc(label)}</a></li>' if secs else f'<li><a href="{n}">{esc(label)}</a></li>'
                   for n, label, secs, _ in parts)
    contents = f"""<?xml version="1.0" encoding="utf-8"?>
<!DOCTYPE html>
<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops" lang="en" xml:lang="en">
<head><meta charset="utf-8"/><title>Contents</title><link rel="stylesheet" type="text/css" href="../css/weft.css"/></head>
<body><section class="contents" epub:type="toc"><h1>{esc(title)}</h1><p class="byline">{esc(byline)}</p>
<h2>Contents</h2><ol class="contents">{rows}<li><a href="colophon.xhtml">About this edition</a></li></ol></section></body></html>"""
    container = """<?xml version="1.0" encoding="utf-8"?>
<container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:container">
<rootfiles><rootfile full-path="OEBPS/content.opf" media-type="application/oebps-package+xml"/></rootfiles></container>"""
    apple = """<?xml version="1.0" encoding="utf-8"?>
<display_options><platform name="*"><option name="specified-fonts">true</option></platform></display_options>"""
    tmp = out.with_suffix(".tmp")
    with zipfile.ZipFile(tmp, "w") as z:
        z.writestr(zipfile.ZipInfo("mimetype"), "application/epub+zip", compress_type=zipfile.ZIP_STORED)
        files = [("META-INF/container.xml", container), ("META-INF/com.apple.ibooks.display-options.xml", apple),
                 ("OEBPS/content.opf", opf), ("OEBPS/nav.xhtml", nav), ("OEBPS/css/weft.css", CSS + CSS_EXTRA),
                 ("OEBPS/text/cover.xhtml", cov), ("OEBPS/text/contents.xhtml", contents), ("OEBPS/text/colophon.xhtml", colo)] + [(f"OEBPS/text/{n}", x) for n, _, _, x in parts]
        for name, data in files:
            z.writestr(name, data, compress_type=zipfile.ZIP_DEFLATED)
        z.writestr("OEBPS/images/cover.jpg", Path(cover_jpg).read_bytes(), compress_type=zipfile.ZIP_STORED)
        for n, b in fonts.items():
            z.writestr(f"OEBPS/fonts/{n}", b, compress_type=zipfile.ZIP_DEFLATED)
    tmp.replace(out)

def member_data(work):
    wd = TEXTS / work; m = yaml.safe_load((wd / "manifest.yaml").read_text())
    d = assemble(wd); tr = choose_translation(d)
    return wd, m, d, tr, d["schemes"][0]

def collection_colophon(key, spec, members, fp, built, history=()):
    """the About page of the first member, with the sources of every member listed under its title"""
    import re
    blocks = []
    for work, (wd, m, d, tr, scheme) in members.items():
        one = colophon(wd, work, "", fp, built, tr["id"] if tr else None)
        dl = re.search(r"<dl>(.*?)</dl>", one, re.S).group(1)
        dl = re.sub(r"<dt>(Cover|Type)</dt><dd>.*?</dd>", "", dl, flags=re.S)
        blocks.append(f'<h3 class="sec">{esc(m.get("title").split(":")[0].replace(" (Poetic Edda)", ""))}</h3><dl>{dl}</dl>')
    first = next(iter(members)); wd, m, d, tr, scheme = members[first]
    base = colophon(wd, key, "", fp, built, None, any(is_draft(mm[2]) for mm in members.values()), history)                     # cover and type credits, keyed to the collection
    cover_type = "".join(re.findall(r"<dt>(?:Cover|Type)</dt><dd>.*?</dd>", re.search(r"<dl>(.*?)</dl>", base, re.S).group(1), re.S))
    base = re.sub(r"<dl>.*?</dl>", lambda _: "".join(blocks) + f'<h3 class="sec">This volume</h3><dl>{cover_type}</dl>', base, count=1, flags=re.S)
    names = ", ".join(mm[1].get("title").split(":")[0].replace(" (Poetic Edda)", "") for mm in members.values())
    base = re.sub(r"<p>[^<]*, \. An interlinear reader from the Weft Library",
                  lambda _: f'<p>{esc(spec["name"])}: {esc(names)}. {esc(spec["extent"])}. An interlinear reader from the Weft Library', base, count=1)
    url = "https://weftlibrary.org/"
    base = re.sub(r'The newest version of this text is at <a href="[^"]*">[^<]*</a>\.',
                  f'The newest version of each text is at <a href="{url}">weftlibrary.org</a>.', base, count=1)
    return base

def build_collection(key, spec, outdir, idx, idx_p, today, force):
    members = {}
    for work in spec["members"]:
        wd, m, d, tr, scheme = member_data(work)
        if (m.get("extent") or {}).get("is") != "whole": return f"waits: {work} is not whole yet"
        members[work] = (wd, m, d, tr, scheme)
    fp = sha(json.dumps([seen(d, tr) for (_, _, d, tr, _) in members.values()], sort_keys=True, ensure_ascii=False).encode())[:8]
    bfp = build_fingerprint(key, spec, [(wd, m, d, tr) for (wd, m, d, tr, _) in members.values()])
    out = outdir / f"{key}.epub"
    old = idx.get(key, {})
    if not force and old.get("build_fp") == bfp and out.exists():
        return f"unchanged ({old.get('version')}): skipped"
    version, history, new = next_history(key, old, fp, today, out)
    fonts = fonts_ttf()
    parts, nlines = [], 0
    for k, (work, (wd, m, d, tr, scheme)) in enumerate(members.items(), 1):
        t = m.get("title").split(":")[0].replace(" (Poetic Edda)", ""); ps = render(work, d, m, tr, scheme); nlines += len(d["lines"])
        for j, (name, label, secs, x) in enumerate(ps):
            parts.append((f"m{k:02d}-{name}", t if len(ps) == 1 else (f"{t}: {label}" if j else f"{t}: {label}"), secs, x))
    first = members[spec["members"][0]]
    cj = outdir / "covers" / f"{key}.jpg"; cover(key, spec, first[2], first[4], cj)
    if new:
        history.append({"version": version, "what": change(out, parts, bool(history))})
    colo = collection_colophon(key, spec, members, fp, version[:10], history)
    package(out, spec["name"], parts, cj, f'{spec["name"]}: cover', fonts, colo, version, first[2]["work"]["lang_html"],
            byline=f'{spec["extent"]}, in {first[2]["work"]["lang_name"]} with English.')
    idx[key] = {"fp": fp, "build_fp": bfp, "version": version, "file": out.name, "name": spec["name"], "lines": nlines, "members": spec["members"], "parts": len(parts), "history": history}
    idx_p.write_text(json.dumps(idx, indent=1, ensure_ascii=False))
    return f"built {version}: {len(members)} works, {nlines} lines, {len(parts)} parts"

def is_draft(d) -> bool:
    """True when any hand or generated annotation shown in the book is not marked reviewed."""
    def un(c): return bool(c) and any(x.get("status") != "reviewed" for x in c.values())
    return any(un(l.get("curated")) or any(un(t.get("curated")) for t in l["tokens"]) for l in d["lines"])


def seen(d, tr) -> dict:
    """What a reader sees of the text: the version of a book changes only when this does."""
    scheme = d["schemes"][0]
    # only a play has speakers: the key is left out elsewhere, so the other books keep their versions
    said = [[l["id"], l.get("speaker") or "", l.get("delivery") or ""] for l in d["lines"] if l.get("speaker") or l.get("delivery")]
    # books made before 2026-12-30 left out the notes that hang on a word: the key gives those books a new version
    ids = {l["id"] for l in d["lines"]}
    on_words = {"word_notes": True} if any(n.get("attach") not in ids for n in d["notes"]) else {}
    return {**({"speakers": said} if said else {}), **on_words, "lines": [[l["id"], str(l.get("stanza")), str(l.get("stanza_title") or ""),
                       [[t["surface"], ((t.get("sound") or {}).get(scheme) or {}).get("respell", ""), t.get("gloss") or ""]
                        for t in l["tokens"]]] for l in d["lines"]],
            "translation": [[tr["id"], sp["lines"][0], sp["lines"][-1], sp["text"]]
                            for s in d["sense"] if tr and s["tr"] == tr["id"] for sp in s["spans"]],
            "notes": [[str(n.get("attach")), n.get("text")] for n in d["notes"]]}


def build_fingerprint(key, spec, members) -> str:
    """Everything that goes into the file: when it changes the book is rewritten."""
    parts = [Path(__file__).read_bytes(), (ART / "credits.json").read_bytes(), (ART / "history.json").read_bytes(), repr(spec).encode()]
    a = art_file(key)
    if a:
        parts.append(a.read_bytes())
    for wd, m, d, tr in members:
        parts.append(json.dumps([seen(d, tr), is_draft(d)], sort_keys=True, ensure_ascii=False).encode())
        parts.append((wd / "manifest.yaml").read_bytes())
    return sha(b"".join(sha(p).encode() for p in parts))[:16]


def seed(outdir: Path, url: str) -> str:
    """Fetch the published index and books into an empty output folder. A failure only means a full rebuild."""
    if (outdir / "index.json").exists():
        return "seed: index already here"
    def get(name):
        with urllib.request.urlopen(urllib.request.Request(url.rstrip("/") + "/" + name, headers={"User-Agent": "weft-epub"}), timeout=60) as r:
            return r.read()
    try:
        idx = json.loads(get("index.json"))
    except Exception as e:
        return f"seed: nothing published to start from ({e.__class__.__name__})"
    got = {}
    for key, v in idx.items():
        if key not in SPEC and key not in COLLECTIONS:
            continue
        try:
            (outdir / f"{key}.epub").write_bytes(get(f"{key}.epub"))
            got[key] = v
        except Exception:
            pass
    (outdir / "index.json").write_text(json.dumps(got, indent=1, ensure_ascii=False))
    return f"seed: {len(got)} published books"


def run(outdir: Path, only=(), force=False, seed_url=None, today=None) -> list[tuple[str, str]]:
    """Write every due book into outdir and return (key, what happened) for each."""
    outdir.mkdir(parents=True, exist_ok=True); (outdir / "covers").mkdir(exist_ok=True)
    report = []
    if seed_url:
        report.append(("seed", seed(outdir, seed_url)))
    idx_p = outdir / "index.json"
    idx = json.loads(idx_p.read_text()) if idx_p.exists() else {}
    today = today or datetime.date.today().strftime("%Y.%m.%d")
    for key, spec in SPEC.items():
        if only and key not in only:
            continue
        try:
            report.append((key, build_work(key, spec, outdir, idx, idx_p, today, force)))
        except (Exception, SystemExit) as e:      # one broken work must not cost the others their books
            report.append((key, f"FAILED: {e}"))
    for key, spec in COLLECTIONS.items():
        if only and key not in only:
            continue
        try:
            report.append((key, build_collection(key, spec, outdir, idx, idx_p, today, force)))
        except (Exception, SystemExit) as e:
            report.append((key, f"FAILED: {e}"))
    return report


def build_work(work, spec, outdir, idx, idx_p, today, force) -> str:
    wd = TEXTS / work
    m = yaml.safe_load((wd / "manifest.yaml").read_text())
    if (m.get("extent") or {}).get("is") != "whole":
        return "not whole: skipped"
    d = assemble(wd); tr = choose_translation(d); scheme = d["schemes"][0]
    fp = sha(json.dumps(seen(d, tr), sort_keys=True, ensure_ascii=False).encode())[:8]
    bfp = build_fingerprint(work, spec, [(wd, m, d, tr)])
    out = outdir / f"{work}.epub"
    old = idx.get(work, {})
    if not force and old.get("build_fp") == bfp and out.exists():
        return f"unchanged ({old.get('version')}): skipped"
    version, history, new = next_history(work, old, fp, today, out)
    parts = render(work, d, m, tr, scheme)
    cj = outdir / "covers" / f"{work}.jpg"; cover(work, spec, d, scheme, cj)
    if new:
        history.append({"version": version, "what": change(out, parts, bool(history))})
    colo = colophon(wd, work, spec["extent"].lower() if spec["extent"].startswith("All") else "the whole work",
                    fp, version[:10], tr["id"] if tr else None, is_draft(d), history)
    title = m.get("title").split(":")[0]
    package(out, title, parts, cj, f"{title}: cover", fonts_ttf(), colo, version, d["work"]["lang_html"],
            byline=f"{m.get('author')}. {spec['extent']}, in {spec.get('lang') or d['work']['lang_name']} with English.")
    idx[work] = {"fp": fp, "build_fp": bfp, "version": version, "file": out.name, "title": title, "lines": len(d["lines"]),
                 "translation": tr["id"] if tr else None, "parts": len(parts), "history": history}
    idx_p.write_text(json.dumps(idx, indent=1, ensure_ascii=False))
    return f"built {version}: {len(d['lines'])} lines, {len(parts)} parts, translation {tr['id'] if tr else 'none'}"
