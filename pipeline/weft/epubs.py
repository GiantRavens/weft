"""The EPUB downloads a built site offers.

The EPUB exporter writes one file per finished major work, and per collection, into <build>/epub/, with an
index.json that records each file's version. This module reads that index for the pages: a work's page links its
own EPUB and any collection that holds it; the front page marks the works that have one and lists the collections.
A work with no EPUB gets nothing, and a file named in the index but missing on disk is not offered."""
from __future__ import annotations
import json
from pathlib import Path


def load(out_dir: Path) -> dict:
    p = out_dir / "epub" / "index.json"
    if not p.exists():
        return {}
    idx = json.loads(p.read_text())
    return {k: v for k, v in idx.items() if (out_dir / "epub" / v.get("file", "")).is_file()}


def _entry(v: dict) -> dict:
    return {"href": f"epub/{v['file']}", "version": v.get("version", ""), "title": v.get("name") or v.get("title") or "",
            # what the newest version changed; a book in its first version has nothing to say
            "what": (v.get("history") or [{}])[-1].get("what", "") if len(v.get("history") or []) > 1 else ""}


def for_work(out_dir: Path, work: str) -> dict | None:
    """{href, version, title, also: [{href, version, title}]} for a work's page, or None."""
    idx = load(out_dir)
    also = [_entry(v) for v in idx.values() if work in (v.get("members") or [])]
    if work not in idx and not also:
        return None
    e = _entry(idx[work]) if work in idx else {}
    e["also"] = also
    return e


def collections(out_dir: Path) -> list[dict]:
    return [dict(_entry(v), members=v["members"], lines=v.get("lines")) for v in load(out_dir).values() if v.get("members")]
