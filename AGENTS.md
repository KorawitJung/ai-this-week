# Agent rules

Read `README.md` for how the clips, the daily job and the site fit together. The weekly Top 5 stopped on 2026-12-14 (owner): don't draft one unless the owner asks. The Top 5 rules below apply if it comes back. Before writing a clip spec or changing `pipeline/clip.html`, read `docs/clip-style.md`.

| Rule | What enforces it |
|---|---|
| Publish only real data. When the news archive fails, stop and write nothing. Never fill a gap with sample or remembered data. | `collect.py` exits 1 on `SourceError`. Tests: `test_a_failing_archive_writes_nothing`, `test_a_failing_trends_feed_only_warns_and_invents_nothing`. |
| Numbers on the site are counted by code. AI writes only `content/top5/*.json` and `content/clips/*.json`. | `weekly.py` computes every figure; the site reads only those files. |
| A Top 5 reaches the site only through a merged pull request. Never push to `main` from a routine, never merge without the owner saying so in chat. | Routine prompt; judgment. |
| Every Top 5 link is a headline from that week; text fits the slide limits; no Thai politics or lottery; money talk needs `"money": true`. | `check_top5.py` (runs in the PR check and before every build). Tests: `test_bad_top5_is_refused`. |
| A news clip states only facts from the AI Daily brief and the headlines of the pages it cites, or, for a story the owner asks for by name, from the pages listed in `story.url` and `story.pages`; background the brief leaves out goes in `story.facts`, each with the page it was read on (owner, 2026-12-13). A clip runs 45 seconds or more, filled with that background and never with padding (`render` refuses a shorter one); its hook, cards, beats and takeaway are written in `content/clips/<id>.json` and approved by merging the pull request, like a Top 5. It has at least 10 images, taken from the news pages, Wikimedia Commons and YouTube cuts; the agent fills the count itself and never asks the owner to draw Gemini pictures (owner, 2026-12-11). Every image has a fixed label by kind (`ภาพจากแหล่งข่าว`, `ภาพสร้างด้วย AI`, `ภาพจาก Wikimedia Commons`, `อินโฟกราฟิกสร้างด้วย AI`, `วิดีโอสร้างด้วย AI`), a credit and a licence; a Commons file keeps its author and must be CC0, public domain, CC BY or CC BY-SA. A YouTube cut (`add-youtube`, 10 s at most) comes only from the official channels in `YT_CHANNELS`; under the standard licence it is allowed by the owner's decision of 2026-12-11, and the agent picks the cuts itself; the owner reviews them in the pull request (owner, 2026-12-11). When the owner waives the source rules for one clip, the spec records it in `media_exception`, which opens other YouTube channels and X posts (`add-x`) for that clip only (2026-12-13-6 is the first). A Gemini video is abstract, never realistic footage of the event, and keeps three review frames. References, credits and source labels go in `clips/<id>/comment.txt` (the first comment), never on screen and never in the caption (owner, 2026-12-14); a YouTube description keeps only the author credits that CC BY and CC BY-SA require; the clip shows only the Prompts with facts logo (owner, 2026-12-13), the `สร้างด้วย AI` labels on AI-made pictures and video, and one closing line saying they are not real footage. A clip ends on an A or B `question`, which the caption repeats. From 2026-12-14 a clip has 2 to 5 `topics` and one proof shot: an unedited screenshot of a page the story cites (`add-proof`), shown in the hook (owner, 2026-12-13). API keys come from `.env` or the environment only. | `make_clip.py check` (runs in the PR check). Tests: `tests/test_clip.py`. |
| A clip goes to YouTube only after its pull request is merged. The nightly queue on the owner's computer then uploads it as public (owner, 2026-12-13), so never upload it by hand as well. A manual upload happens only when the owner asks for it, and is private unless the owner names another setting in chat. Steps: `docs/youtube-upload.md`. | `upload_youtube.py` (`require_merged`, `--privacy`). Tests: `tests/test_youtube.py`. |
| A clip goes to Instagram only after its pull request is merged and only when the owner asks for that clip in chat. A post is public at once and the API cannot delete it. Steps: `docs/instagram-upload.md`. | `post_instagram.py` (`require_merged`, `on_account`); asking first is judgment. Tests: `tests/test_instagram.py`. |
| Thai trending searches on a blocked topic never leave the repository. | `build_site.public_trends`. Test: `test_good_top5_passes_and_reaches_the_site`. |
| A change to a data file's shape changes the readers in the same commit: `web/app.js`, `web/carousel.html`, and the README table (AI tool radar reads `headlines.json` and `thai-trends.json`). | Judgment. |
| After a UI change, look at the page at 375, 820 and 1440 px wide, and render the carousel. | Judgment. |
| Keep `routine/top5-prompt.md` in step with the routine on claude.ai, which is off. |
| A change to how clips are made or published updates the diagrams in `docs/*.svg`, `docs/clip-workflow.md` and the README in the same pull request. | Judgment. |

Run before you push:

```bash
pytest -q tests
python pipeline/check_top5.py
python pipeline/make_clip.py check
```
