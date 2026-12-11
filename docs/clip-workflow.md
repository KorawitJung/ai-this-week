# Clip workflow: from news to a posted reel

This is how clip 2026-12-09-1 was made, written as the steps a future skill should follow. "Ask" means the owner must answer in chat. "Auto" means the agent does it and shows the result.

## Decisions made once (already settled, keep them)

| Decision | Settled answer | Where it lives |
|---|---|---|
| Video sources allowed | Official channels only: Google, Gemini, DeepMind, Anthropic, Claude, OpenAI, and news outlets (14 channels) | `YT_CHANNELS` in `make_clip.py` |
| Standard YouTube licence | Allowed, the owner accepted the risk on 2026-12-11 | `YT_STANDARD`, AGENTS.md |
| Voice | ElevenLabs `eleven_v3`, Liam, with an emotion tag per line. AI is read เอไอ, Thai and English run on with no gap | `spec.voice`, `EL_TAGS`, `MOODS` |
| Scene order | Hook, story, recap cards (`สรุปประเด็น`, read at 1.25x), close with an A/B question | `clip.html`, `voice_starts` |
| Landscape sources | Shown whole on a blurred backdrop, never cropped | `is_landscape`, `backdrop()` |
| On screen | Only the `สร้างด้วย AI` labels and one closing disclosure line. No ข่าว AI tag, AI สัปดาห์นี้ brand or length promise | test `test_the_clip_shows_no_headline_tag_brand_or_length_promise` |
| References | Only in `comment.txt`, the pinned first comment. The caption points to it | `first_comment()` |
| Publishing | Only after the owner merges the PR | AGENTS.md |

## Steps for each new clip

| # | Step | Ask or auto | What the owner decides |
|---|---|---|---|
| 1 | Pick the story from the AI Daily brief | **Ask** | Which story this clip covers |
| 2 | Draft the spec: hook, 10 beats, 3 cards, takeaway, A/B question | Auto, from the brief and cited headlines only | (Reviewed later in the PR) |
| 3 | Collect images: news pages, Wikimedia Commons, then Gemini prompts to fill up to 10 | Auto, except Gemini images | The owner generates Gemini images or video from the prompts and sends them back |
| 4 | Find YouTube cuts from the official channels | **Ask** | Approve each cut (channel, URL, start and end, max 10 s) before it is added |
| 5 | Write the spoken lines (`say`) in presenter style | Auto | Lines with `!` sound excited, a `แต่` line sounds serious |
| 6 | Make the voiceover (costs ElevenLabs characters, about 1,000 a clip; unchanged lines are reused) | Auto | Only when the voice or tone should change |
| 7 | Render clip, cover, caption, first comment | Auto | |
| 8 | Check: `make_clip.py check`, pytest, voice starts match scene starts, look at frames | Auto | |
| 9 | Push to the PR and send clip, cover, caption, comment | Auto | |
| 10 | Review | **Ask** | Watch and listen. Ask for changes, or approve |
| 11 | Merge the PR | **Ask** | Only the owner says merge |
| 12 | Post to IG: clip, cover, caption, then pin the first comment | Owner | The agent never posts |

## What the agent cannot check

The agent cannot listen to audio. Pronunciation, emotion and pacing need the owner's ears at step 10. Timing is checked by measuring silences, not by listening.
