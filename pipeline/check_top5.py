"""Check a Top 5 file before a person reviews it, and again before the site shows it.

    python pipeline/check_top5.py content/top5/2026-11-29.json [...]

The Top 5 is written by AI from untrusted news text, so this check is strict:
  - exactly five items, each with Thai and English text that fits on a carousel slide
  - every link is a headline that AI Daily actually carried that week
  - no blocked topic (Thai politics, lottery), and money talk only with "money": true,
    which puts a warning on the site and the slide
Exit code 1 lists every problem found.
"""

from __future__ import annotations

import re
import sys
from datetime import date, timedelta
from pathlib import Path

from common import compile_words, find_words, read_json, week_days, utf8_output
from config import BLOCKED_WORDS, CONTENT, DATA, MONEY_WORDS

BLOCKED_RE = compile_words(BLOCKED_WORDS)
MONEY_RE = compile_words(MONEY_WORDS)
FILE_RE = re.compile(r"\d{4}-\d{2}-\d{2}\.json")

# Lengths are in characters and come from what fits on a 1080x1350 slide at the slide's type size.
TOP_LIMITS = {"cover_th": 70, "cover_en": 90, "intro_th": 280, "intro_en": 340}
ITEM_LIMITS = {"title_th": 70, "title_en": 90, "what_th": 260, "what_en": 320, "why_th": 200, "why_en": 260}
TERM_LIMITS = {"word": 30, "th": 150, "en": 180}
ITEM_KEYS = set(ITEM_LIMITS) | {"links", "money", "term"}
TOP_KEYS = set(TOP_LIMITS) | {"week_start", "items", "written_by", "written_at"}


def _text_problems(where: str, obj: dict, limits: dict[str, int], required: bool = True) -> list[str]:
    out = []
    for key, limit in limits.items():
        val = obj.get(key)
        if val is None and not required:
            continue
        if not isinstance(val, str) or not val.strip():
            out.append(f"{where}: {key} is missing or empty")
        elif len(val) > limit:
            out.append(f"{where}: {key} has {len(val)} characters, the limit is {limit}")
        elif "<" in val or "http" in val:
            out.append(f"{where}: {key} must be plain text without HTML or links")
    return out


def shape_problems(top: dict, name: str) -> list[str]:
    """Checks that need nothing but the file. The site build runs these too."""
    if not isinstance(top, dict):
        return [f"{name}: not a JSON object"]
    out = [f"{name}: unknown field {k}" for k in sorted(set(top) - TOP_KEYS)]
    ws = top.get("week_start", "")
    try:
        start = date.fromisoformat(ws)
        if start.weekday() != 6:
            out.append(f"{name}: week_start {ws} is not a Sunday")
        if FILE_RE.fullmatch(Path(name).name) and Path(name).stem != ws:
            out.append(f"{name}: week_start {ws} does not match the file name")
    except (TypeError, ValueError):
        out.append(f"{name}: week_start must be a date like 2026-11-29")
    out += _text_problems(name, top, {"cover_th": 70, "cover_en": 90})
    out += _text_problems(name, top, {"intro_th": 280, "intro_en": 340}, required=False)

    items = top.get("items")
    if not isinstance(items, list) or len(items) != 5:
        return out + [f"{name}: items must be a list of exactly 5"]
    seen_links: set[str] = set()
    for i, item in enumerate(items, 1):
        where = f"{name} item {i}"
        if not isinstance(item, dict):
            out.append(f"{where}: not an object")
            continue
        out += [f"{where}: unknown field {k}" for k in sorted(set(item) - ITEM_KEYS)]
        out += _text_problems(where, item, ITEM_LIMITS)
        links = item.get("links")
        if not isinstance(links, list) or not 1 <= len(links) <= 2 or not all(
                isinstance(u, str) and u.startswith("https://") for u in links):
            out.append(f"{where}: links must be 1 or 2 https URLs")
        else:
            dup = seen_links & set(links)
            if dup:
                out.append(f"{where}: link already used by an earlier item")
            seen_links |= set(links)
        if not isinstance(item.get("money", False), bool):
            out.append(f"{where}: money must be true or false")
        if "term" in item:
            term = item["term"]
            if not isinstance(term, dict) or set(term) - set(TERM_LIMITS):
                out.append(f"{where}: term must have only word, th and en")
            else:
                out += _text_problems(f"{where} term", term, TERM_LIMITS)

        texts = [v for k, v in item.items() if isinstance(v, str)]
        if isinstance(item.get("term"), dict):
            texts += [v for v in item["term"].values() if isinstance(v, str)]
        blocked = find_words(BLOCKED_RE, *texts)
        if blocked:
            out.append(f"{where}: mentions a topic kept off the site ({', '.join(blocked)})")
        money = find_words(MONEY_RE, *texts)
        if money and item.get("money") is not True:
            out.append(f"{where}: talks about money ({', '.join(money)}), so it needs \"money\": true for the warning")
    blocked_top = find_words(BLOCKED_RE, *(str(top.get(k, "")) for k in TOP_LIMITS))
    if blocked_top:
        out.append(f"{name}: cover or intro mentions a topic kept off the site ({', '.join(blocked_top)})")
    return out


def link_problems(top: dict, name: str, headlines: list[dict]) -> list[str]:
    """Every link must be a headline AI Daily carried that week (a day either side allowed for time zones)."""
    try:
        start = date.fromisoformat(top["week_start"])
    except (KeyError, TypeError, ValueError):
        return []
    days = set(week_days(start)) | {(start - timedelta(days=1)).isoformat(), (start + timedelta(days=7)).isoformat()}
    known = {h["url"] for h in headlines if h["date"] in days}
    in_window = any(h["date"] <= start.isoformat() for h in headlines)
    if not in_window:
        return [f"{name}: data/headlines.json no longer reaches week {start}, so links can't be checked"]
    out = []
    for i, item in enumerate(top.get("items") or [], 1):
        for url in (item.get("links") or []) if isinstance(item, dict) else []:
            if url not in known:
                out.append(f"{name} item {i}: {url[:80]} is not a headline from that week")
    return out


def check_file(path: Path, headlines: list[dict]) -> list[str]:
    top = read_json(path)
    return shape_problems(top, str(path)) + link_problems(top, str(path), headlines)


def main(argv: list[str]) -> int:
    paths = [Path(a) for a in argv] or sorted(CONTENT.glob("*.json"))
    headlines = (read_json(DATA / "headlines.json") or {}).get("headlines", [])
    problems = []
    for p in paths:
        problems += check_file(p, headlines)
    for msg in problems:
        print(f"::error::{msg}")
    if not problems:
        print(f"OK: {len(paths)} Top 5 file(s) pass")
    return 1 if problems else 0


if __name__ == "__main__":
    utf8_output()
    sys.exit(main(sys.argv[1:]))
