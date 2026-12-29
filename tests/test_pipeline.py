"""End-to-end tests of the pipeline on a tiny fake archive. No network."""

from __future__ import annotations

import copy
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

CODE = Path(__file__).resolve().parent.parent
PIPE = CODE / "pipeline"
sys.path.insert(0, str(PIPE))

WEEK = "2026-11-29"          # Sunday
TODAY = "2026-12-09"         # a Wednesday in the next week

RSS = """<?xml version="1.0" encoding="UTF-8"?>
<rss xmlns:ht="https://trends.google.com/trending/rss" version="2.0"><channel>
<item><title>chatgpt</title><ht:approx_traffic>2000+</ht:approx_traffic>
  <ht:news_item><ht:news_item_title>OpenAI ships a new ChatGPT</ht:news_item_title><ht:news_item_url>https://example.com/a</ht:news_item_url></ht:news_item></item>
<item><title>เลือกตั้ง</title><ht:approx_traffic>5000+</ht:approx_traffic>
  <ht:news_item><ht:news_item_title>ข่าวการเมือง</ht:news_item_title><ht:news_item_url>https://example.com/b</ht:news_item_url></ht:news_item></item>
<item><title>weather</title><ht:approx_traffic>500+</ht:approx_traffic></item>
</channel></rss>"""

CSV = ('"fetched_at","rank","term","traffic_text","traffic","news_title","news_url"\n'
       '"2026-12-01T04:00:00Z",1,"nvidia","200+",200,"Nvidia halts AI servers to Thailand","https://example.com/n"\n'
       '"2026-12-01T04:00:00Z",2,"football","1000+",1000,"Match report","https://example.com/f"\n')


def headline(url, title, day, cat="Business", cov=1):
    return {"url": url, "title": title, "source": "Example", "category": cat,
            "published": f"{day}T05:00:00+00:00", "coverage": cov, "featured": False}


def make_archive(root: Path) -> Path:
    api = root / "archive"
    (api / "days").mkdir(parents=True)
    days = {
        "2026-11-24": [headline("https://e.com/old1", "Nvidia earnings beat", "2026-11-24", "Chips & Hardware")],
        "2026-11-30": [headline("https://e.com/1", "OpenAI launches a model", "2026-11-30", "Products", 3),
                       headline("https://e.com/2", "Anthropic IPO is the biggest ever", "2026-11-30", "Business", 5)],
        "2026-12-01": [headline("https://e.com/3", "Google Gemini update for encryption fans", "2026-12-01", "Models & Research"),
                       headline("https://e.com/2", "Anthropic IPO is the biggest ever", "2026-11-30", "Business", 7)],
        "2026-12-02": [headline("https://e.com/4", "Instagram labels AI images", "2026-12-02", "Products"),
                       headline("https://e.com/5", "Thai deepfake scam warning", "2026-12-02", "Thailand"),
                       headline("https://e.com/6", "Chips go to ASEAN", "2026-12-02", "Chips & Hardware")],
        "2026-12-08": [headline("https://e.com/7", "This week story", "2026-12-08")],
    }
    index = {"days": [{"date": d} for d in sorted(days, reverse=True)]}
    (api / "days.json").write_text(json.dumps(index))
    for d, links in days.items():
        page = {"date": d, "links": links, "brief": []}
        if d == "2026-12-01":
            page["brief"] = [{"url": "https://e.com/2", "title_th": "Anthropic เข้าตลาดหุ้น", "summary_th": "สรุป",
                              "title_en": "Anthropic IPO", "summary_en": "Summary"}]
        (api / "days" / f"{d}.json").write_text(json.dumps(page))
    return api


@pytest.fixture()
def env(tmp_path):
    api = make_archive(tmp_path)
    (tmp_path / "rss.xml").write_text(RSS, encoding="utf-8")
    (tmp_path / "hist.csv").write_text(CSV, encoding="utf-8")
    root = tmp_path / "root"
    (root / "content" / "top5").mkdir(parents=True)
    e = {**os.environ, "AITW_ROOT": str(root), "AITW_TODAY": TODAY, "AITW_ARCHIVE_API": str(api),
         "AITW_TRENDS_RSS": str(tmp_path / "rss.xml"), "AITW_TRENDS_CSV": str(tmp_path / "hist.csv"),
         "PYTHONIOENCODING": "cp1252"}   # a Windows console: each step must print Thai anyway
    return root, e, tmp_path


