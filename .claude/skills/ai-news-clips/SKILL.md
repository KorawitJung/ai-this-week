---
name: ai-news-clips
description: Make ai-this-week's 9:16 AI-news reels, 2 a day, picked from every article on the ai-news-dashboard and never a story clipped before. Sonnet drafts, Opus gathers images and renders, the owner reviews and says ผ่าน. Use when the owner says ทำคลิปข่าว, ทำคลิปจาก Morning brief, ทำ 5 ข่าววันนี้, or names a brief item to turn into a clip.
---

# AI news clips

The single source of clip rules; `make_clip.py check` enforces most. Craft: `docs/clip-style.md`. The owner watches each clip and says ผ่าน (merge that PR and post it now on YouTube and Instagram, steps 9 to 12); everything else runs without asking.

Clips dated before 2026-12-19 are frozen: `check` only loads them; `render`, `english`, `mandarin` and `fit` refuse them. Their rules are in git.

## Rules

**Stories and facts**
- Make 2 clips a day (`CLIPS_PER_DAY`), picked from every article on the dashboard (`DASHBOARD_ARTICLES`, about 40 a day), not only the Morning brief top 5: the strongest stories (most newsworthy, best sourced, enough footage). `make_clip.py stories` lists the articles with every story already clipped left out; `check` and `draft` refuse a story clipped before (same url, page or English title). Never Thai politics or lottery (`check` refuses them).
- Facts only from the dashboard and the pages the clip cites. Background goes in `story.facts` as `{"text", "url"}` with the page it was read on. A number on screen or in a graphic must be in the story. Keep the source's certainty: a report stays "มีรายงานว่า".
- An owner-named story not on the dashboard: write `content/clips/<date>-<n>.json` by hand (facts in `story.summary_th`, pages in `story.url`, `story.pages`). A draft from an English-only article keeps the English in `story.title_th` and `summary_th`; rewrite them in Thai from the article.
- A death, disaster or loss gets `"tone": "gentle"`: read softly, no `!`, no halfway push, no sound effects, and its own `"hashtags"` when it isn't about AI.

**Length and shape**
- 45 to 70 seconds: `render` refuses under 45 or over 70, `check` a rendered clip over 70. Fill with sourced background and footage, never padding.
- `fit <spec>` prints each slot's seconds, the English words and Mandarin characters that fit, and `_total_seconds`, and warns over 67 s. Write to 67 s; over it, cut the weakest beats (every per-beat field, renumbered).
- About 6 to 7 beats, including background, causes and what comes next. A `#number#` goes first; every beat reads alone.
- Order: hook, story, three recap cards, close. The close reads the takeaway and ends the clip: no question, no call to comment.
- 2 to 5 `topics` (`beat`, `label` up to 16 characters, `label_th`) name what the beats cover; never tease.
- Hook: the hook's `say` gives the outcome within about 2 seconds, after one short opener at most.
- Halfway push: one middle beat opens with a push such as `ยังไม่จบแค่นี้!` and gives the strongest fact not yet told. A turn (`แต่`) there is the push.
- One thread: one everyday picture for the story, chosen from what the facts do, never a pun, claiming no more than the story. It shows in the hook, 3+ graphics and the takeaway. None if nothing fits or the story is a loss.

