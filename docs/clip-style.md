# Clip style guide

Layout, graphics and writing craft for `pipeline/clip.html`, `pipeline/graphics.js`, `pipeline/kit.js`, `pipeline/scenes.js` and `pipeline/effects.js`. Rules are in `.claude/skills/ai-news-clips/SKILL.md`. The craft comes from reference reels listed in git history.

## Look

The clip wears the owner's [Prompts with facts design system](https://claude.ai/artifact/CSMhXL1cpWAccY1kucaRCk) in its light Paper theme. `pipeline/brand/` holds the logo and Space Grotesk; Thai is IBM Plex Sans Thai. Never redraw, recolour or round the logo.

Since 2026-12-28 (owner: fewer letters, minimal, pictures and video first) the screen has, top to bottom: the logo, one large picture, a motion graphic, the subtitles. The strip under the subtitles stays empty, because Shorts and Reels lay their own title and buttons over it.

- One picture at a time, edge to edge. It wipes in; a tall one moves slowly closer.
- A landscape picture or video keeps its own shape, edge to edge, never cropped, zoomed or panned, in the middle of the cream ground, with the motion graphic under it where there is one. `render` reads its shape with ffprobe into `wide`.
- A subtitle chunk follows the voice's own word times.
- `Made with AI`, small, beside the logo while a drawn or AI-made picture shows. With a motion graphic's short labels, it is the only other wording.

## The cover

`clips/<id>/cover.html` is a 1080x1920 page: a picture Gemini drew for this clip, and one Thai title set over its empty part. `make_clip.py cover <id>` shoots it and adds the logo on a paper tab in the top left corner (about 500 by 120 pixels; keep it clear). Instagram's grid shows only the middle, from 240 to 1680 pixels down, so title and drawing sit there. The clip opens on this cover while the hook is said, with the subtitles on a strip from 1500 to 1680 pixels down: no part of the title goes there, nor the one thing the drawing is about.

The design takes after the Fastwork website as it was on 2026-12-28: a bold title, a flat vector drawing, rounded shapes, much space. The colours are the channel's own Paper theme (owner, the same day). Never Fastwork's logo, name, mascot, pictures or blue.

| Part | How |
|---|---|
| Ground | plain cream `#F5F1E8`, or that with one large `#DDD6C8` or lime shape |
| Title | IBM Plex Sans Thai 700 and Space Grotesk, ink `#121417`, 100 pixels or more, two or three short lines broken between words; one keyword marked in lime `#C6F432`, as in the logo |
| Drawing | flat vector shapes in ink, white, cream and lime, one small coral accent `#FF5A36`, no outlines, no 3D |
| Photo, if any | on a white card with rounded corners and a soft shadow |

In the Gemini app choose Images, 9:16 and 2K, then ask for the scene and end with: "Flat 2D vector illustration in the style of a clean modern tech website. Flat shapes, no outlines, no texture, no 3D. Colours only: ink black #121417, white, warm cream #F5F1E8, darker cream #DDD6C8, lime green #C6F432, one small coral accent #FF5A36. Plain flat #F5F1E8 background. No blue. Minimal, airy, one focus. No text, no letters, no numbers, no logos, no real people, no border." Say which part of the picture stays empty for the title.

Start from the story's one surprising fact and ask what it would look like as an object: a thing where it doesn't belong, one thing far too large or too small, two things that clash, something missing. Look at it 200 pixels wide: if the title or the idea is gone, simplify.

## The fighters

For stories about China, security or defence, and for AI companies that compete or clash directly (owner, 2026-12-28). Inside the clip only, never on a cover.

**Look in the kit first.** The owner's 20 pictures, `D:\ai-this-week\ai-2d-clips\raw\Fighter_*.jpg`, are already cut out there: poses and names are under The AIs, below. Claude is orange, ChatGPT green, Gemini blue, Grok black.

**Have Gemini draw one** only for a pose the kit lacks, or for someone who has no fighter yet:

1. Open the owner's pictures. A fighter is bald and heavily muscled, one flat colour from head to foot, with bold ink lines and hatching, on plain white. It wears nothing and the body is smooth, with no detail.
2. In the Gemini app open Library, click the card `@gritty_martial_arts_anime`, then `Use style`. The style exists only in the owner's Gemini. Type on after it, attach the nearest of the owner's pictures as the reference, pick 3:4 and send. A few short sentences: on 2026-12-28 a short prompt took under a minute, while two longer ones sent from the Images page gave nothing in five minutes.
3. Ask for one act that stands for the news (guards, blocks, holds out a palm to refuse), seen from the front, a bare forehead, plain white background, no text. A company keeps one colour for good, near its brand's and unlike the four above.
4. Look at the result: no blood, weapon, flag or invented logo, and no face of a real person or a known character.
5. Put the brand's real logo on the forehead (`logo_` in the kit), then add it to the kit as `ai_<brand>_fight_<pose>`, as described under The kit's pictures, so the next clip reuses it. A figure seen from behind stops at the waist (`WAIST` in `cut_fighters.mjs`).

