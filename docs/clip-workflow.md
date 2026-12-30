# Clip workflow: from news to a posted reel

The steps the `/ai-news-clips` skill follows. The rules are in `.claude/skills/ai-news-clips/SKILL.md`. "Ask" means the owner answers in chat; "Auto" means the agent does it and shows the result.

![How a news clip is made](clip-workflow.svg)

## Settled decisions and where they live

| Decision | Answer | Where it lives |
|---|---|---|
| Video sources | `YT_CHANNELS` only (official company channels and news outlets); standard licence allowed | `YT_CHANNELS`, `YT_STANDARD` |
| Thai voice | Long An Lu Feng on the owner's Qwen plan, one reading a clip, made in chat, never by a script | `spec.voice`, `spec.feel`, `reading.py` |
| Extra tracks' voice | Andrew (edge-tts) for English and Mandarin | `EN_VOICE` |
| Extra tracks | `say_en` -> `english.mp3`, `say_zh` -> `mandarin.mp3`, in the Thai slots | `english_track()`, `mandarin_track()` |
| Names and figures | Names read in Latin letters, except those in `SAID_AS` (Anthropic, Claude), which the voice is given in Thai; figures spelled out in Thai. Clips before 2026-12-27 (Andrew) say names the Thai way | `reading.out_loud()`, `reading.sheet()`, `thai_accent.py` |
| Pace and length | 1x throughout (`"speed"` in a spec overrides it for one clip); 45 to 70 s; `fit` warns over 67 s | `VOICE_SPEED`, `MIN_SECONDS`, `MAX_SECONDS` |
| Screen | One large picture or video, wide ones whole, a motion graphic under it wherever one draws the line (owner, 2026-12-30), Thai and English subtitles (owner, 2026-12-28); Thai caption and YouTube title | `clip.html`, `wordless_problems()`, `picture_problems()` |
| Scene order | Hook over the cover (owner, 2026-12-28), story, recap lines, close on the takeaway | `clip.html`, `voice_starts` |
| Landscape sources | Shown whole on the cream ground | `landscape()`, `clip.html` |
| Beside them | Logo, and a small `Made with AI` while something drawn or AI-made shows | `clip.html` |
| Cover | A new Gemini drawing for every clip, a short Thai title, the channel's colours, minimal like the Fastwork website, logo top left; also the clip's first screen (owner, 2026-12-28) | `clips/<id>/cover.html`, `shoot_cover()`, `cover_problems()` |
| How many drawn things | No minimum or maximum, only where one fits the line (owner, 2026-12-28), but people in the library are required; none in a gentle clip | Judgment |
| Drawn people | Everyone the clip mentions who is in the owner's library, and only people the story names; a new pose on each line, resting on the story's words (owner, 2026-12-29) | `character` graphic, `character_problems()`; that nobody is left out is judgment |
| Graphics | On a beat only when it helps, always on the close, never on a recap line; it draws the fact, with short English labels, never sentences | `SENTENCES`, `WORDLESS`, `graphics.js`, `kit.js` |
| AI mascots and fighters | Only AIs the story names; a result, a fighter or a contest rests on its words; never in a gentle clip | `ai`, `versus` graphics, `ai_problems()`, `cast_problems()` |
| Drawn places | Only on beats with no true picture; never in a gentle clip; marked "Made with AI" | `scenes.js`, `spec.scenes`, `scene_problems()` |
| Effects | From `spec.effects`, never one that writes words. `"fx": false` turns them all off | `effects.js`, `effect_problems()` |
| References | Only in `comment.txt` | `first_comment()` |
| Sound effects | Added by `render`; none in a gentle clip | `sound_effects()`, `pipeline/sfx/` |
| Older clips | Before 2026-12-28: frozen, `check` only loads them | `make_clip.py` |

## Steps for each new clip

| # | Step | Ask or auto | What the owner decides |
|---|---|---|---|
| 1 | Pick 2 stories from all dashboard articles (`stories`), never one clipped before, never Thai politics or lottery | Auto | Can name stories to drop or add |
| 2 | Read the sources for background; write hook, about 6 to 7 beats, 3 recap lines, takeaway | Auto, sourced facts only | Reviewed in the PR |
| 3 | Collect 5+ stills and 3+ YouTube cuts; design the cover; copy in the pose of any drawn person (`characters <id>`) | Auto | Reviewed in the PR |
| 4 | Write `say`, `say_en`, `say_zh` to the `fit` numbers | Auto | |
| 5 | Read the Thai script once in chat (`script`, /qwen-voice), cut it (`voice`) and compare what was heard | Auto | Hears it in the PR |
| 6 | Render clip (subtitles follow the voice), tracks, cover, caption, first comment | Auto | |
| 7 | Check: `check`, pytest, voice starts, frames | Auto | |
| 8 | Push the PR and send the files | Auto | |
| 9 | Review | **Ask** | Changes, or ผ่าน, which merges the PR and starts steps 10 to 12 at once; can keep a clip off Instagram |
| 10 | Upload at once as a public Short with its cover; the nightly queue only catches what is left | Auto | Nothing; check Studio copyright notices next morning |
| 11 | Attach `english.mp3` and `mandarin.mp3` in Studio > Languages | Auto, Claude in Chrome | Nothing |
| 12 | Post to Instagram at once, with `--no-sources` | Auto | The owner adds sources by hand |

## What the agent cannot check

Pronunciation, emotion, pacing and sound-effect loudness need the owner's ears at step 9. Timing is checked by measuring silences.
