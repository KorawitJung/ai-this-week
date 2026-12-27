# Agent rules

`README.md`: how clips, the daily job and the site fit. Clip rules: `.claude/skills/ai-news-clips/SKILL.md`; style: `docs/clip-style.md`. The weekly Top 5 stopped on 2026-12-14 (owner): don't draft one unless the owner asks. The Top 5 rows below apply if it comes back.

| Rule | What enforces it |
|---|---|
| Publish only real data. When the news archive fails, stop and write nothing. Never fill a gap with sample or remembered data. | `collect.py` exits 1 on `SourceError`. Tests: `test_a_failing_archive_writes_nothing`, `test_a_failing_trends_feed_only_warns_and_invents_nothing`. |
| Numbers on the site are counted by code. AI writes only `content/top5/*.json` and `content/clips/*.json`. | `weekly.py` computes every figure; the site reads only those files. |
| A Top 5 reaches the site only through a merged pull request. Never push to `main` from a routine; never merge without the owner saying so in chat. | Routine prompt; judgment. |
| Every Top 5 link is a headline from that week; text fits the slide limits; no Thai politics or lottery; money talk needs `"money": true`. | `check_top5.py` (PR check and every build). Test: `test_bad_top5_is_refused`. |
| News clips follow every rule in `.claude/skills/ai-news-clips/SKILL.md`. Clips before 2026-12-19 are frozen. API keys come from `.env` or the environment only. | `make_clip.py check` (PR check), `render` length limits. Tests: `tests/test_clip.py`. |
| A clip goes to YouTube only after its PR is merged; the owner's ผ่าน means merge and upload at once, as public, from the main checkout only (its record stops a second upload). The nightly queue only catches what is left. Steps: `docs/youtube-upload.md`. | `upload_youtube.py` (`require_merged`, `--privacy`). Tests: `tests/test_youtube.py`. |
| A clip goes to Instagram only after its PR is merged; the owner's ผ่าน in chat means post it at once too, unless they say to leave it out (owner, 2026-12-28). A clip passed before that date needs the owner to name it. A post is public at once and the API cannot delete it. Steps: `docs/instagram-upload.md`. | `post_instagram.py` (`require_merged`, `on_account`); waiting for ผ่าน is judgment. Tests: `tests/test_instagram.py`. |
| Thai trending searches on a blocked topic never leave the repository. | `build_site.public_trends`. Test: `test_good_top5_passes_and_reaches_the_site`. |
| A change to a data file's shape changes its readers in the same commit: `web/app.js`, `web/carousel.html`, and the README table (AI tool radar reads `headlines.json` and `thai-trends.json`). | Judgment. |
| After a UI change, look at the page at 375, 820 and 1440 px wide, and render the carousel. | Judgment. |
| Keep `routine/top5-prompt.md` in step with the routine on claude.ai, which is off. | Judgment. |
| A change to how clips are made or published updates `docs/*.svg`, `docs/clip-workflow.md`, the README and the skill in the same PR. | Judgment. |

Run before you push:

```bash
pytest -q tests
python pipeline/check_top5.py
python pipeline/make_clip.py check
```
