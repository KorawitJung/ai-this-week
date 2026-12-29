"""Daily step 1: gather headlines and Thai trending searches into clean, reusable JSON files.

    python pipeline/collect.py

Writes
  data/headlines.json     every AI Daily headline of the last HEADLINE_DAYS days, one entry per link
  data/trends/<day>.json  today's Google Trending snapshot for Thailand (committed, so history builds up)
  data/thai-trends.json   every trending search we have, one entry per day and term

Headlines are required: if the archive can't be read, nothing is written and the step fails.
The trending feed is a bonus: if it fails, the step warns and keeps the snapshots it already has.
Nothing is ever made up to fill a gap.
"""

from __future__ import annotations

import csv
import io
import sys
import xml.etree.ElementTree as ET
from datetime import timedelta

from common import (SourceError, bkk_date, compile_words, fetch_bytes, fetch_json, find_words,
                    read_json, today_bkk, utf8_output, write_json)
from config import (AI_WORDS, ARCHIVE_API, BLOCKED_WORDS, CATEGORIES, DATA, HEADLINE_DAYS,
                    TREND_DAYS, TRENDS_DIR, TRENDS_HISTORY_CSV, TRENDS_RSS)

AI_RE = compile_words(AI_WORDS)
BLOCKED_RE = compile_words(BLOCKED_WORDS)
HT = "{https://trends.google.com/trending/rss}"


# --------------------------------------------------------------------------- headlines

def collect_headlines(today) -> dict:
    index = fetch_json(f"{ARCHIVE_API}/days.json")
    first = (today - timedelta(days=HEADLINE_DAYS)).isoformat()
    days = sorted(d["date"] for d in index.get("days", []) if d.get("date", "") >= first)
    if not days:
        raise SourceError("the archive lists no days in range")

    by_url: dict[str, dict] = {}
    for day in days:
        page = fetch_json(f"{ARCHIVE_API}/days/{day}.json")
        briefs = {b.get("url"): b for b in page.get("brief", []) if b.get("url")}
        for link in page.get("links", []):
            url, title = link.get("url"), (link.get("title") or "").strip()
            if not url or not title:
                continue
            entry = {
                "date": bkk_date(link.get("published")) or day,
                "title": title,
                "source": link.get("source") or "",
                "category": link.get("category") if link.get("category") in CATEGORIES else "General",
                "coverage": int(link.get("coverage") or 1),
                "url": url,
            }
            brief = briefs.get(url)
            if brief:
                entry["brief"] = {k: brief.get(k, "") for k in ("title_th", "summary_th", "title_en", "summary_en")}
                entry["brief_day"] = day
            old = by_url.get(url)
            if old is None:
                by_url[url] = entry
            else:  # seen on an earlier day: keep the first date, the widest coverage and any brief
                old["coverage"] = max(old["coverage"], entry["coverage"])
                if "brief" in entry and "brief" not in old:
                    old["brief"], old["brief_day"] = entry["brief"], entry["brief_day"]

    items = sorted(by_url.values(), key=lambda e: (e["date"], e["title"]), reverse=True)
    return {
        "generated": today.isoformat(),
        "source": ARCHIVE_API,
        "days_read": days,
        "count": len(items),
        "headlines": items,
    }


# --------------------------------------------------------------------------- trends

def parse_traffic(text: str) -> int:
    digits = "".join(ch for ch in (text or "") if ch.isdigit())
    mult = 1000 if "K" in (text or "").upper() else 1
    return int(digits) * mult if digits else 0


def parse_rss(raw: bytes) -> list[dict]:
    try:
        root = ET.fromstring(raw)
    except ET.ParseError as exc:
        raise SourceError(f"trending feed is not XML: {exc}") from exc
    rows = []
    for item in root.iter("item"):
        term = (item.findtext("title") or "").strip()
        if not term:
            continue
        news = item.find(f"{HT}news_item")
        rows.append({
            "term": term,
            "traffic": parse_traffic(item.findtext(f"{HT}approx_traffic") or ""),
            "news_title": (news.findtext(f"{HT}news_item_title") or "").strip() if news is not None else "",
            "news_url": (news.findtext(f"{HT}news_item_url") or "").strip() if news is not None else "",
        })
    if not rows:
        raise SourceError("trending feed has no items")
    rows.sort(key=lambda r: -r["traffic"])
    for i, r in enumerate(rows, 1):
        r["rank"] = i
    return rows


def read_history_csv(raw: bytes) -> list[dict]:
    rows = []
    for r in csv.DictReader(io.StringIO(raw.decode("utf-8-sig"))):
        day = bkk_date(r.get("fetched_at"))
        if day and r.get("term"):
            rows.append({"date": day, "term": r["term"].strip(), "traffic": int(float(r.get("traffic") or 0)),
                         "news_title": r.get("news_title", ""), "news_url": r.get("news_url", "")})
    return rows


def tag(row: dict) -> dict:
    row["ai_words"] = find_words(AI_RE, row["term"], row.get("news_title"))
    row["blocked"] = bool(find_words(BLOCKED_RE, row["term"], row.get("news_title")))
    return row


def merge_trends(today, rows: list[dict]) -> dict:
    first = (today - timedelta(days=TREND_DAYS)).isoformat()
    best: dict[tuple[str, str], dict] = {}
    for r in rows:
        if r["date"] < first:
            continue
        key = (r["date"], r["term"].lower())
        if key not in best or r["traffic"] > best[key]["traffic"]:
            best[key] = {k: r.get(k, "") for k in ("date", "term", "traffic", "news_title", "news_url")}
    items = sorted((tag(r) for r in best.values()), key=lambda r: -r["traffic"])
    items.sort(key=lambda r: r["date"], reverse=True)  # newest day first, biggest search first within a day
    return {"generated": today.isoformat(), "count": len(items), "days": sorted({r["date"] for r in items}),
            "trends": items}


def collect_trends(today) -> tuple[dict | None, dict, list[str]]:
    warnings, rows = [], []
    snapshot = None
    try:
        snapshot = {"date": today.isoformat(), "items": parse_rss(fetch_bytes(TRENDS_RSS))}
    except SourceError as exc:
        warnings.append(f"Google Trending feed skipped today: {exc}")
    try:
        rows += read_history_csv(fetch_bytes(TRENDS_HISTORY_CSV))
    except SourceError as exc:
        warnings.append(f"thai-trends-dashboard history skipped: {exc}")
    for path in sorted(TRENDS_DIR.glob("*.json")):
        snap = read_json(path)
        rows += [{**i, "date": snap["date"]} for i in snap.get("items", [])]
    if snapshot:
        rows += [{**i, "date": snapshot["date"]} for i in snapshot["items"]]
    return snapshot, merge_trends(today, rows), warnings


def main() -> int:
    today = today_bkk()
    try:
        headlines = collect_headlines(today)
    except SourceError as exc:
        print(f"::error::Headlines could not be read, so nothing was written. {exc}")
        return 1
    snapshot, trends, warnings = collect_trends(today)

    write_json(DATA / "headlines.json", headlines, compact=True)
    if snapshot:
        write_json(TRENDS_DIR / f"{snapshot['date']}.json", snapshot)
    write_json(DATA / "thai-trends.json", trends, compact=True)
    for w in warnings:
        print(f"::warning::{w}")
    print(f"headlines: {headlines['count']} from {len(headlines['days_read'])} days; "
          f"trending searches: {trends['count']} over {len(trends['days'])} days")
    return 0


if __name__ == "__main__":
    utf8_output()
    sys.exit(main())
