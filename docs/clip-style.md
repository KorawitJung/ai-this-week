# Clip style guide

What makes a short Thai news reel hold attention, learned from eight reference reels (December 2026), and how `pipeline/clip.html` applies each lesson. Read this before writing a clip spec or changing the template.

## Languages

From clip 2026-12-16 the words on screen are English and the main voice is Thai (owner, 2026-12-15). `english.mp3` goes to YouTube as a second audio track. The caption and the YouTube title stay Thai and come from `spec.caption_th`. Older clips keep their Thai screen, so the Thai examples below show what those clips said.

| English | Thai |
|---|---|
| `title`, `hook`, `cards`, `beats`, `topics`, `takeaway`, `question`, the words in `graphics` | `say` (every slot), `cues`, `caption_th` |

From 2026-12-18 (owner) the screen is bilingual: headings English then Thai, the information Thai then English, each second language a size smaller; `beats_th`, `topics[].label_th` and `caption_th` carry the Thai, graphics stay English (`BILINGUAL_FROM`). On screen the template's own words are `Recap`, `Next:`, `Comment A or B` and `Made with AI`. The turn gets its red card when the Thai `say` line starts with `แต่`; open the English beat with `But`. An English graphic label shrinks to fit its space, and the check refuses a `flow` label too long to read.

## Reference reels

| Reel | Format | What to take |
|---|---|---|
| kamegrowx DgxLR66lPec, 88 s | Thai AI news, voiceover, motion-graphic cards | The closest model for this channel. Every point below draws on it. |
| obsidiandiffusion Dghw8jDp18B, 25 s | Before and after, 8 numbered steps | A step counter and progress bar, then a recap question. |
| natvrk DgxW-HITBTm, 43 s | Talking head teaching an "SOP for AI" | Write the style down once so the AI edits to it every time. This file is that SOP. |
| mint.sharesouls Dgw5etVguPj, 50 s | Talking head plus screen recording, split screen | Real screens of the product beat stock pictures. |
| joojhome Dg2l1hXztv_, 52 s | Talking head plus motion graphics about a set of YouTube skills | The topic line, the early proof, and ranking videos against their own channel. |
| qerchi DgzQPE6gz0V, 27 s | Voiceover over one animated world, a tool promo | One metaphor, pictures on the word, a camera that pans. Not its claims: every screen in it is marked EXAMPLE. |
| finn.marketer DgxQLnvoSJK, 56 s | Talking head over demo screens, a skill giveaway | The result first, a push at the halfway mark, the bare chat box. Not its proof: the screens behind "builds it as code" show an unrelated document. |
| DgworcmjX4n | Not studied | Instagram served no video file. |

## Lessons