**Pictures and footage**
- One proof shot in the hook: `add-proof`, an unedited screenshot of a cited page's headline, primary document first. A cookie banner, login wall or wrong headline: shoot another cited page.
- At least 5 different stills, the proof shot included, from news pages (`draft --also URL`) and Wikimedia Commons (`commons`: CC0, PD, CC BY or CC BY-SA, author kept). Never ask the owner for Gemini images.
- Every beat and card still has something true to show: a whole-screen graphic, a still, a cut or a drawn place of its own, or an earlier picture that also shows what the line says (its entry again in `images`, with the new `on`). A slot left empty shows whichever picture falls there.
- At least 3 YouTube cuts (`add-youtube`, 10 s at most) from `YT_CHANNELS` only; standard licence allowed; not counted in the 5 stills. Pick them without asking. If fewer than 3 honest cuts exist, say how many; never use footage of another event.
- `media_exception` in the spec opens other YouTube channels and X posts (`add-x`) for one clip. Only the owner grants it.
- Every image shows the story's own subject (people, company, product, place); cut a person the story doesn't name. Never generate a photo of a real person.
- Every beat has a motion graphic in `spec.graphics`; every image has an `on`. Pick the graphic by what the line says (the table in `docs/clip-style.md`): `bars`, `share`, `stages`, `map`, `date`, `guard`, `switch`, `claim`, `prop`, `ai`, `versus`, `cards`, `path`, `click`, `icons`, `apps`, `solo` and `page` come before `flow`. Give 2 or 3 beats the whole screen (`solo`, and `page` once at most), never side by side; those beats take no picture, place or effect. A line that lists things takes `cues`. `chat` only for a story about using an AI tool, asking only what the story says it can do.
- A Gemini picture or video (owner-supplied only) is abstract, never realistic event footage; a video keeps three review frames. The one exception is the owner's drawn people, below.

**Drawn people, AIs, places and effects** (owner, 2026-12-26)
- At least 5 a clip, counted together: beats with a drawn person, beats with an AI mascot, `scenes` and `effects` (owner, 2026-12-28; it was at most 3 of each). No upper limit. A gentle clip has none. Reach 5 only with what fits the line: every rule below still holds, so a story that names no one in the library and no AI gets there with places and effects.
- A beat with no true picture of its own may take a drawn place in `spec.scenes` (20, listed in `docs/clip-style.md`), none in a gentle clip. They never count toward the 5 stills.
- `spec.effects` plays an effect over a beat's picture, one a beat, none in a gentle clip. A pen mark sits on the very thing the line names; look at the frame.
- A place, prop or effect claims no more than the news: no gavel before a ruling, no broken shield or open lock unless something got through, no confetti for bad news. Names come only from the lists in `docs/clip-style.md`.
- An AI the story names may appear as its mascot or fighter, through `ai` and `versus` (`docs/clip-style.md`, The AIs), none in a gentle clip. A pose that shows a result, any fighter and any `versus` need `because`, the story's own words. `lead` only when the story puts one ahead, never on that company's word alone. Treat every company alike.
- The owner's library `D:/ai-2d-clips/alpha` holds 2D drawings of real people; `make_clip.py characters` lists them. Use only these, through the `character` and `quote` graphics. Never draw a new person or change one.
- Use them when the story names someone in the library. None in a gentle clip. They never count toward the 5 stills.
- The pose claims no more than the news. Any pose but a neutral one (`p01`, `ref01` to `ref03`) needs `because`: the story's own words for that act or feeling. No signing pose before a signing, no hearing microphone for written testimony.
- A `quote` card takes a neutral pose and the exact, whole words a fact gives in quotation marks. Never a paraphrase, a translation or a cut quote.
- The drawn person never speaks: no moving mouth, no line of the narrator's put beside them as theirs.
- The picture above shows something else (place, product, logo), not the same face, and nothing that matters in its lower right corner, where the drawing stands.

**Screen**
- Only the Prompts with facts look and logo, `Made with AI` on AI-made pictures and video, and one closing line saying those are not real footage. No ข่าว AI tag, no AI สัปดาห์นี้ name, no length promise (a test enforces this).
- Each image has a credit, a licence and the fixed Thai label for its kind (`KINDS`); the screen shows `Made with AI` on AI kinds.
- References and credits go only in `comment.txt` (the pinned first comment). Never on screen or in the caption, and no line pointing to them. The YouTube description keeps only the author credits CC BY and CC BY-SA require.
- Bilingual: headings English then smaller Thai (title with `caption_th.hook`, card heads, topics with `label_th`); information Thai then smaller English (cards from `caption_th.cards`, beats from `beats_th`, takeaway from `caption_th.takeaway`). Graphics are English.
- English fields (`title` up to 70 characters, hook, cards, beats, topics, takeaway, graphics) are real English, not word-for-word. Flow labels: about 13 characters with 4 nodes, 18 with 3. `beats_th`: up to 45 characters, same facts, `*word*` on the same word, no `#`.
- Thai (`say`) and English (`say_en`) subtitles are burned in for the whole clip.

