# Clip workflow: from news to a posted reel

These are the steps the `/ai-news-clips` skill follows. "Ask" means the owner must answer in chat. "Auto" means the agent does it and shows the result.

![How a news clip is made](clip-workflow.svg)

## Decisions made once (already settled, keep them)

| Decision | Settled answer | Where it lives |
|---|---|---|
| Video sources allowed | Official channels only: Google, Gemini, DeepMind, Anthropic, Claude, OpenAI, and news outlets (14 channels) | `YT_CHANNELS` in `make_clip.py` |
| Standard YouTube licence | Allowed, the owner accepted the risk on 2026-12-11 | `YT_STANDARD`, AGENTS.md |
| Voice | Andrew (edge-tts, free) for Thai, English and Mandarin since 2026-12-18; before that ElevenLabs Liam. AI is read เอไอ, Thai and English run on with no gap | `spec.voice`, `VOICE`, `MOODS` |
| English track | Andrew (edge-tts, free) reads `say_en` in the Thai lines' slots into `english.mp3`. Every clip from 2026-12-16 (owner, 2026-12-15) | `english_track()`, `EN_VOICE` |
| Mandarin track | Andrew reads `say_zh` in the same slots into `mandarin.mp3`. Every clip from 2026-12-18 (owner) | `mandarin_track()`, `ZH_FROM` |
| Thai accent | The Thai voice reads English names, acronyms and figures in Thai (Mistral as มิสทรัล, 422 as สี่ร้อยยี่สิบสอง); the words live in `pipeline/say_th.json`, and `check` lists any English word left in a `say` line. Subtitles keep the original spelling. Every clip from 2026-12-18 (owner) | `thai_accent.py`, `problems()` |
| Pace and length | Every track is read at 1.5x throughout (`VOICE_SPEED`), and a clip runs 90 seconds at most (`render` refuses a longer one; `fit` prints `_total_seconds`). Every clip from 2026-12-18 (owner) | `TEMPO`, `MAX_SECONDS` |
| Languages | English on screen, Thai main voice on Instagram and YouTube, English track on YouTube, Thai caption and title. Every clip from 2026-12-16 (owner, 2026-12-15) | `SCREEN_EN_FROM`, `screen_problems()`, `spec.title`, `spec.caption_th` |
| Scene order | Hook, story, recap cards (`Recap`, read at 1.5x; story and close 1.25x), close on the takeaway (A/B question only before 2026-12-18); Thai and English subtitles from 2026-12-18 | `clip.html`, `voice_starts` |
| Landscape sources | Shown whole on a blurred backdrop, never cropped | `is_landscape`, `backdrop()` |
| On screen | Only the `Made with AI` labels and one closing disclosure line. No ข่าว AI tag, AI สัปดาห์นี้ brand or length promise | test `test_the_clip_shows_no_headline_tag_brand_or_length_promise` |
| References | Only in `comment.txt`, the pinned first comment. The caption has no references and doesn't point to them (owner, 2026-12-14) | `first_comment()` |
| Length | 45 seconds or more, filled with sourced background | `MIN_SECONDS` |
| Sound effects | Added by `render`, timed to the pictures. None in a gentle clip | `sound_effects()`, `pipeline/sfx/` |
| Publishing | Only after the owner merges the PR. YouTube then follows by itself, and Instagram waits for the owner to name the clip | AGENTS.md |

## Steps for each new clip

| # | Step | Ask or auto | What the owner decides |
|---|---|---|---|
| 1 | Take all 5 stories of the Morning brief, and skip Thai politics and lottery | Auto | Nothing. The owner can name stories to leave out or add |
| 2 | Read the sources for background, then write the hook, 4 to 14 beats (3 extra from 2026-12-18), topics, 3 cards and takeaway (an A/B question before 2026-12-18) | Auto, from the brief and the pages the clip cites only | (Reviewed later in the PR) |
| 3 | Collect at least 10 images from news pages, Wikimedia Commons and YouTube cuts | Auto | Nothing. The agent never asks the owner to draw Gemini pictures |
| 4 | Add the proof shot of a cited page, and YouTube cuts from the official channels where they fit (max 10 s each) | Auto | Nothing now. The owner sees them at review |
| 5 | Write the spoken lines in presenter style, in Thai (`say`) and English (`say_en`) | Auto | Lines with `!` sound excited, a `แต่` line sounds serious |
| 6 | Make the voiceover (free; unchanged lines are reused) | Auto | Only when the voice or tone should change |
| 7 | Render the clip with its sound effects, English track, cover, caption and first comment | Auto | |
| 8 | Check: `make_clip.py check`, pytest, voice starts match scene starts, look at frames | Auto | |
| 9 | Push to the PR and send clip, cover, caption, comment | Auto | |
| 10 | Review and approve | **Ask** | Watch and listen, then ask for changes or say "ผ่าน" in chat. That word is the go-ahead, and the agent merges the PR right away |
| 11 | The nightly queue uploads the clip to YouTube as a public Short | Auto, the night after the merge | Nothing before it goes up: "ผ่าน" at step 10 covers it. Look at the copyright notices in Studio the next morning. Details: `docs/youtube-upload.md` |
| 12 | Attach `english.mp3` and `mandarin.mp3` to the uploaded Short in YouTube Studio | **By hand** | The owner does it, because YouTube has no API for it. Steps: `docs/youtube-upload.md` |
| 13 | Post to Instagram as a Reel with `post_instagram.py` | **Ask** | Which merged clips to post. A post is public at once. The owner adds the sources comment by hand unless they ask the agent to. Details: `docs/instagram-upload.md` |

## What the agent cannot check

The agent cannot listen to audio. Pronunciation, emotion, pacing and how loud the sound effects feel need the owner's ears at step 10. Timing is checked by measuring silences, not by listening.
