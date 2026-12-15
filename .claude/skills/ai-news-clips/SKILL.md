---
name: ai-news-clips
description: Make the Thai 9:16 AI-news reels for ai-this-week from the 5 stories in the ai-news-dashboard Morning brief. Sonnet drafts the scripts, Opus gathers images and renders, the owner only reviews and says ผ่าน. Use when the owner says ทำคลิปข่าว, ทำคลิปจาก Morning brief, ทำ 5 ข่าววันนี้, or names a brief item to turn into a clip.
---

# AI news clips

The owner's job is three things: watch each clip, say ผ่าน (which means merge that PR now), and name the clips to post on Instagram. Everything else runs without asking. The full step table and the reason for each settled rule are in `docs/clip-workflow.md`. The rules the check enforces are in `AGENTS.md`. Read both once per session.

## Settled. Never ask about these again

- Stories: all 5 items of the live Morning brief (`DASHBOARD_BRIEF` in `pipeline/make_clip.py`). **Skip** any Thai politics or lottery story, because the check refuses it. Say which one you skipped and why.
- Images: news pages from `draft`, then Wikimedia Commons (`commons`). At least 10 stills. Never ask the owner to draw Gemini images. YouTube cuts from `YT_CHANNELS` are optional extras (max 10 s); you pick them, no approval needed. They don't count toward the 10.
- Every image must show the story's own subject: its people, company, product or place. A person the story doesn't name gets cut (example: Demis Hassabis on a story about a Google engineer).
- Voice: `"voice": "elevenlabs:TX3LPaxmHKxFdv7VOQHJ"` (Liam, eleven_v3). Costs about 1,000 characters per clip. Unchanged lines are reused.
- English track: every clip has `say_en`, one English line for every spoken slot (hook, each beat, card0-2, close), and `render` makes `english.mp3` from it with Andrew (edge-tts, free) for YouTube's Languages page (owner, 2026-12-15). Same facts and figures as the Thai `say`, in plain spoken English, never more than it says. The slots are fixed by the Thai voice, so write about 3 words per second of the Thai line, and shorten any line `render` reports as faster than 1.3x. card0 starts with `Recap! One:`, then `Two:` and `Three:`, and close ends with `Tell me in the comments!`. The words on screen stay Thai. A gentle clip drops the exclamation marks.
- Speed (`TEMPO`): hook 1x, story 1.25x, recap 1.5x, close 1.25x. Story `say` lines explain the detail the story gives, not just the on-screen beat.
- A story the owner names that isn't in the brief: write `content/clips/<date>-6.json` by hand with its facts in `story.summary_th` and its pages in `story.url` and `story.pages`, then follow the same steps. A death or disaster gets `"tone": "gentle"` and its own `"hashtags"`.
- Screen: the Prompts with facts look and logo, built into the template. No ข่าว AI tag, no AI สัปดาห์นี้ name, no สรุปจบใน N วิ (a test enforces this). Order: hook, story, recap cards, close.
- Motion graphics: every beat gets one in `spec.graphics`, and every image gets an `on`. Kinds and fields are in `docs/clip-style.md`. The background is the bright Paper theme.
- Result first: the hook's `say` gives the outcome (what changed, for whom, or the figure) within about 2 seconds, after one short opener at most. Not "there is news about X". Keep the source's certainty: a report stays "มีรายงานว่า".
- Halfway push: one beat near the middle (beat 4 or 5 of 9 or 10) opens its `say` with a short push such as `ยังไม่จบแค่นี้!` or `ที่น่าสนใจกว่านั้นคือ`, then gives the strongest fact not told yet in the same line. If the turn (`แต่`) already falls there, it is the push; don't add a second. Skip it in a gentle clip.
- Chat box: when the story is about using an AI tool, one beat may use the `chat` graphic, with `ask` (what the user types) and an optional `file`. The request must be something the story says the tool can do. It is a drawn mock-up and says so on screen, so it never replaces the proof. Don't use it for policy, business or safety stories.
- One thread: pick one everyday picture for the whole story (a plug and socket, a race, a locked door) before the script is written. It shows in the hook, in the labels and icons of at least three graphics, and again in the takeaway. Choose it from what the facts do, never from a pun alone. It must not claim more than the story does. If nothing fits, or the story is a loss, use none.
- On the word: a `flow` or `checklist` takes `cues`, one spoken word per part in the order they are said, and each part lights up as the voice reaches it. Use them whenever the `say` line lists things. The time is estimated from the word's place in the line, so check a frame.
- One world: the panel pans from each beat's graphic to the next by itself. Help it by carrying something over: the last thing in one graphic is the first in the next.
- Topic line: `spec.topics`, 2 to 5 of `{"beat": 0, "label": "ต้นเหตุ"}` (16 characters at most). The clip shows the current topic and `ต่อไป:` the next one above the progress bar. Labels name what the beats cover; they never tease something the clip doesn't tell.
- Proof: the source page's headline replaces the first picture 1.5 s into the hook. `add-proof <id> <page>` shoots it. Use the primary document when there is one, otherwise the news article.
- Sound effects: `render` adds them by itself, timed to the pictures and set under the voice (`docs/clip-style.md`, Sound effects). Choose none by hand. A gentle clip gets none; `"sfx": false` turns them off when the owner asks. To add or swap a sound, use the `sfx-kit` skill, copy the WAV to `pipeline/sfx/` and add its values to `sounds.json` there.
- Posting files: `clip.mp4`, `english.mp3`, `cover.jpg`, `caption.txt`, and `comment.txt` (references for the pinned first comment). The caption has no references and no line pointing to them (owner, 2026-12-14).

