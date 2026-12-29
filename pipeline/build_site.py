"""Daily step 3: put the website together in site/.

    python pipeline/build_site.py

Copies web/ and writes
  site/data/index.json            the list of weeks the site can show
  site/data/weeks/<sunday>.json   each week's numbers, plus its Top 5 when one has been approved
  site/data/headlines.json        clean daily headlines (also read by other projects, e.g. AI tool radar)
  site/data/thai-trends.json      Thai trending searches with AI tags (same)

A Top 5 reaches the site only from content/top5/ on the main branch, which means a person merged it.
A file that fails the shape check stops the build, so a broken draft can never go live.
"""

from __future__ import annotations

import shutil
import sys

from check_top5 import shape_problems
from common import read_json, today_bkk, utf8_output, week_start, write_json
from config import CONTENT, DATA, ROOT, SITE, WEB, WEEKS_DIR


def public_trends(raw: dict) -> dict:
    """Blocked topics never leave the repository."""
    keep = [t for t in raw.get("trends", []) if not t.get("blocked")]
    return {**raw, "count": len(keep), "trends": [{k: v for k, v in t.items() if k != "blocked"} for t in keep]}


def main() -> int:
    weeks = {p.stem: read_json(p) for p in sorted(WEEKS_DIR.glob("*.json"))}
    if not weeks:
        print("::error::No weekly numbers in data/weeks. Run pipeline/weekly.py first.")
        return 1

    tops, problems = {}, []
    for path in sorted(CONTENT.glob("*.json")):
        top = read_json(path)
        found = shape_problems(top, str(path.relative_to(ROOT)))
        problems += found
        if not found:
            tops[top["week_start"]] = top
    if problems:
        for p in problems:
            print(f"::error::{p}")
        return 1

    if SITE.exists():
        shutil.rmtree(SITE)
    shutil.copytree(WEB, SITE)
    (SITE / ".nojekyll").write_text("")

    index = []
    for ws, week in sorted(weeks.items(), reverse=True):
        top = tops.get(ws)
        out = {**week, "top5": top}
        write_json(SITE / "data" / "weeks" / f"{ws}.json", out, compact=True)
        index.append({
            "week_start": ws, "week_end": week["week_end"], "complete": week["complete"],
            "total": week["total"], "has_top5": bool(top),
            "cover_th": top["cover_th"] if top else "", "cover_en": top["cover_en"] if top else "",
        })
    current = week_start(today_bkk()).isoformat()
    with_top5 = [w["week_start"] for w in index if w["has_top5"]]
    complete = [w["week_start"] for w in index if w["complete"]]
    write_json(SITE / "data" / "index.json", {
        "built": today_bkk().isoformat(),
        "current_week": current if current in weeks else None,
        "default_week": (with_top5 or complete or [index[0]["week_start"]])[0],
        "weeks": index,
    })
    shutil.copy(DATA / "headlines.json", SITE / "data" / "headlines.json")
    carousel = ROOT / "carousel"
    if carousel.exists():  # slides rendered on earlier runs; render_carousel.py adds new ones
        shutil.copytree(carousel, SITE / "carousel")
    write_json(SITE / "data" / "thai-trends.json", public_trends(read_json(DATA / "thai-trends.json") or {}), compact=True)
    print(f"site/: {len(index)} weeks, Top 5 for {', '.join(with_top5) or 'none yet'}")
    return 0


if __name__ == "__main__":
    utf8_output()
    sys.exit(main())