**Voice**
- Thai main track: Long An Lu Feng, `"voice": "lufeng"` (owner, 2026-12-27), one reading of the whole script made in chat, see step 6. English and Mandarin tracks: Andrew (`en-US-AndrewMultilingualNeural`, edge-tts). All read at 1x throughout (`"speed": 1.25` in a spec changes one clip, only when the owner asks). Thai main from `say`, `english.mp3` from `say_en`, `mandarin.mp3` from `say_zh`: one line per slot (hook, beats, card0-2, close), same facts and certainty.
- Long An Lu Feng reads names in Latin letters, so write them that way in `say`; figures are spelled out for it. It misreads Anthropic and Claude, so `script` gives it those two in Thai letters (`SAID_AS` in `pipeline/reading.py`); add a name there when the owner hears one read wrong. It reads about 10.8 letters and spaces a second: keep the whole `say` near 670, or `fit` warns. `"feel": {"beat3": "amazed"}` sets a line's mood (`excited`, `amazed`, `curious`, `serious`, `sad`); without it the line's own words decide.
- `say`: exciting lines end with `!`, the turn line starts with `แต่` (its English beat opens with `But` and gets the red card), card0 starts `สรุปประเด็น! หนึ่ง`, then `สอง`, `สาม`. Story lines explain the detail the story gives, not just the beat.
- `say_en`: plain spoken English, never more than `say`; shorten lines `render` flags as too fast. card0 starts `Recap! One:`, then `Two:`, `Three:`.
- `say_zh`: natural Mandarin, Latin-letter names, up to 118 characters. card0 starts `总结一下！第一`, then `第二`, `第三`.
- A gentle clip drops exclamation marks in all tracks.
- `render` adds sound effects; `"sfx": false` only if the owner asks. New sounds: `sfx-kit` skill, WAV and `sounds.json` entry in `pipeline/sfx/`.

**Posting files** (`clips/<id>/`): `clip.mp4`, `english.mp3`, `mandarin.mp3`, `cover.jpg`, `caption.txt` (Thai, from `caption_th`; the YouTube description; the title is `caption_th.hook`), `comment.txt`.

## Steps

1. **Branch** `clips/<date>` from `main`.
2. **Outliers**, once per session: `make_clip.py outliers --match "\bAI\b|Claude|Gemini|GPT"` (`@handle`, `--tab shorts`) ranks views over each channel's median. Use it for hooks, cuts and posting order, never facts; trust news outlets over company channels (paid promotion). Skip it if YouTube refuses.
3. **Pick and draft** 2 stories: run `PYTHONUTF8=1 .venv/Scripts/python pipeline/make_clip.py stories`, choose 2, then `make_clip.py draft --url <article url>` for each (ids are `<today>-1`, `-2`). The PR says why each was picked. Then read the source article and primary document and add background to `story.facts`.
4. **Start agents in one message** (`subagent_type: pstack:poteto-agent`, `run_in_background: true`):
   - **1 x Sonnet** (`model: sonnet`) writes all text to `content/clips/drafts/<id>.text.json` (never `content/clips/*.json`): title, hook, cards, beats, beats_th, topics, takeaway, graphics (with the people and poses `characters` lists), scenes, effects, caption_th, say, say_en, say_zh, voice. Give it these Rules, each story's thread and the `fit` numbers. It runs `problems()` on the merged spec until empty.
   - **1 x Opus per clip** (`model: opus`) brings the clip to 5+ stills and 3+ cuts via make_clip.py commands only, never text, and reports how each file shows the subject.