1. **Hook in two lines.** Name the actor and the shock. The owner removed the on-screen extras on 2026-12-11: no `ข่าว AI` tag, no `AI สัปดาห์นี้` name and no `สรุปจบใน N วิ` promise. The only tag left is `สรุปประเด็น` on the recap cards.
2. **One idea per screen, one keyword highlighted.** KAME highlights a single word in each title in red or purple. The spec does the same with `*word*`.
3. **Make numbers the picture.** "$50,000,000,000" with "≈ 1.7 ล้านล้านบาท" under it, "x7", "-40%". When a story has a figure, give it a beat of its own and wrap the figure in `#`, as in `ใช้ไฟสูงสุด #6 GW#`. The clip shows it at 110 px on a dark card. `check` accepts the beat only when every number in it appears in the story's title or summary, so a figure can't be invented or misremembered. Write a baht conversion only when the brief gives one.
4. **Build diagrams step by step.** Cubes appear one at a time and bars fill. A still infographic is the floor. A diagram that builds in steps is better.
5. **Show progress.** Obsidian shows a segmented bar and the step number. The story scene shows one segment for each beat, filled as the clip goes.
6. **Flag the turn.** "แต่ทางนี้ไม่ง่าย!" lands as a pattern interrupt. Any beat that starts with `แต่` gets a red card.
7. **End on a question with two choices.** (Dropped from 2026-12-18 on, owner: the clip ends on the takeaway, with more story before it.) "ทิ้งห่างคู่แข่งแค่ไหน? A ... B ... คอมเมนต์มาคุยกัน". The spec's `question` (`text`, `a`, `b`) is required. The clip shows it as an A or B card, and the caption repeats it.
8. **Brand end card.** KAME closes on its logo and "ฝากกดติดตาม". The close opens with the Prompts with facts logo.
9. **Sound.** Voiceover, music and sound effects on each pop are what the reference reels have. The clip has the voiceover and the sound effects (see Sound effects); it has no music.
10. **Name the topic, and the next one.** JooJhome runs a line of topics under the picture, with the next one already showing in grey. `spec.topics` does this above the progress bar: the current topic, and `ต่อไป:` the next.
11. **Prove it early.** The GitHub page is on screen 3 seconds in, right after the claim. Here the source page's own headline (`add-proof`, an unedited screenshot) replaces the first picture at 1.5 s (`PROOF_AT`). The cover keeps the first picture.
12. **Compare a video with its own channel.** Raw views rank channel size. `make_clip.py outliers` ranks by the multiple over the channel's median, so a small channel's hit shows up. It guides hooks and cuts, never facts.
13. **Carry one metaphor through.** "Claude just plugged into your Instagram" is drawn as a car, a plug and a row of charging stations, from the first second to the last scene. One picture the viewer already knows explains the rest. A news clip may use one only when it claims no more than the story does. Bring a word or picture from the hook back in the closing line, so the end runs into the first frame and a replay feels natural; when there is no thread, reuse the hook's keyword instead.
14. **Show it on the word.** Each station lights as the voice names that app. `cues` does this for `flow` and `checklist`.
15. **Move the camera, don't cut.** The reel pans and zooms inside one scene. Here the motion-graphic panel pans from one beat's graphic to the next (0.45 s). The pictures above still wipe in, and a landscape one is never zoomed or panned.
16. **Say the result first.** The first sentence is what you get ("makes premium motion graphics completely for free"), not what the clip is about. Here the hook's `say` reaches the outcome within about 2 seconds, after one short opener at most. Pick the outcome from the story's own facts: the most surprising, most specific or highest-stakes one. Draft three hooks from different angles (the outcome, a figure, who is affected), keep the one that states its outcome most plainly, and drop any that hold the outcome back to tease. The gap a hook opens is what the clip goes on to explain, never the outcome withheld (borrowed from the `hook-writer` skill).
17. **Push once at the halfway mark.** "But it doesn't stop here" lands at 28 s of 56, as the first half runs out, and the next line pays it off. Here one middle beat does it, and the beat itself gives the new fact. A question planted in the hook or in beat 2 may be paid off by the push or the turn. Plant one only when `story.facts` answers it before the clip ends, so it never teases something the clip doesn't tell (borrowed from `short-form-video-script`).
18. **Strip the screen to the chat box.** The demo shows only an input box, a file and a large cursor, so it reads on a phone. `chat` draws this for a story about using a tool. It is marked as a mock-up; a real screenshot is still the proof.

Topics and the proof are required from clip 2026-12-14 on (`LESSONS_FROM`); older specs keep passing.

## Look

The clip wears the owner's [Prompts with facts design system](https://claude.ai/artifact/CSMhXL1cpWAccY1kucaRCk) in its light Paper theme (owner, 2026-12-13: a bright background). `pipeline/brand/` holds the logo and the Space Grotesk font, unchanged from there; Thai is IBM Plex Sans Thai. The logo is on every scene, larger on the close. The cover pattern (caret, line of text, rows of full stops ending in coral) sits under the hook and the close. Lime marks the keyword, coral the turn (`แต่`) and the call to comment. Text on lime or coral is always ink, and neither is ever a text colour on paper. Never redraw, recolour or round the logo.

## Motion graphics and matched pictures

Every beat carries a motion graphic that shows what its line says (owner, 2026-12-13). Write them in `spec.graphics`, keyed `beat0`, `beat1` and so on; `pipeline/graphics.js` draws them under the picture.

| type | Shows | Fields |
|---|---|---|
| `flow` | things joined in order | `nodes` [{icon, label}], `join` "arrow" or "line", `hot` |
| `checklist` | points ticked one by one | `items` |
| `timeline` | dates, up to the one reached | `points` [{date, label}], `at` |
| `dots` | one among many | `count`, `one`, `all` |
| `spread` | news going out | `from`, `label`, `to` |
| `gauge`, `goal` | a direction, or a target missed; never a measured value | `from`, `to`; `label`, `goal` |
| `balance` | the heavier of two | `light`, `heavy` |
| `loop` | two things feeding each other | `a`, `b` |
| `sign`, `stamp`, `pulse` | a signing, a verdict, a heart that weakens | `label`; `text`, `note`; `label` |
| `chat` | a request typed into a bare chat box and sent | `ask`; `file` (optional) |

`flow` and `checklist` also take `cues`: one word from the spoken line for each part, in spoken order, as in `"cues": ["TikTok", "YouTube"]`. Every part starts faint and lights up about when its word is said. The voice files have no word timings, so the time is estimated from the word's place in the line; on three lines of the 13 Dec clips it was within about 0.4 s of the voice.

A number in a graphic must be in the story, and the check refuses it otherwise. Give each image an `"on"` (`hook`, `beat3`, `card1`) so it shows while its line is read. Once one image has an `on`, every beat and card needs at least one.

## A story about a loss

Set `"tone": "gentle"` in the spec: every line is read softly, never excited. Write no `!`, say plainly what is not confirmed, and ask for a memory, not an opinion. `"hashtags"` replaces the AI ones when the story isn't about AI.

