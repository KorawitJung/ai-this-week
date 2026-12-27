# Clip style guide

Layout, graphics and writing craft for `pipeline/clip.html`, `pipeline/graphics.js`, `pipeline/kit.js`, `pipeline/scenes.js` and `pipeline/effects.js`. Rules are in `.claude/skills/ai-news-clips/SKILL.md`. The craft comes from reference reels listed in git history.

## Look

The clip wears the owner's [Prompts with facts design system](https://claude.ai/artifact/CSMhXL1cpWAccY1kucaRCk) in its light Paper theme. `pipeline/brand/` holds the logo and Space Grotesk; Thai is IBM Plex Sans Thai. The logo is on every scene, larger on the close. The cover pattern sits under the hook and the close. Lime marks the keyword, coral the turn. Text on lime or coral is ink; neither is a text colour on paper. Never redraw, recolour or round the logo.

The template's own words are `Recap`, `Next:` and `Made with AI`. An English graphic label shrinks to fit; `check` refuses a `flow` label too long to read.

- One idea per screen, one `*word*` highlighted.
- A figure gets its own beat, wrapped in `#`, shown at 110 px on a dark card. Write a baht conversion only when the source gives one.
- The story scene shows a segmented progress bar, one segment per beat. The topic line above it shows the current topic and `Next:` the next.
- The panel pans from one beat's graphic to the next (0.45 s) instead of cutting. Help it by carrying something over: the last thing in one graphic is the first in the next. Pictures above wipe in.
- A landscape picture or video is shown whole on a blurred copy of itself (a video uses its middle review frame), never cropped, zoomed or panned. `render` reads its size with ffprobe and sets `wide`.
- The cover is the first picture, not the proof.

## Motion graphics

Write them in `spec.graphics`, keyed `beat0`, `beat1` and so on. Pick by what the line says, and reach for `flow` last: in the 54 clips up to 2026-12-25, `flow` and `checklist` were 73% of all graphics, so the clips looked alike.

| The line says | Graphic |
|---|---|
| Before and after, or who has more | `bars` |
| A share: 74%, one in five | `share` |
| A bill, a case or a product moving through steps | `stages` |
| Countries, or something crossing borders | `map` |
| A date that matters | `date` |
| An attack, blocked or not | `guard` |
| A setting or a rule turned on or off | `switch` |
| Someone claims it, a paper reports it, it is confirmed | `claim` |
| One thing the line is about: a ruling, a price, a leak | `prop` |
| What one AI does, gets or refuses | `ai` |
| Two AIs set against each other | `versus` |
| The one line to remember, a turn, something handed over | `solo` |
| Who published it, and what the page says | `page` |
| Three to five things of one kind, named in turn | `cards` |
| A way from one place or person to the next | `path` |
| What to press, and what happens then | `click` |
| Things that each have a clear symbol of their own | `icons` |
| What an app or a phone brings | `apps` |