5. **Merge**: for each id, load the spec, `update()` it with the text file, save. Run `add-proof` and look at it. Drop images that fail the subject rule; refill with `commons`. If a graphic is a `character` or `quote`, run `make_clip.py characters <id>`, which copies its pose into the clip. Run `fit`, then `make_clip.py check`.
6. **Read, then render.** `make_clip.py script <id>` prints the text with its moods. Read it once, whole, in chat with the steps in `C:/Users/user/.claude/commands/qwen-voice.md` (`longanlufeng`, volume 80; for a gentle clip a calm STYLE and lower volume, and say it is a first try). Then `make_clip.py voice <id> FILE.mp3` in the background, about 3 minutes: it cuts the reading into lines, times each word, and prints what was heard beside the script. Compare them; the listener often mishears Thai, so name a doubtful word to the owner and do not call it wrong. After changing a line, read only that line and add `--only beat3`. The plan forbids scripts, batches and scheduled tasks: one call per reading, at most one retry, the key never in this repository. If the plan's credits run out, stop and tell the owner; never fall back to Andrew or a paid key.
   Render in one background command: `make_clip.py render content/clips/<id>.json`. If only a track changed, `english <id>` or `mandarin <id>` leaves the video alone.
7. **Verify**: duration 45-70 s; both tracks as long as `clip.mp4`; `voice_starts()` matches `silencedetect` ends (d=0.15). Frames: 1 s and 2.5 s (picture, proof), a story frame with topic line, a cued graphic after its cue word, each drawn person, AI, place and effect, 0.2 s into a beat, a recap. Save pytest's exit code (`pytest > file; rc=$?`); never pipe it to tail before the commit.
8. **Ship**: commit, push, one PR listing per clip the hook, thread, each drawn person's pose and the words it rests on, image sources and any line not from the news, plus the 3 skipped stories, one line each on why. SendUserFile each clip.mp4, english.mp3, mandarin.mp3, cover.jpg. Say that ผ่าน publishes on YouTube and Instagram at once; name clips over one minute.
9. **ผ่าน** -> merge that PR, then do steps 10 to 12 in the same turn, without asking again or waiting for the night (owner, 2026-12-28). A time the owner gives wins (`docs/youtube-upload.md`). Copy `english.mp3` and `mandarin.mp3` to `D:/ai-this-week/english-audio/<id>-en-andrew.mp3` / `<id>-zh-andrew.mp3` and add rows to its README.md. Other feedback: fix only those lines, re-render (voice is cached).
10. **YouTube, at once**: in the main checkout `D:/ai-this-week`, `git pull --ff-only`, then `upload_youtube.py upload <id>` (public). About 4 minutes later `upload_youtube.py thumbnail <id>` sends `cover.jpg`. Run it only there: its record, `clips/<id>/youtube.json`, keeps the nightly queue from uploading the clip twice. From 23:40 to midnight the queue may be uploading: let it finish, then upload only if there is no record. If YouTube refuses for the daily limit, tell the owner and leave the clip to the queue, which catches up at about 23:45. If an upload fails halfway, check Studio before trying again. Steps and trouble: `docs/youtube-upload.md`. Any copyright claim blocks a Short over 1 minute worldwide: check Studio notices next morning.
11. **Audio tracks**, right after the upload, are your job: Claude in Chrome, Prompts with facts channel, Studio > Languages > clip > Add language > Audio Add > Select file > Publish > Update (nothing saves without it). English: `english.mp3`; "Chinese (China)": `mandarin.mp3`. Prefer `find`/`read_page` to screenshots.
12. **Instagram, at once too**, every clip the owner passes (owner, 2026-12-28), unless they say to leave it out. A clip passed before that date goes up only when the owner names it. `post_instagram.py post <id> --no-sources` from the main checkout (`docs/instagram-upload.md`); the owner adds sources by hand unless they ask. Public at once, undeletable by API, so post only the clip just passed. No queue catches a failed post: run the same command once more (it never posts twice), then tell the owner.

## Known traps

- `add-image` takes only Gemini pictures. Add another outlet's photo with `draft --also URL` before any text is written (draft rewrites the spec).
- On Andrew's tracks, edge-tts adds silence; `speak()` trims it. If a length jumps, look for silence first.
- Never read or print `.env`. Run Windows Python as `.venv/Scripts/python` with `PYTHONUTF8=1`.
- You can't hear audio: the owner checks pronunciation and sound-effect loudness.