def run(step, e, *args):
    return subprocess.run([sys.executable, str(PIPE / step), *args], env=e, capture_output=True, text=True, encoding="utf-8")


def good_top5():
    def item(i, url, money=False):
        return {"title_th": f"เรื่องที่ {i}", "title_en": f"Story {i}", "what_th": "เกิดอะไรขึ้น", "what_en": "What happened",
                "why_th": "ทำไมสำคัญ", "why_en": "Why it matters", "links": [url], "money": money}
    items = [item(1, "https://e.com/1"), item(2, "https://e.com/3"), item(3, "https://e.com/4"),
             item(4, "https://e.com/5"), item(5, "https://e.com/6")]
    items[0]["term"] = {"word": "LLM", "th": "โมเดลภาษา", "en": "Language model"}
    return {"week_start": WEEK, "cover_th": "ปก", "cover_en": "Cover", "items": items}


def full_run(root, e):
    for step in ("collect.py", "weekly.py", "build_site.py"):
        r = run(step, e)
        assert r.returncode == 0, r.stdout + r.stderr


def test_collect_writes_clean_headlines_and_tags_trends(env):
    root, e, _ = env
    r = run("collect.py", e)
    assert r.returncode == 0, r.stdout + r.stderr
    h = json.loads((root / "data" / "headlines.json").read_text(encoding="utf-8"))
    urls = [x["url"] for x in h["headlines"]]
    assert len(urls) == len(set(urls)), "a link seen on two days must appear once"
    ipo = next(x for x in h["headlines"] if x["url"] == "https://e.com/2")
    assert ipo["coverage"] == 7 and ipo["date"] == "2026-11-30" and ipo["brief"]["title_th"]
    t = json.loads((root / "data" / "thai-trends.json").read_text(encoding="utf-8"))["trends"]
    by_term = {x["term"]: x for x in t}
    assert by_term["chatgpt"]["ai_words"] and by_term["nvidia"]["ai_words"]
    assert by_term["เลือกตั้ง"]["blocked"] is True
    assert not by_term["football"]["ai_words"]
    assert (root / "data" / "trends" / f"{TODAY}.json").exists()


def test_a_failing_archive_writes_nothing(env):
    root, e, tmp = env
    e = {**e, "AITW_ARCHIVE_API": str(tmp / "missing")}
    r = run("collect.py", e)
    assert r.returncode == 1
    assert not (root / "data").exists()


def test_a_failing_trends_feed_only_warns_and_invents_nothing(env):
    root, e, tmp = env
    e = {**e, "AITW_TRENDS_RSS": str(tmp / "missing.xml")}
    r = run("collect.py", e)
    assert r.returncode == 0 and "::warning::" in r.stdout
    assert not (root / "data" / "trends").exists() or not list((root / "data" / "trends").glob("*.json"))
    terms = {x["term"] for x in json.loads((root / "data" / "thai-trends.json").read_text(encoding="utf-8"))["trends"]}
    assert "chatgpt" not in terms and "nvidia" in terms


def test_weekly_counts_match_the_headlines(env):
    root, e, _ = env
    run("collect.py", e)
    assert run("weekly.py", e).returncode == 0
    w = json.loads((root / "data" / "weeks" / f"{WEEK}.json").read_text(encoding="utf-8"))
    assert w["total"] == 6 and w["complete"] is True
    assert sum(d["total"] for d in w["by_day"]) == w["total"]
    assert w["total_last"] == 1
    names = {p["name"]: p for p in w["players"]}
    assert names["Anthropic"]["this"] == 1 and names["Google"]["this"] == 1
    assert [x["term"] for x in w["thai_trends"]["ai_touched"]] == ["nvidia"]
    assert w["top_stories"][0]["url"] == "https://e.com/2"
    current = json.loads((root / "data" / "weeks" / "2026-12-06.json").read_text(encoding="utf-8"))
    assert current["complete"] is False