| type | Shows | Fields |
|---|---|---|
| `bars` | 2 to 4 amounts in one unit, to scale from zero | `rows` [{label, value}], `hot` (the last) |
| `share` | people, or 100 squares, with the part filled | `value` ("1 in 5" or "74%"), `label`, `rest` (optional) |
| `stages` | 2 to 4 steps and where it stands | `stages` [{label, state}], state `done`, `now`, `next` or `stopped` |
| `map` | 1 to 4 places on a world map | `places` (names in `PLACES` in `kit.js`), `link` true draws lines from the first, `hot` (the first) |
| `date` | 1 to 3 calendar pages | `dates` [{top, big, label, note}], top and big up to 7 characters, `hot` (the last) |
| `guard` | arrows meeting a shield | `by`, `what`, `held` (false when some got through), `icon_a`, `icon_b`, `note` |
| `switch` | a switch flipping, and up to 3 things it turns on or off | `label`, `to` "on" or "off", `items`, `still` (true when nobody flips it) |
| `claim` | how sure it is | `who`, `says`, `level` `alleged`, `claimed`, `reported` or `confirmed`, `icon_a`, `note` |
| `prop` | one drawn thing doing what it does, with a label and up to 3 short lines | `prop`, `label`, `items`, `text` (only on a prop with a blank face) |
| `ai` | an AI's mascot or fighter, with a label and up to 3 short lines | `who`, `pose`, `label`, `items`; `because` (unless the pose is plain) |
| `versus` | two AIs on their name plates, a badge landing between them | `a` and `b` {who, pose, label}, `because`, `lead` ("a" or "b", only when the story puts one ahead; its plate is lime) |
| `solo` | the whole screen: one prop and the beat's Thai line, its `*word*` large | `prop`, `text` (only on a prop with a blank face), `hands` true passes the prop from one hand to the other and needs `because` |
| `page` | the whole screen: the proof shot, leaning and coming closer, over the Thai line | none |
| `cards` | 3 to 5 cards on a belt, each in the middle as it is named | `cards` [{icon, label}], label up to 14 characters; a drawn `prop_` icon on every card or on none |
| `path` | 2 to 4 stops on a dotted road, a marker walking along it | `stops` [{icon, label}], label up to 12 characters |
| `click` | a pointer presses a drawn button, and the result drops out | `label` (the words on the button), `then`; both from the story, since it stands for a real step |
| `icons` | 2 to 4 rows, each with its icon; four stand two by two | `lines` [{icon, label}], label up to 26 characters, 16 when there are four |
| `apps` | a drawn phone and 2 to 4 cards coming out of it | `cards` [{icon, label}], label up to 12 characters, `text` on the phone (up to 10, optional). Never a made-up app screen |
| `flow` | things joined in order | `nodes` [{icon, label}], `join` "arrow" or "line", `hot` |
| `checklist` | points ticked one by one | `items` |
| `timeline` | dates, up to the one reached | `points` [{date, label}], `at` |
| `dots` | one among many | `count`, `one`, `all` |
| `spread` | news going out | `from`, `label`, `to` |
| `gauge`, `goal` | a direction, or a target missed; never a measured value | `from`, `to`; `label`, `goal` |
| `balance` | the heavier of two | `light`, `heavy` |
| `loop` | two things feeding each other | `a`, `b` |
| `sign`, `stamp`, `pulse` | a signing, a verdict, a heart that weakens | `label`; `text`, `note`; `label` |
| `chat` | a request typed into a bare chat box and sent, marked as a mock-up | `ask`; `file` (optional) |
| `character` | one of the owner's drawn people, with a label and up to 3 short lines | `person`, `pose`, `label`; `because` (unless the pose is neutral), `items` |
| `quote` | a drawn person beside their exact words | `person`, `pose` (neutral), `quote`, `from` (where it was said) |

A drawn person stands on the panel's right side and rises over the picture, sliding in 0.15 s into the beat. Labels keep to the left 340 px: about 14 characters stay large, 24 is the limit. Pick the pose by what the line says:

| The line | Pose |
|---|---|
| Weighs two options, still undecided | `p38` |
| Posts online | `p29`, `p30` |
| Warns, asks to slow down or stop | `p13`, `p14` |
| Rejects, bans | `p16` |
| Shows a report, a rule, a document | `p25`, `p26` |
| Launches on stage | `p09`, `p12` |
| Testified in person | `p11` |
| No figure given, no answer | `p41`, only when the story says so |

`p49` to `p52` differ by person. The `e` close-ups are cut off at the shoulders and are refused.

Icons, for `nodes` and `icon_a`/`icon_b`; `check` refuses any other name:

- People and law: `person` `users` `robot` `gavel` `scales` `capitol` `flag` `building` `school`
- Devices: `phone` `laptop` `tv` `camera` `glasses` `chip` `server` `cloud` `arm` `gear` `power` `bolt`
- Security: `shield` `lock` `unlock` `key` `eye` `bug` `alert`
- Information: `doc` `book` `chat` `mail` `code` `search` `chart` `calendar` `clock` `globe` `play` `mic`
- Drawn: `prop_` and any name under Drawn props, in `flow` and `guard` only; all of a graphic's icons are drawn or none
- Things: `money` `factory` `car` `plane` `box` `home` `drop` `seed` `bottle` `heart` `star` `check` `cross`

`cues` on `flow`, `checklist`, `character`, `ai` and `prop` (their `items`), `bars`, `stages`, `map`, `date`, `switch` (its `items`), `cards`, `path`, `icons` and `apps`: one word from the spoken line per part, in spoken order (`"cues": ["TikTok", "YouTube"]`). Each part starts faint and lights when its word is said. The second comes from the voice itself; voice files made before 2026-12-27 have no word times, and so does a line the service would not time after three tries; there it is estimated, about 0.4 s off. Once one image has an `on`, every beat and card needs at least one, or a drawn place.

## The whole screen

