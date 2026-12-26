# Clip style guide

Layout, graphics and writing craft for `pipeline/clip.html` and `pipeline/graphics.js`. Rules are in `.claude/skills/ai-news-clips/SKILL.md`. The craft comes from reference reels listed in git history.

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

Write them in `spec.graphics`, keyed `beat0`, `beat1` and so on.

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

`cues` on `flow`, `checklist` and `character`: one word from the spoken line per part, in spoken order (`"cues": ["TikTok", "YouTube"]`). Each part starts faint and lights when its word is said. Timing is estimated from the word's place in the line (about 0.4 s off), so check a frame. Once one image has an `on`, every beat and card needs at least one.

## Writing

- **Hook.** Name the actor and the outcome. Pick the most surprising, specific or highest-stakes fact. Draft three hooks (the outcome, a figure, who is affected) and keep the plainest. The gap a hook opens is what the clip explains, never the outcome held back.
- **Plant and pay off.** A question planted in the hook or beat 2 may be paid off by the push or the turn, only when `story.facts` answers it.
- **Turn.** A beat starting with `แต่` lands as a pattern interrupt; put a pause (`...`) before it.
- **Thread.** Bring a word or picture from the hook back in the takeaway, so a replay runs on naturally. With no thread, reuse the hook's keyword.
- **Presenter voice.** Talk to the viewer: a short opener, a rhetorical question, a pause. No ครับ or ค่ะ. Never borrow a real person's voice or catchphrases. No follow calls or comment-a-word asks.
- **Gentle tone.** Say plainly what is not confirmed.

## Voice processing

edge-tts can't set an emotion, so `MOODS` varies rate and pitch per line: the hook and `!` lines excited, `?` asking, `แต่` serious, the rest bright. AI is spoken เอไอ. English runs inside a Thai line are spoken 20% slower and every part is trimmed of edge-tts silence, so Thai and English run on without a gap. Unchanged lines reuse their cached file. `LEVEL` (loudnorm -16 LUFS) keeps lines even.

## Sound effects

`sound_effects()` times them from the spec, under the voice by each kit's amount (`pipeline/sfx/`). After changing when something moves in `clip.html` or `graphics.js`, change `sound_effects()` too.

| On screen | Sound |
|---|---|
| The proof page or a new beat slides in | `whoosh-fast-soft` |
| A beat with a `#figure#` | `data-number-land` |
| A beat that starts with `แต่` | `impact-medium-soft` |
| A `flow` node, the point a `timeline` reaches | `pop-small-in` |
| A `character` line appears | `pop-small-in` |
| A `checklist` tick | `writing-pen-tick` |
| A `stamp` lands | `impact-light-firm` |
| A `chat` request is typed, then sent | `keyboard-typing-steady-medium`, `click-button-medium` |
| Recap cards 1 to 3 | `tone-step-1` to `tone-step-3` |