A one-off fighter that is no company, such as a guard at a gate, goes into the clip alone, with `add-image` and its `on`, with no logo.

## Graphics

`spec.graphics`, keyed `beat0`, `beat1` and so on, `close`. Give a beat one wherever it draws what the line says, a different kind each time (owner, 2026-12-30); the close always has one. The hook and the recap lines have none. Two families.

**On the panel under the picture**, a motion graphic that draws the fact. Reach for `flow` last: in the 54 clips up to 2026-12-25, `flow` and `checklist` were 73% of all graphics, so the clips looked alike.

| The line says | Graphic |
|---|---|
| Before and after, or who has more | `bars` |
| A share: 74%, one in five | `share` |
| A bill, a case or a product moving through steps | `stages` |
| Countries, or something crossing borders | `map` |
| A date that matters | `date` |
| An attack, blocked or not | `guard` |
| A setting or a rule turned on or off | `switch` |
| One thing the line is about: a ruling, a price, a leak | `prop` |
| Three to five things of one kind, named in turn | `cards` |
| A way from one place or person to the next | `path` |
| What to press, and what happens then | `click` |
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
| `prop` | one drawn thing doing what it does, with a short label | `prop`, `label`, `text` (only on a prop with a blank face) |
| `cards` | 3 to 5 cards on a belt, each in the middle as it is named | `cards` [{icon, label}], label up to 14 characters; a drawn `prop_` icon on every card or on none |
| `path` | 2 to 4 stops on a dotted road, a marker walking along it | `stops` [{icon, label}], label up to 12 characters |
| `click` | a pointer presses a drawn button, and the result drops out | `label` (the words on the button), `then`; both from the story, since it stands for a real step |
| `apps` | a drawn phone and 2 to 4 cards coming out of it | `cards` [{icon, label}], label up to 12 characters, `text` on the phone (up to 10, optional). Never a made-up app screen |
| `flow` | things joined in order | `nodes` [{icon, label}], `join` "arrow" or "line", `hot` |
| `timeline` | dates, up to the one reached | `points` [{date, label}], `at` |
| `dots` | one among many | `count`, `one`, `all` |
| `spread` | news going out | `from`, `label`, `to` |
| `gauge`, `goal` | a direction, or a target missed; never a measured value | `from`, `to`; `label`, `goal` |
| `balance` | the heavier of two | `light`, `heavy` |
| `loop` | two things feeding each other | `a`, `b` |

Labels are English, one to three words. Kinds that are lists of sentences (`checklist`, `claim`, `icons`, `quote`, `chat`, `stamp`, `page`) are still in the code, but `check` refuses them, and `items` on a `prop`.

`cues`, one word of the spoken line per part, in spoken order (`"cues": ["TikTok", "YouTube"]`), lights each part as its word is said: on `flow`, `bars`, `stages`, `map`, `date`, `switch`, `cards`, `path` and `apps`.

Icons, for `nodes` and `icon_a`/`icon_b`; `check` refuses any other name:

- People and law: `person` `users` `robot` `gavel` `scales` `capitol` `flag` `building` `school`
- Devices: `phone` `laptop` `tv` `camera` `glasses` `chip` `server` `cloud` `arm` `gear` `power` `bolt`
- Security: `shield` `lock` `unlock` `key` `eye` `bug` `alert`
- Information: `doc` `book` `chat` `mail` `code` `search` `chart` `calendar` `clock` `globe` `play` `mic`
- Drawn: `prop_` and any name under Drawn props, in `flow` and `guard` only; all of a graphic's icons are drawn or none
- Things: `money` `factory` `car` `plane` `box` `home` `drop` `seed` `bottle` `heart` `star` `check` `cross`

**On the picture itself**, without words:

