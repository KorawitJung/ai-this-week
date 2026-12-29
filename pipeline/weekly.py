"""Daily step 2: count each week's numbers from the collected files. No AI writes any number here.

    python pipeline/weekly.py

Writes data/weeks/<sunday>.json for this week and last week. Older weeks keep the file they have,
because the headline window moves on and would leave them half counted.
"""

from __future__ import annotations

import re
import sys
from collections import Counter
from datetime import date, timedelta

from common import compile_words, read_json, today_bkk, utf8_output, week_days, week_start, write_json
from config import CATEGORIES, DATA, HEADLINE_DAYS, PLAYERS, WEEKS_DIR

PLAYER_RES = {name: compile_words(words) for name, words in PLAYERS.items()}
STOP = set("""
a an the and or but if of to in on at by for with from as is are was were be been being it its this that these those
into over under after before about than then so not no new says say said will would can could may might should just
how why what when where who whom which while more most less least very also up down out off again amid via vs per
you your we our they their he his she her them us i me my has have had do does did make makes made get gets use uses
first one two three four five six year years week weeks day days today now top big report reports according could
ai artificial intelligence news business access super amid inside launches launch unveils announces
""".split())
WORD_RE = re.compile(r"[A-Za-z][A-Za-z0-9\-']{2,}")
MAX_TOP = 12


def words(title: str) -> set[str]:
    return {w.lower().strip("'-") for w in WORD_RE.findall(title)} - STOP


def player_hits(title: str) -> list[str]:
    return [name for name, rx in PLAYER_RES.items() if rx.search(title)]


def headline_ref(h: dict) -> dict:
    ref = {k: h[k] for k in ("date", "title", "source", "category", "coverage", "url")}
    if "brief" in h:
        ref["title_th"] = h["brief"].get("title_th", "")
    return ref


def compute_week(start: date, headlines: list[dict], trends: list[dict], today: date) -> dict:
    days = week_days(start)
    prev_days = week_days(start - timedelta(days=7))
    this = [h for h in headlines if h["date"] in days]
    last = [h for h in headlines if h["date"] in prev_days]

    by_day = []
    for d in days:
        c = Counter(h["category"] for h in this if h["date"] == d)
        by_day.append({"date": d, "total": sum(c.values()), "counts": {k: c.get(k, 0) for k in CATEGORIES}})

    cat_this, cat_last = Counter(h["category"] for h in this), Counter(h["category"] for h in last)

    players = []
    for name in PLAYERS:
        hits = [h for h in this if name in player_hits(h["title"])]
        n_last = sum(1 for h in last if name in player_hits(h["title"]))
        if hits:
            best = max(hits, key=lambda h: (h["coverage"], "brief" in h, h["date"]))
            players.append({"name": name, "this": len(hits), "last": n_last, "top": headline_ref(best)})
    players.sort(key=lambda p: (-p["this"], p["name"]))

    w_this, w_last = Counter(), Counter()
    for h in this:
        w_this.update(words(h["title"]))
    for h in last:
        w_last.update(words(h["title"]))
    player_words = {w for ws in PLAYERS.values() for w in ws}
    rising = [
        {"word": w, "this": n, "last": w_last.get(w, 0)}
        for w, n in w_this.items()
        if n >= 4 and n >= 2 * (w_last.get(w, 0) + 1) and w not in player_words
    ]
    rising.sort(key=lambda r: (-(r["this"] - r["last"]), r["word"]))

    top_stories = sorted(this, key=lambda h: (-h["coverage"], "brief" not in h, h["date"]))[:MAX_TOP]

    week_trends = [t for t in trends if t["date"] in days and not t.get("blocked")]
    ai_trends = [t for t in week_trends if t.get("ai_words")]

    saturday = start + timedelta(days=6)
    return {
        "week_start": start.isoformat(),
        "week_end": saturday.isoformat(),
        "complete": today > saturday,
        "computed": today.isoformat(),
        "days_with_headlines": sum(1 for d in by_day if d["total"]),
        "total": len(this),
        "total_last": len(last),
        "sources": len({h["source"] for h in this}),
        "by_day": by_day,
        "by_category": [{"name": k, "this": cat_this.get(k, 0), "last": cat_last.get(k, 0)} for k in CATEGORIES],
        "players": players[:10],
        "rising_words": rising[:10],
        "top_stories": [headline_ref(h) for h in top_stories],
        "briefed": [headline_ref(h) for h in this if "brief" in h],
        "thai_trends": {
            "days_with_data": len({t["date"] for t in week_trends}),
            "searches": len(week_trends),
            "ai_touched": [{k: t[k] for k in ("date", "term", "traffic", "news_title", "news_url", "ai_words")}
                           for t in sorted(ai_trends, key=lambda t: -t["traffic"])],
            "top": [{k: t[k] for k in ("date", "term", "traffic")}
                    for t in sorted(week_trends, key=lambda t: -t["traffic"])[:10]],
        },
    }


def weeks_to_compute(today: date, existing: set[str], first_headline: str | None) -> list[date]:
    this_week = week_start(today)
    wanted = [this_week, this_week - timedelta(days=7)]
    if first_headline:  # fill weeks that have never been counted, if the window holds all of them
        start = week_start(date.fromisoformat(first_headline)) + timedelta(days=7)
        while start < wanted[-1]:
            if start.isoformat() not in existing:
                wanted.append(start)
            start += timedelta(days=7)
    return sorted(set(wanted))


def main() -> int:
    today = today_bkk()
    headlines = read_json(DATA / "headlines.json")
    if not headlines or not headlines.get("headlines"):
        print("::error::data/headlines.json is missing or empty. Run pipeline/collect.py first.")
        return 1
    trends = (read_json(DATA / "thai-trends.json") or {}).get("trends", [])
    items = headlines["headlines"]
    first = min(h["date"] for h in items)
    if first < (today - timedelta(days=HEADLINE_DAYS + 7)).isoformat():
        first = (today - timedelta(days=HEADLINE_DAYS)).isoformat()
    existing = {p.stem for p in WEEKS_DIR.glob("*.json")}
    for start in weeks_to_compute(today, existing, first):
        week = compute_week(start, items, trends, today)
        write_json(WEEKS_DIR / f"{start.isoformat()}.json", week)
        print(f"week {start}: {week['total']} headlines, {len(week['thai_trends']['ai_touched'])} AI-touched searches")
    return 0


if __name__ == "__main__":
    utf8_output()
    sys.exit(main())
