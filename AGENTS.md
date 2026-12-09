# Agent rules

Read `README.md` for how the pipeline, the routine and the site fit together.

| Rule | What enforces it |
|---|---|
| Publish only real data. When the news archive fails, stop and write nothing. Never fill a gap with sample or remembered data. | `collect.py` exits 1 on `SourceError`. Tests: `test_a_failing_archive_writes_nothing`, `test_a_failing_trends_feed_only_warns_and_invents_nothing`. |
| Numbers on the site are counted by code. AI writes only `content/top5/*.json`. | `weekly.py` computes every figure; the site reads only those files. |
| A Top 5 reaches the site only through a merged pull request. Never push to `main` from a routine, never merge without the owner saying so in chat. | Routine prompt; judgment. |
| Every Top 5 link is a headline from that week; text fits the slide limits; no Thai politics or lottery; money talk needs `"money": true`. | `check_top5.py` (runs in the PR check and before every build). Tests: `test_bad_top5_is_refused`. |
| A news clip uses the dashboard's checked Thai brief, never new text. Every image has a fixed label by kind (`ภาพจากแหล่งข่าว`, `ภาพสร้างด้วย AI`), a credit and a licence, and `clips/<id>/sources.json` sits beside the MP4. A clip goes public only through a merged pull request. API keys come from the environment only. | `make_clip.py check` (runs in the PR check). Tests: `tests/test_clip.py`. |
| Thai trending searches on a blocked topic never leave the repository. | `build_site.public_trends`. Test: `test_good_top5_passes_and_reaches_the_site`. |
| A change to a data file's shape changes the readers in the same commit: `web/app.js`, `web/carousel.html`, and the README table (AI tool radar reads `headlines.json` and `thai-trends.json`). | Judgment. |
| After a UI change, look at the page at 375, 820 and 1440 px wide, and render the carousel. | Judgment. |
| Keep `routine/top5-prompt.md` in step with the routine on claude.ai. | Judgment. |

Run before you push:

```bash
pytest -q tests
python pipeline/check_top5.py
python pipeline/make_clip.py check
```