| type | Shows | Fields |
|---|---|---|
| `character` | one of the owner's drawn people, on the picture's lower right | `person`, `pose`; `because` (unless the pose is neutral) |
| `ai` | an AI's mascot or fighter, there too | `who`, `pose`; `because` (unless the pose is plain) |
| `versus` | two AIs, left and right | `a` and `b` {who, pose}, `because`, `lead` ("a" or "b", only when the story puts one ahead) |
| `solo` | one drawn thing on the whole screen | `prop`; `hands` true passes it from one hand to the other and needs `because` |

Everyone the clip mentions who is in the library is drawn, except in a gentle clip (owner, 2026-12-29). Pick the pose by what the line says, and never use one pose twice for the same person in a clip:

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

## The kit's pictures

`pipeline/kit/` holds 305 pictures the owner made with Gemini or supplied (2026-12-26 and 27): `scene_` a place, `fg_` what stands in front of one, `prop_` a thing, `fx_` an effect, `ai_` an AI, `logo_` its brand's logo. Every clip shares them, so nothing is copied into a clip's folder. A drawn place, an AI, a `prop` and a drawn icon each say `Made with AI` on screen, and the closing note and the caption explain it.

To change or add one, put it in `D:/ai-this-week/ai-2d-clips` under the names in its `prompts/Kit_*.md`, run `node D:/ai-this-week/ai-2d-clips/cut_kit.mjs` (`cut_fighters.mjs` for the fighters), then `python pipeline/motion_kit.py`. The file's name is its name in a spec.

## The AIs

`{"type": "ai", "who": "Claude", "pose": "work"}`. Each wears its brand's logo. An AI is refused unless the story names it or its company (`AIS` in `motion_kit.py`), and in a gentle clip.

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
- An AI covers the picture's lower right corner; a `versus` covers both lower corners. Keep what matters out of there.

## Drawn props

`{"type": "solo", "prop": "gavel"}`. The ones in bold do something at a set moment, with its sound; the others drop in and move a little.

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

\* has a blank face, which stays blank.

A prop shows what the line says and no more: no gavel before a court has ruled, no broken shield or open lock unless something got through, no trophy or medal for a claim, no `open_box` for a model whose weights stay closed. `typing`, `picture`, `net`, `context`, `launch` and `limit` are four pictures each and can't be icons.

## Drawn places

`spec.scenes` puts a drawn place in a beat's picture box: `{"beat2": "courtroom"}`. The camera moves in for the whole beat. The right 40% is kept calm, so a drawn person can stand in front.

| name | For |
|---|---|
| `capitol` | a US bill, vote or government; refused when the story names no US body, since it is plainly the US Capitol |
| `courtroom` | a lawsuit, a ruling, an appeal |
| `press_room` | a statement, a claim |
| `newsroom` | a report, a survey |
| `stage` | a launch |
| `desk` | an app, a setting, code, a post |
| `datacenter` | chips, servers, cloud |
| `soc` | an attack, a leak, a warning |
| `chip_fab` | chip making, machines |
| `port` | exports, tariffs, trade |
| `robot_factory` | robots, production |
| `office` | jobs, hiring, layoffs, AI at work |
| `arena` | models compared |
| `race` | who is ahead, release after release |
| `coder_room` | coding with AI, one person's work |
| `agent_office` | agents working by themselves |
| `server_city` | computing power on a large scale |
| `zero_gravity` | Antigravity; something put on hold |
| `library` | training data, copyright, research |
| `app_street` | apps, stores, a new product |

A scene is for a beat with no true picture of its own: never on a beat that a picture's `on` names, never in a gentle clip. It never counts toward the 5 stills. With a drawn person, use a place only when the story says they were there, or a plain one (`desk`, `office`) for something they wrote.

## Effects

`"fx": false` in the spec turns them off; a gentle clip has none.

`spec.effects` plays one over a beat's picture, one a beat: `{"beat2": "spark"}`, or with options `{"beat4": {"name": "circle", "x": 51, "y": 34, "size": 24}}`.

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

`x` and `y` are the middle and `size` the width, in percent of the picture box, `turn` leans it in degrees. `cue`, one word of the spoken line, starts it on that word; otherwise it starts by itself in the first second. A mark must sit on the very thing the line names, so render and look at the frame. The picture under a mark holds still, and the effect goes when that picture does.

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
| A new picture wipes in | `whoosh-fast-soft` |
| A beat that starts with `แต่` | `impact-medium-soft` |
| A drawn person or an `ai` steps in | `pop-small-in` |
| A `versus` | `impact-light-firm` |
| A `solo` prop | what it does (`ACTS` in `motion_kit.py`), or `pop-small-in` |
| Recap cards 1 to 3 | `tone-step-1` to `tone-step-3` |