## Steps

1. **Branch.** Use `clips/<date>` cut from `main`.
2. **Look at what is breaking out**, once per session: `make_clip.py outliers --match "\bAI\b|Claude|Gemini|GPT"`. It ranks recent videos by views over their own channel's median, so a small channel counts too. Pass `@handle` for other channels and `--tab shorts` for Shorts. Use it to choose hook wording, YouTube cuts and which clip to suggest posting first. It is never a source of facts, and it doesn't change which stories are made. Company channels often pay to promote launches, so trust a news outlet's or creator's multiple more than theirs. If YouTube refuses, carry on without it.
3. **Draft** each story: `PYTHONUTF8=1 .venv/Scripts/python pipeline/make_clip.py draft --item N`. Pass `--item`; a bare number is ignored and overwrites item 1.
4. **In parallel, in one message, start these agents** (`subagent_type: pstack:poteto-agent`, `run_in_background: true`):
   - **1 × Sonnet** (`model: sonnet`). Writes the text of every clip to `content/clips/drafts/<id>.text.json` and never edits `content/clips/*.json`. Keys: hook, cards, beats (8–10, fewer for a thin story; a `#number#` goes first and the rest must read alone), topics, takeaway, question, say, say_en, voice. Give it the English track rule above too. Give it the story's thread in the prompt. Facts only from the spec's `story` fields. In `say`: the hook and exciting lines end with `!`, the turn line starts with แต่, card0 starts with `สรุปประเด็น! หนึ่ง`, then `สอง` and `สาม`, and close ends with `comment มาคุยกัน!`. Give it the Result first and Halfway push rules above word for word. Ask it to run `problems()` on the spec merged with its text until it gets an empty list.
   - **1 × Opus per clip** (`model: opus`). Brings that clip to 10 or more stills with `commons` (and `add-youtube` if footage fits), and only through make_clip.py commands. It never touches the text fields. It reports each file and how it relates to the subject.
5. **Merge** once all agents are done. For each id, load the spec, `update()` it with the drafts text file, and save. Then run `add-proof` and look at the picture: a cookie banner, a login wall or the wrong headline means remove it and shoot another page the story cites. Drop any image that fails the subject rule, and refill with `commons` if fewer than 10 remain. Then run `make_clip.py check`.
6. **Render** all clips in one background command: `make_clip.py render content/clips/<id>.json` for each. If only the English changed or its download failed, run `make_clip.py english <id>`, which leaves the video alone.
7. **Verify each clip.** Confirm the duration, and that `english.mp3` is as long as `clip.mp4`. `voice_starts()` must match the `silencedetect` ends (d=0.15). Look at the hook at 1 s and 2.5 s (first picture, then the proof), one story frame with its topic line, one cued graphic just after a cue word, one frame 0.2 s into a beat (the pan), and one recap frame. Run pytest and save its exit code: `pytest > file; rc=$?`. Never pipe it to tail before the commit.
8. **Ship.** Commit on the branch, push, and open one PR. List per clip the hook, the thread, image sources, the skipped story, and any line in the script that isn't from the news. Send every clip.mp4, english.mp3 and cover.jpg with SendUserFile.
9. **Owner says ผ่าน** → merge that PR, then copy each `clips/<id>/english.mp3` to `D:/ai-this-week-english-audio/<id>-en-andrew.mp3` and add its row to the table in that folder's README.md. The owner attaches the tracks by hand in YouTube Studio, because YouTube has no API for it. Any other feedback → fix only those lines. Re-render; the voice is cached.
10. **YouTube, after the merge.** Do nothing: the nightly queue on the owner's computer uploads every merged clip as public, oldest first. Never upload one by hand as well. When you send a clip for review, say that ผ่าน also publishes it on YouTube, and name the clips over one minute, because a copyright claim blocks those. Upload by hand only when the owner asks, following `docs/youtube-upload.md`.
11. **Instagram, only when the owner names the clips.** Run `post_instagram.py post <id>` from the main checkout, following `docs/instagram-upload.md`. Add `--no-sources` unless the owner asks for the sources comment, because they write it by hand. A post is public at once and the API can't delete it.

## Length

Every clip runs 45 seconds or more (owner, 2026-12-13; `render` refuses less). The brief is too thin for that, so before step 4 read the source article and the primary document, and put the causes, background and next steps in `story.facts` as `{"text", "url"}`. Sonnet writes 9 or 10 beats from them. Add YouTube cuts to match, but skip footage of a different event that viewers could take for this one.

## Known traps

- `add-image` accepts only Gemini pictures, so there is no command for a news photo from another outlet. Use `draft --also URL`, but only before any text is written, because draft rewrites the spec.
- edge-tts and ElevenLabs both add silence; `speak()` trims it. If the length jumps, look for silence first.
- Never read or print `.env`. Run Windows Python as `.venv/Scripts/python` with `PYTHONUTF8=1`.
- The agent can't listen to audio, so the owner's review is the only check on pronunciation and on how loud the sound effects feel.
