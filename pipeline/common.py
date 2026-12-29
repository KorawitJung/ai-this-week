"""Small helpers: fetching, week dates, word matching, JSON files."""

from __future__ import annotations

import json
import os
import re
import sys
import urllib.request
from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Any

from config import BKK, USER_AGENT


class SourceError(RuntimeError):
    """A source could not be read. The step stops and writes nothing."""


def utf8_output() -> None:
    """Print Thai on any console. Windows gives a script cp1252 when its output goes to a file or a pipe."""
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8")


def fetch_bytes(url: str) -> bytes:
    """Read a URL, or a local file when the setting is a path (tests and offline runs)."""
    if not re.match(r"https?://", url):
        path = Path(url)
        if not path.exists():
            raise SourceError(f"{url} does not exist")
        return path.read_bytes()
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(req, timeout=40) as res:
            return res.read()
    except Exception as exc:  # noqa: BLE001 - every network failure means the same thing here
        raise SourceError(f"could not read {url}: {exc}") from exc


def fetch_json(url: str) -> Any:
    try:
        return json.loads(fetch_bytes(url))
    except json.JSONDecodeError as exc:
        raise SourceError(f"{url} is not JSON: {exc}") from exc


def read_json(path: Path, default: Any = None) -> Any:
    if not path.exists():
        return default
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path: Path, data: Any, compact: bool = False) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(data, ensure_ascii=False, separators=(",", ":") if compact else None,
                      indent=None if compact else 1)
    path.write_text(text + "\n", encoding="utf-8")


def today_bkk() -> date:
    """Today in Bangkok. AITW_TODAY=YYYY-MM-DD pins it for tests."""
    pinned = os.environ.get("AITW_TODAY")
    return date.fromisoformat(pinned) if pinned else datetime.now(BKK).date()


def bkk_date(iso: str | None) -> str | None:
    """The Bangkok calendar day of an ISO timestamp, or None when it can't be read."""
    if not iso:
        return None
    try:
        dt = datetime.fromisoformat(iso.replace("Z", "+00:00"))
    except ValueError:
        return None
    if dt.tzinfo is None:
        return dt.date().isoformat()
    return dt.astimezone(BKK).date().isoformat()


def week_start(day: date) -> date:
    """The Sunday that starts the week holding `day`. Weeks run Sunday to Saturday, like AI Daily."""
    return day - timedelta(days=(day.weekday() + 1) % 7)


def week_days(start: date) -> list[str]:
    return [(start + timedelta(days=i)).isoformat() for i in range(7)]


def _pattern(word: str) -> str:
    # Latin words match whole words; Thai has no spaces between words, so it matches anywhere.
    escaped = re.escape(word.lower())
    return rf"(?<![a-z0-9]){escaped}(?![a-z0-9])" if re.search(r"[a-z]", word.lower()) else escaped


def compile_words(words: list[str]) -> re.Pattern[str]:
    return re.compile("|".join(_pattern(w) for w in sorted(words, key=len, reverse=True)), re.I)


def find_words(pattern: re.Pattern[str], *texts: str | None) -> list[str]:
    found: list[str] = []
    for text in texts:
        if text:
            found += [m.group(0).lower() for m in pattern.finditer(text)]
    return sorted(set(found))