`{"beat4": {"type": "solo", "prop": "folder", "text": "Data"}}` clears the screen for one thing and one sentence (owner, 2026-12-27, after a reference Short). Use 2 or 3 a clip, `page` once at most, never side by side, so they break up the usual layout. The Thai line needs exactly one `*word*`: it stands alone, large, and the rest is small. Nothing else goes on that beat: no picture, drawn place or effect. `page` never changes the page, it only leans it.

## The kit's pictures

`pipeline/kit/` holds 305 pictures the owner made with Gemini or supplied (2026-12-26 and 27): `scene_` a place, `fg_` what stands in front of one, `prop_` a thing, `fx_` an effect, `ai_` an AI, `logo_` its brand's logo. Every clip shares them, so nothing is copied into a clip's folder. A drawn place, an AI, a `prop` and a drawn icon each say `Made with AI` on screen, and the closing note and the caption explain it.

To change or add one, put it in `D:/ai-2d-clips` under the names in its `prompts/Kit_*.md`, run `node D:/ai-2d-clips/cut_kit.mjs` (`cut_fighters.mjs` for the fighters), then `python pipeline/motion_kit.py`. The file's name is its name in a spec.

## The AIs

`{"type": "ai", "who": "Claude", "pose": "work", "label": "Checks its work"}`. Each wears its brand's logo, and the logo stands beside the name again. An AI is refused unless the story names it or its company (`AIS` in `motion_kit.py`), in a gentle clip, and on more than 3 beats.

| who | Mascot | Poses |
|---|---|---|
| `Claude`, `ChatGPT`, `Gemini`, `Grok`, `Antigravity` | a sun, a sprout in a space helmet, a star, a cat, an astronaut | `hello` `explain` `think` `work` `win` `worried` `surprised` `sleep` |
| `Copilot`, `Cursor`, `DeepSeek`, `Perplexity`, `Meta AI`, `Qwen`, `Kimi`, `Mistral` | a pilot, a cube, a whale, an owl, a sprite, a capybara, a rabbit, a cat | `hello` `work` `win` `worried` |

Four also come as fighters, whole (`fight_`) or as a face in a frame (`face_`):

| who | Fighter poses |
|---|---|
| `Claude` | `fight_arms_crossed` `fight_block` `fight_guard` `fight_lunge` `fight_strike` `fight_back`, `face_glare` `face_smirk` `face_stern` `face_strain` |
| `ChatGPT` | `fight_punch` `fight_back`, `face_smirk` |
| `Gemini` | `fight_palm` `fight_stance`, `face_smirk` |
| `Grok` | `fight_power` `fight_crouch` `fight_kick`, `face_grin` |

- `hello` waves: the raised hand is cut out of the picture itself (`WAVES` in `kit.js`), so the face and the logo stay as drawn. A new mascot with a `hello` needs its line there.
- `hello`, `explain`, `think` and `work` are plain. Every other pose, every fighter and every `versus` needs `because`: two or more of the story's own words for that result, feeling or contest.
- Mascots suit most news. Fighters are for a contest the story reports, or an AI that blocks or refuses something. Keep the two styles apart within one `versus`.
- `win` in a `versus` goes only to the `lead`. No `lead` when the only source is the winner's own claim; say whose test it is in the line.
- Pick the poses the same way for every company, Anthropic's included.
- An AI covers the picture's lower right corner; a `versus` covers both lower corners, so its `Made with AI` tag moves to the top.

## Drawn props

`{"type": "prop", "prop": "gavel", "label": "Stop sales now"}`. The ones in bold do something at a set moment, with its sound; the others drop in and move a little.

