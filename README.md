# AI สัปดาห์นี้ · AI This Week

This repository makes two things:

- **News clips.** 9:16 reels of the day's AI stories, with a Thai voice, a Thai and English screen, and English and Mandarin audio tracks for YouTube, for the owner's channel **Prompts with facts** on YouTube Shorts and Instagram.
- **A website** in Thai and English that counts how much AI was in the news each week, who made it, and whether AI turned up in what Thailand searched on Google.

**Site:** https://korawitjung.github.io/ai-this-week/
**Studio (carousel slides and captions of past Top 5s, not linked from the site):** https://korawitjung.github.io/ai-this-week/studio.html

GitHub Actions does the daily work, so there is no server. Clips are made in Claude Code on the owner's computer, with the voice Long An Lu Feng (Qwen, read in chat) in Thai and the free Andrew voice (edge-tts) on the extra tracks.

## How it works

![System design: sources, the clip maker, one approval gate, and the three places work is published](docs/system-design.svg)

The daily job counts and publishes the site's numbers on its own. A clip is published only after the owner merges its pull request.

| When | Who | What |
|---|---|---|
| Every day 06:30 and 19:30 | `daily.yml` on GitHub | Reads the last 35 days of the [AI news archive](https://korawitjung.github.io/ai-news-archive-site/), today's Google Trending searches for Thailand, and the [thai-trends-dashboard](https://github.com/KorawitJung/thai-trends-dashboard) history. Counts the weeks, builds and publishes the site, and commits the day's data. |
| When the owner asks | Claude Code on the owner's computer | Makes 2 clips a day from the dashboard's articles and opens a pull request. The **Review** check runs the tests and the clip rules. |
| After watching the clips | The owner | Types `ผ่าน`, and the agent merges the pull request. |
| Every night at about 23:45 | Scheduled task on the owner's computer | Catches up: uploads any merged clip that isn't on YouTube yet, as a public Short, oldest first, with `cover.jpg` as the thumbnail. |
| When the owner approves a clip | `post_instagram.py` on the owner's computer | Posts that merged clip to Instagram as a public Reel. |

**The weekly Top 5 has stopped** (owner, 2026-12-14), and its Sunday routine is off. The published Top 5 for the week of 29 November stays on the site. The code that checks and shows a Top 5 is still here, and its prompt is in [`routine/top5-prompt.md`](routine/top5-prompt.md).

## News clips

![How a news clip is made, with each check and where a failed one goes back to](docs/clip-workflow.svg)

Each day the 2 strongest stories among all the [AI Daily](https://github.com/KorawitJung/ai-news-dashboard) dashboard articles, never one clipped before, become reels of 45 to 70 seconds. Run `/ai-news-clips` in Claude Code from this folder. Every clip rule is in `.claude/skills/ai-news-clips/SKILL.md`.

- **Claude Sonnet** writes each script, using only facts from the brief and the pages the clip cites.
- **Claude Opus** reads the sources for background, finds images on news pages, Wikimedia Commons and official YouTube channels (one agent per clip), then merges, checks and verifies.
- **`pipeline/make_clip.py`** cuts the Thai reading into lines, voices the extra tracks with Andrew, adds sound effects, and renders the clip, an English and a Mandarin audio track, cover, caption and first comment into `clips/<id>/`.
- **The owner** watches the clips and types `ผ่าน`. Claude then merges the pull request, uploads the clips to YouTube at once, attaches the English and Mandarin tracks in YouTube Studio, and posts the clips to Instagram.

A clip tells its story with one large picture or video at a time, with a motion graphic under it where one helps; the words are the Thai and English subtitles. Each has a cover drawn for it alone, with the story's name, and opens on it. Clips dated before 2026-12-28 are frozen; their history is in git.

Steps: `docs/clip-workflow.md`. Style: `docs/clip-style.md`.

### Where clips go

![How the nightly queue catches up on merged clips](docs/youtube-queue.svg)

- **YouTube.** Claude runs `upload_youtube.py` as soon as the owner approves; it uploads as public unless told otherwise. A nightly queue catches any clip left over, for example after the channel's daily limit. The queue needs the computer and the Claude app on, and its script is not in this repository. Details: `docs/youtube-upload.md`.
- **Instagram.** `pipeline/post_instagram.py` posts each clip right after the owner approves it, unless they say to leave it out. A post is public at once, and the script can't delete it. Details: `docs/instagram-upload.md`.

### Commands

The skill runs these for you:

```bash
python pipeline/make_clip.py stories                            # today's dashboard articles not clipped before
python pipeline/make_clip.py draft --url <article> --also <another outlet's page on the same story>   # repeat --also for each page
python pipeline/make_clip.py commons <id> "File:Name.jpg"        # a Wikimedia Commons file; CC0, PD, CC BY or CC BY-SA only
python pipeline/make_clip.py add-youtube <id> <url> --start 216 --end 221 --about "what it shows"   # official channels only, 10 s at most
python pipeline/make_clip.py cover <id>                         # cover.jpg from clips/<id>/cover.html, the design made for that clip
python pipeline/make_clip.py characters [<id>]                  # copy the drawn people a clip names into it; no id lists the library
python pipeline/make_clip.py outliers [@channel ...]            # videos that beat their own channel's median views
python pipeline/make_clip.py fit content/clips/<id>.json        # seconds per slot, words that fit, _total_seconds
python pipeline/make_clip.py check
python pipeline/make_clip.py render content/clips/<id>.json     # clips/<id>/: clip.mp4, english.mp3, mandarin.mp3, cover.jpg, caption.txt, comment.txt, sources.json
python pipeline/make_clip.py english <id>                      # english.mp3 again, without rendering the video
python pipeline/make_clip.py mandarin <id>                     # mandarin.mp3 again
```

Rendering needs Playwright's Chromium, `ffmpeg` and `uv` (for edge-tts, and for the local model that times the Thai words).

The script also accepts pictures, diagrams and abstract video made with Gemini (`prompts`, `add-image`, `add-infographic`, `add-video`). The clip labels them as made with AI. The skill uses them only on the cover, unless the owner supplies one.

A clip also shows the owner's 2D drawing of each person it mentions who is in the library, except in a gentle clip. The library stays on the owner's computer (`D:/ai-this-week/ai-2d-clips/alpha`, or `CHARACTER_LIBRARY`); only the poses a clip uses are copied into `clips/<id>/img/`. `check` refuses a person the story doesn't name, a pose with no words behind it, one pose used twice for the same person, and a quote that isn't exact.

## What keeps it honest

- Every number on the site is counted by code from real headlines, never written by AI.
- If the news archive can't be read, the run stops and nothing changes. If the trending feed fails, the run warns and keeps the days it already has. Nothing is ever filled in with made-up data.
- Thai trending searches on a blocked topic stay in the repository and never reach the site.
- `make_clip.py check` refuses a clip that breaks the rules on words on screen, images, the cover or sources. It runs on every pull request.
- The upload scripts send only files identical to the ones on `main`.

## Turn on the site (once)

1. **Settings → General → Danger zone → Change visibility → Public.** GitHub Pages is free only for public repositories.
2. **Settings → Pages → Source: GitHub Actions.**
3. **Actions → Daily update and publish → Run workflow.**

## Files other projects can read

| URL | What |
|---|---|
| `data/headlines.json` | Every AI Daily headline of the last 35 days, one entry per link: `date` (Bangkok), `title`, `source`, `category`, `coverage`, `url`, and `brief` with Thai/English summaries when it was in a morning brief. |
| `data/thai-trends.json` | Thai Google trending searches: `date`, `term`, `traffic`, `news_title`, `news_url`, `ai_words`. |
| `data/weeks/<sunday>.json` | One week's numbers and its Top 5 if one was approved. |
| `data/index.json` | The weeks the site has. |

## Run it locally

```bash
pip install -r requirements.txt
python -m playwright install chromium
python pipeline/collect.py && python pipeline/weekly.py && python pipeline/build_site.py
python pipeline/render_carousel.py
python -m http.server -d site 8000
pytest -q tests
```

Offline, point the sources at local copies: `AITW_ARCHIVE_API=../ai-news-archive-site/api`, `AITW_TRENDS_CSV=../thai-trends-dashboard/data/rss_history.csv`.

## Changing things

- Word lists (companies counted, AI words, blocked topics, money words): `pipeline/config.py`.
- Slide design: `web/carousel.html`. Text limits that keep slides readable: `pipeline/check_top5.py`.
- Clip look: `pipeline/clip.html`, `pipeline/graphics.js`, `pipeline/kit.js` (graphics), `pipeline/scenes.js` (drawn places) and `pipeline/effects.js`; their pictures are in `pipeline/kit/`, their checks in `pipeline/motion_kit.py`.
- Site text in both languages: `web/i18n.js`.