def test_good_top5_passes_and_reaches_the_site(env):
    root, e, _ = env
    (root / "content" / "top5" / f"{WEEK}.json").write_text(json.dumps(good_top5(), ensure_ascii=False), encoding="utf-8")
    full_run(root, e)
    r = run("check_top5.py", e)
    assert r.returncode == 0, r.stdout
    site = root / "site"
    week = json.loads((site / "data" / "weeks" / f"{WEEK}.json").read_text(encoding="utf-8"))
    assert week["top5"]["cover_en"] == "Cover"
    index = json.loads((site / "data" / "index.json").read_text(encoding="utf-8"))
    assert index["default_week"] == WEEK and index["current_week"] == "2026-12-06"
    public = json.loads((site / "data" / "thai-trends.json").read_text(encoding="utf-8"))["trends"]
    assert all("เลือกตั้ง" != t["term"] for t in public), "blocked topics never reach the site"
    assert (site / "index.html").exists() and (site / "carousel.html").exists()


@pytest.mark.parametrize("change, expect", [
    (lambda t: t["items"].pop(), "exactly 5"),
    (lambda t: t["items"][1].update(links=["https://e.com/not-real"]), "not a headline from that week"),
    (lambda t: t["items"][1].update(links=["https://e.com/old1"]), "not a headline from that week"),
    (lambda t: t["items"][2].update(why_th="เรื่องนี้เกี่ยวกับการเลือกตั้ง"), "kept off the site"),
    (lambda t: t["items"][3].update(what_en="Its stock jumped 10%"), "needs \"money\": true"),
    (lambda t: t["items"][0].update(title_th="ก" * 71), "limit is 70"),
    (lambda t: t["items"][0].update(what_en="<b>bold</b>"), "plain text"),
    (lambda t: t.update(week_start="2026-11-30"), "not a Sunday"),
    (lambda t: t["items"][4].update(links=["https://e.com/1"]), "already used"),
])
def test_bad_top5_is_refused(env, change, expect):
    root, e, _ = env
    run("collect.py", e)
    top = copy.deepcopy(good_top5())
    change(top)
    path = root / "content" / "top5" / f"{WEEK}.json"
    path.write_text(json.dumps(top, ensure_ascii=False), encoding="utf-8")
    r = run("check_top5.py", e, str(path))
    assert r.returncode == 1 and expect in r.stdout, r.stdout


def test_money_story_with_the_flag_passes(env):
    root, e, _ = env
    run("collect.py", e)
    top = good_top5()
    top["items"][3].update(what_en="Its stock jumped 10%", money=True)
    path = root / "content" / "top5" / f"{WEEK}.json"
    path.write_text(json.dumps(top, ensure_ascii=False), encoding="utf-8")
    assert run("check_top5.py", e, str(path)).returncode == 0


def test_the_build_refuses_a_broken_top5(env):
    root, e, _ = env
    top = good_top5()
    top["items"] = top["items"][:3]
    (root / "content" / "top5" / f"{WEEK}.json").write_text(json.dumps(top))
    run("collect.py", e)
    run("weekly.py", e)
    r = run("build_site.py", e)
    assert r.returncode == 1 and not (root / "site").exists()


def test_the_real_first_draft_passes_the_shape_check():
    from check_top5 import shape_problems
    for path in sorted((CODE / "content" / "top5").glob("*.json")):
        assert shape_problems(json.loads(path.read_text(encoding="utf-8")), str(path)) == []


def test_word_matching_is_whole_word_for_latin_and_anywhere_for_thai():
    from common import compile_words, find_words
    rx = compile_words(["ai", "meta", "เอไอ"])
    assert find_words(rx, "Metal prices rise", "said the chair") == []
    assert find_words(rx, "Meta's new AI", "ข่าวเอไอวันนี้") == ["ai", "meta", "เอไอ"]