- Law: **`gavel`** (strikes), `scales`, `bill`, `ballot_box`, **`rubber_stamp`** (presses)
- Security: **`lock_open`** (closed, then opens), **`lock_closed`** (open, then closes), **`shield_cracked`** (breaks), **`shield_whole`** (takes a blow and holds), `magnifier`
- Files: `folder`\*, `folder_open`
- News: `press_mic`, `newspaper`, `dossier`, `megaphone`, `speech_bubble`\*
- Time: **`calendar`**\* (a page tears off), `clock_face`, **`hourglass`** (turns over)
- Money: `coin`\*, `coins_high` (a low pile grows), `coins_low` (a high pile shrinks), `price_tag`\*
- Chips and power: `ai_chip`, `wafer`, `memory_stick`, `server_rack`, `power_plug`
- Screens: `phone_blank`\*, `laptop_blank`\*, `window_blank`\*, `app_tile`\*, `cursor`
- Robots and work: `robot_humanoid`, `robot_arm`, `hard_hat`, `id_badge`, **`car`** (drives in)
- World: `globe`, `flag_us`, `flag_china`, `flag_eu`; a flag only when the story names the country
- Using an AI: **`typing`**, `prompt_bar`, `chat_window`, `voice`, `video`, **`picture`** (paints itself), `research`
- Building with AI: `code_editor`, `terminal`, `bug`, `api_key`, `connector`, `tool_belt`, `agent_boss`, `agent_team`
- Inside a model: **`net`**, `weights`, `memory`, **`context`** (fills up and spills), `dizzy` (a made-up answer), `mask` (a fake)
- Release, limits, ranking: **`launch`** (a box bursts open), `open_box` (opened to all), `vault` (kept closed), **`limit`** (runs into the red), `barrier`, **`versus`**, `leaderboard`, `medal`, `finish_flag`
- Results and gadgets: `trophy`, `winner_podium`, `smart_glasses`, `camera`, `grad_cap`

\* has a blank face: `text`, up to 10 characters, goes on it (`"text": "$67.50"`).

A prop shows what the line says and no more: no gavel before a court has ruled, no broken shield or open lock unless something got through, no trophy or medal for a claim, no `open_box` for a model whose weights stay closed. `typing`, `picture`, `net`, `context`, `launch` and `limit` are four pictures each and can't be icons.

## Drawn places

`spec.scenes` puts a drawn place in a beat's picture box: `{"beat2": "courtroom"}`, or `{"beat3": {"name": "stage", "text": "Opus 5.6"}}`. The camera moves in for the whole beat. The right 40% is kept calm, so a drawn person can stand in front.

| name | For |
|---|---|
| `capitol` | a US bill, vote or government; refused when the story names no US body, since it is plainly the US Capitol |
| `courtroom` | a lawsuit, a ruling, an appeal |
| `press_room` | a statement, a claim |
| `newsroom` | a report, a survey; `text` goes on the big screen |
| `stage` | a launch; `text` is the name on the screen |
| `desk` | an app, a setting, code, a post; `text` is the window's title |
| `datacenter` | chips, servers, cloud |
| `soc` | an attack, a leak, a warning |
| `chip_fab` | chip making, machines |
| `port` | exports, tariffs, trade |
| `robot_factory` | robots, production |
| `office` | jobs, hiring, layoffs, AI at work |
| `arena` | models compared; `text` goes on the big screen |
| `race` | who is ahead, release after release |
| `coder_room` | coding with AI, one person's work |
| `agent_office` | agents working by themselves |
| `server_city` | computing power on a large scale |
| `zero_gravity` | Antigravity; something put on hold |
| `library` | training data, copyright, research |
| `app_street` | apps, stores, a new product |

A scene is for a beat with no true picture of its own: at most 3 a clip, never on a beat that a picture's `on` names, never in a gentle clip. It never counts toward the 5 stills. With a drawn person, use a place only when the story says they were there, or a plain one (`desk`, `office`) for something they wrote.

## Effects

These run by themselves. `"fx": false` in the spec turns every effect off; a gentle clip has none.

| When | On screen |
|---|---|
| A beat's Thai line | each word comes out of a blur as it is said; words the voice does not say come between their neighbours |
| A `*word*` | a lime marker sweeps over it |
| A `#figure#` | its digits roll for 0.6 s and stop on the value |
| A beat that starts with `แต่` | its card drops in and shakes once, and the frame flashes coral |
| The first beat of a new topic | a lime band with the topic's name crosses the picture for 0.95 s |

`spec.effects` plays one over a beat's picture, at most 3 a clip: `{"beat2": "spark"}`, or with options `{"beat4": {"name": "circle", "x": 51, "y": 34, "size": 24}}`.

| name | For |
|---|---|
| `impact`, `crack` | a blow; something broken or banned. The crack stays |
| `puff` | something appears or is gone |
| `spark` | chips, power, a connection |
| `alarm` | an attack, a leak, a warning; stays in the corner |
| `confetti` | a launch or a record the story reports, never bad news |
| `focus`, `speed` | look here; things speed up |
| `claude`, `chatgpt`, `gemini`, `grok`, `antigravity` | that AI arrives or answers, in its brand's colours; refused when the story does not name it |
| `send`, `tokens` | a request goes out; text turns into tokens |
| `glitch` | an outage, a wrong answer |
| `levelup`, `clash` | a better version the story measures; two rivals meet |
| `blur` | a change of place or time: the whole beat leaves in a blur and the next comes out of it. Takes no `cue` |
| `peek` | a big drawn `prop` looks round the picture's lower corner, `side` "right" (the usual) or "left". Pick the side away from a face. It says it is a drawing |
| `circle`, `arrow`, `cross`, `underline` | a pen mark on a real picture. Needs `x`, `y` and `size` |
| `note` (40 characters), `card` (12), `sticky` (28) | words on paper stuck over the picture. Needs `text` |

