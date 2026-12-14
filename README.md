# AI สัปดาห์นี้ · AI This Week

A weekly AI explainer for beginners, in Thai and English. Every week it shows the five AI stories worth knowing in plain language, how much AI was in the news and who made it, and whether AI turned up in what Thailand searched on Google. It also makes Instagram / TikTok carousel slides from the same Top 5.

**Site:** https://korawitjung.github.io/ai-this-week/ (after the repository is public and Pages is on, see below)
**Studio (slides and captions, not linked from the site):** https://korawitjung.github.io/ai-this-week/studio.html

No server, no API bill. GitHub Actions does the daily work, and a Claude Code routine on the owner's Claude plan writes the weekly draft.

## How it works

![System design: sources, drafts, one approval gate, and the two ways out](docs/system-design.svg)

The numbers on the site are counted and published by the daily job. A Top 5 or a clip is published only after the owner merges its pull request.

```
AI Daily archive ─┐                      ┌─ data/weeks/<sunday>.json  (numbers, counted, never written by AI)
Google Trends TH ─┼─ collect.py ─ weekly.py ┤
trends history  ─┘                      └─ site/ (+ data/headlines.json, data/thai-trends.json)
                                                 ▲
content/top5/<sunday>.json ── merged PR ─────────┘── render_carousel.py ─ carousel/<sunday>/*.png
         ▲
Sunday routine opens a draft PR ── owner reads, edits, merges = approval
```

| When | Who | What |
|---|---|---|
| Every day 06:30 and 19:30 | `daily.yml` | Reads the last 35 days of the [AI news archive](https://korawitjung.github.io/ai-news-archive-site/), today's Google Trending searches for Thailand, and the [thai-trends-dashboard](https://github.com/KorawitJung/thai-trends-dashboard) history. Counts this week and last week, builds the site, renders slides for any new Top 5, commits the trend snapshots and slides, and publishes. |
| Sunday 10:00 | Claude routine | Writes the Top 5 for the week that just ended, checks it with `check_top5.py`, and opens a pull request `top5/<sunday>`. The prompt is in [`routine/top5-prompt.md`](routine/top5-prompt.md). |
| Sunday, whenever you like | You | Open the pull request. The **Review a Top 5 draft** check shows the text in its summary and attaches the slides (artifact *preview-site-and-slides*). Edit the file on GitHub if needed, then **Merge**. The site and slides go live within minutes. Not merging means nothing is published. |

### News clips

A 9:16 Thai clip of one story from the [AI Daily](https://github.com/KorawitJung/ai-news-dashboard) brief, for Reels and TikTok:

```bash
python pipeline/make_clip.py draft --item 1 --also <another outlet's page on the same story>
# edit content/clips/<id>.json: hook, three cards, 4-10 beats and a takeaway; *word* highlights a word
python pipeline/make_clip.py prompts <id>      # Gemini prompts when the news pages gave fewer than 10 images
python pipeline/make_clip.py add-image <id> picture.png --prompt "what you asked Gemini for"
python pipeline/make_clip.py commons <id> "File:Name.jpg"        # a Wikimedia Commons file; CC0, PD, CC BY or CC BY-SA only
python pipeline/make_clip.py add-proof <id> <page>              # screenshot of a cited page's headline, shown in the hook
python pipeline/make_clip.py outliers [@channel ...]            # videos that beat their own channel's median views
python pipeline/make_clip.py add-infographic <id> diagram.png --about "the fact it shows"
python pipeline/make_clip.py add-video <id> veo.mp4 --prompt "abstract ..., no people"   # made in the Gemini app; it is landscape only, so ask for 16:9 with the subject in the centre third
python pipeline/make_clip.py check
python pipeline/make_clip.py render      # clips/<id>/clip.mp4, sources.json and caption.txt
```

`add-image` takes a picture you made in the Gemini app (a Gemini Pro plan covers that; the API needs its own billing). It is labelled `ภาพสร้างด้วย AI` like every Gemini image, and your prompt is kept in `sources.json`. Adding the same picture twice changes nothing.

The clip runs like the reference reels: a hook, three cards (what happened, what it does, why it matters), the story line by line over one picture at a time, and a takeaway. Ten lines run about 49 seconds. The sources go in `comment.txt`, for the first comment; `caption.txt` has none.

Open a pull request with both folders. Merging is the approval. The text is the brief's own Thai summary. Images are the news pages' share images, credited, and, when `GEMINI_API_KEY` is set, Gemini illustrations labelled `ภาพสร้างด้วย AI` (model: `GEMINI_IMAGE_MODEL`). Put the key in `.env` at the repository root, which git ignores, or in the environment. Rendering needs Playwright's Chromium and `ffmpeg`.

### What keeps it honest

- Every number on the site is counted by code from real headlines. The AI only writes the Top 5 text.
- `check_top5.py` refuses a Top 5 whose links aren't headlines from that week, that is too long for a slide, that mentions Thai politics or the lottery, or that talks about stocks or crypto without `"money": true` (which shows a warning on the site and the slide).
- If the news archive can't be read, the run stops and nothing changes. If the trending feed fails, the run warns and keeps the days it already has. Nothing is ever filled in with made-up data.
- Thai trending searches on a blocked topic stay in the repository and never reach the site.

## News clips (Instagram reels)

![How a news clip is made, with each check and where a failed one goes back to](docs/clip-workflow.svg)

![How merged clips reach YouTube each night](docs/youtube-queue.svg)

The nightly queue runs on the owner's computer, and its script is not in this repository. It uploads each clip as public, the owner's choice of 2026-12-13. `upload_youtube.py` run by hand still uploads as private unless told otherwise.

Each news story in the [AI Daily](https://github.com/KorawitJung/ai-news-dashboard) Morning brief becomes a 9:16 Thai reel. Run `/ai-news-clips` in Claude Code from this folder. The skill is in `.claude/skills/ai-news-clips/`.

- **Claude Sonnet** writes each script, using only facts from the brief.
- **Claude Opus** finds images on news pages, Wikimedia Commons and official YouTube channels (one agent per clip), then merges, checks and verifies.
- **`pipeline/make_clip.py`** voices each line with ElevenLabs and renders the clip, cover, caption and first comment into `clips/<id>/`.
- **The owner** watches the clips and types `ผ่าน`. That merges the pull request. Then the owner posts to Instagram, by hand or with `pipeline/post_instagram.py` (`docs/instagram-upload.md`).

A Thai politics story is skipped, because `make_clip.py check` refuses it. Step by step: `docs/clip-workflow.md`. Style rules: `docs/clip-style.md`.

## Turn on the site (once)

1. **Settings → General → Danger zone → Change visibility → Public.** GitHub Pages is free only for public repositories.
2. **Settings → Pages → Source: GitHub Actions.**
3. **Actions → Daily update and publish → Run workflow.**

## Files other projects can read

| URL | What |
|---|---|
| `data/headlines.json` | Every AI Daily headline of the last 35 days, one entry per link: `date` (Bangkok), `title`, `source`, `category`, `coverage`, `url`, and `brief` with Thai/English summaries when it was in a morning brief. |
| `data/thai-trends.json` | Thai Google trending searches: `date`, `term`, `traffic`, `news_title`, `news_url`, `ai_words`. |
| `data/weeks/<sunday>.json` | One week's numbers and, once approved, its Top 5. |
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
- Site text in both languages: `web/i18n.js`.