## Voiceover

From 2026-12-18 (owner) every clip is voiced by Andrew (`en-US-AndrewMultilingualNeural`, edge-tts, free): `"voice": "edge"`, Thai main track from `say`, English track `english.mp3` from `say_en`, Mandarin track `mandarin.mp3` from `say_zh`. Clips before that used ElevenLabs (`"voice": "elevenlabs:<voice id>"`, `eleven_v3`, Liam) and keep working. A line that hasn't changed reuses its file. The edge-tts notes below apply to Andrew.

From 2026-12-18 (owner) the Thai voice reads English names, acronyms and figures in Thai (`thai_accent.py`, glossary `pipeline/say_th.json`), every track runs at 1.5x throughout, and a clip is 90 seconds at most. Write to that length: about 10 to 12 beats.

`"voice"` in the spec turns it on. `render` speaks one line per slot with edge-tts (`VOICE`, Thalita at normal speed, the owner's choice of 2026-12-11), and each card and beat lasts as long as its own line, so the clip runs about 65 s instead of 49. `"say"` gives the spoken line for a slot. It is required for every slot once the screen is English. Write it as a presenter talking to the viewer: a short opener, a rhetorical question, a pause (`...`) before the turn, and no ครับ or ค่ะ, since the voice is female and the style is borrowed. Borrow the delivery only, never a real person's voice or catchphrases. Loanwords in `SAY_EN` (เลเยอร์ → layer) are swapped for English spellings so the voice says them in English. The screen text is not changed. AI is spoken เอไอ. English runs are spoken 20% slower than the Thai so they come out clear, and every part is trimmed of the silence edge-tts adds, so Thai and English run on without a gap. edge-tts can't set an emotion, so `MOODS` varies rate and pitch per line: the hook and lines with `!` excited, `?` asking, a line starting with แต่ serious, the rest bright. End a `say` line with `!` to lift it.

## Landscape sources

A landscape picture or video (news photos, Gemini and YouTube video) is shown whole on a blurred copy of itself (a video uses its middle review frame), never cropped to fill the vertical frame, and it doesn't zoom or pan, so no edge is lost (owner's rule, 2026-12-11). `render` reads each file's size with ffprobe and sets `wide`.

## Not copied, on purpose

- qerchi asks viewers to comment a word to get a link by DM. Clips here close on the takeaway; clips before 2026-12-18 closed on an A or B question.
- finn.marketer asks for a follow and a comment word to get the file, and names the series on screen. Neither fits the owner's rules here.
- KAME prints a small source line at the bottom of each card. This channel keeps every source in `comment.txt`, never on screen or in the caption (owner, 2026-12-14).
- `short-form-video-script` and `hook-writer` suggest a hook that keeps its outcome back, a rote follow or like call to action, and a length of 15 to 35 seconds. This channel states the result first, uses its own closing line, and runs 45 seconds or more with real background, never padding.
- Photos of real people stay news photos with a source. Never generate one.

## Order

Hook, story, then the three cards as a recap (`สรุปประเด็น` tag, first card line opens with สรุปประเด็น), then the close. Read speed per part is `TEMPO`: hook 1x, story 1.25x, recap 1.5x, close 1.25x (owner, 2026-12-11). The spoken file is cached at 1x and sped up into a second file, so changing a speed costs no ElevenLabs characters.

## Sound effects

`render` adds them to every clip that has a voice; nothing is chosen by hand (owner, 2026-12-14). `sound_effects()` works out the moments from the spec, and each sound comes down under the voice by the amount its kit gives. The files are in `pipeline/sfx/`.

| On screen | Sound |
|---|---|
| The proof page or a new beat slides in | `whoosh-fast-soft` |
| A beat with a `#figure#` | `data-number-land` |
| A beat that starts with `แต่` | `impact-medium-soft` |
| A `flow` node, the point a `timeline` reaches | `pop-small-in` |
| A `checklist` tick | `writing-pen-tick` |
| A `stamp` lands | `impact-light-firm` |
| A `chat` request is typed, then sent | `keyboard-typing-steady-medium`, `click-button-medium` |
| Recap cards 1 to 3 | `tone-step-1` to `tone-step-3` |
| The A or B question (clips before 2026-12-18) | `pop-medium-in` |

A clip with `"tone": "gentle"` gets none, and `"sfx": false` turns them off for one clip. After changing when something moves in `clip.html` or `graphics.js`, change `sound_effects()` too.

## Loudness

Every spoken line goes through `LEVEL` (compressor, dynaudnorm, loudnorm to -16 LUFS) after its speed change, so lines don't swing between excited and serious, and a line's end doesn't fade (owner, 2026-12-11). Measured on clips 2026-12-11: line-to-line spread dropped from about 10.5 LU to 0.3 to 1.6 LU.