`x` and `y` are the middle and `size` the width, in percent of the picture box, `turn` leans it in degrees. `cue`, one word of the spoken line, starts it on that word; otherwise it starts by itself in the first second, after a new topic's band. A mark must sit on the very thing the line names, so render and look at the frame. The picture under a mark holds still, and the effect goes when that picture does.

After changing the kit, a picture, a scene or an effect, run `python pipeline/preview_kit.py kit.mp4` and watch it: 14 real beats from published clips, redrawn. `python pipeline/preview_kit.py ai.mp4 ai` does the same for the AIs and their pictures, with 9, and `python pipeline/preview_kit.py moves.mp4 moves` for `cards` to `apps`, the wave, `blur` and `peek`, with 7.

## Writing

- **Hook.** Name the actor and the outcome. Pick the most surprising, specific or highest-stakes fact. Draft three hooks (the outcome, a figure, who is affected) and keep the plainest. The gap a hook opens is what the clip explains, never the outcome held back.
- **Plant and pay off.** A question planted in the hook or beat 2 may be paid off by the push or the turn, only when `story.facts` answers it.
- **Turn.** A beat starting with `แต่` lands as a pattern interrupt; put a pause (`...`) before it.
- **Thread.** Bring a word or picture from the hook back in the takeaway, so a replay runs on naturally. With no thread, reuse the hook's keyword.
- **Presenter voice.** Talk to the viewer: a short opener, a rhetorical question, a pause. No ครับ or ค่ะ. Never borrow a real person's voice or catchphrases. No follow calls or comment-a-word asks.
- **Gentle tone.** Say plainly what is not confirmed.

## Voice processing

The Thai track is Long An Lu Feng (owner, 2026-12-27): one reading of the whole script, made in chat from `make_clip.py script <id>`, then cut by `make_clip.py voice <id> FILE.mp3` at its pauses into one file per line, with the second each word is said. The whole reading is levelled once, so its rise and fall stays. A line with no reading stops the render. Nothing in this repository calls Qwen: the owner's plan forbids scripts.

Older clips and the extra tracks are Andrew. edge-tts can't set an emotion, so `MOODS` varies rate and pitch per line: the hook and `!` lines excited, `?` asking, `แต่` serious, the rest bright. AI is spoken เอไอ. English runs inside a Thai line are spoken 20% slower and every part is trimmed of edge-tts silence, so Thai and English run on without a gap. Unchanged lines reuse their cached file. `LEVEL` (loudnorm -16 LUFS) keeps lines even.

## Sound effects

`sound_effects()` times them from the spec, under the voice by each kit's amount (`pipeline/sfx/`). After changing when something moves in `clip.html` or `graphics.js`, change `sound_effects()` too; for `kit.js`, change `sounds()` in `motion_kit.py`.

| On screen | Sound |
|---|---|
| The proof page or a new beat slides in, or a new topic's band | `whoosh-fast-soft` |
| A beat with a `#figure#` | `data-countup-short`, then `data-number-land` |
| A beat that starts with `แต่` | `impact-medium-soft` |
| A `flow` node, the point a `timeline` reaches | `pop-small-in` |
| A `character` line, a `bars` row, a `stages` step, a `map` place, a `share`, a `claim`, or a part of `cards`, `path`, `icons` or `apps` appears | `pop-small-in` |
| A `click` is pressed, then its result | `click-button-medium`, `pop-small-in` |
| A `date` page turns | `props-page-turn` |
| A `switch` flips | `click-toggle-medium` |
| A `guard` shield goes up, or lets one through | `mechanical-lock-light`, `impact-light-firm` |
| A `checklist` tick | `writing-pen-tick` |
| A `stamp` or a `versus` badge lands | `impact-light-firm` |
| An `ai` or one of its lines appears | `pop-small-in` |
| A `chat` request is typed, then sent | `keyboard-typing-steady-medium`, `click-button-medium` |
| Recap cards 1 to 3 | `tone-step-1` to `tone-step-3` |
