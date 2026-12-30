---
name: ai-news-clips
description: Make ai-this-week's 9:16 AI-news reels, 2 a day, picked from every article on the ai-news-dashboard and never a story clipped before. Sonnet drafts, Opus gathers images and renders, the owner reviews and says ผ่าน. Use when the owner says ทำคลิปข่าว, ทำคลิปจาก Morning brief, ทำ 5 ข่าววันนี้, or names a brief item to turn into a clip.
---

# AI news clips

The single source of clip rules; `make_clip.py check` enforces most. Craft: `docs/clip-style.md`. The owner watches each clip and says ผ่าน (merge that PR and post it now on YouTube and Instagram, steps 9 to 12); everything else runs without asking.

Clips dated before 2026-12-28 are frozen: `check` only loads them; `render`, `english`, `mandarin` and `fit` refuse them. Their rules are in git.

## Rules

**Stories and facts**
- Make 2 clips a day (`CLIPS_PER_DAY`), picked from every article on the dashboard (`DASHBOARD_ARTICLES`, about 40 a day), not only the Morning brief top 5: the strongest stories (most newsworthy, best sourced, enough footage). `make_clip.py stories` lists the articles with every story already clipped left out; `check` and `draft` refuse a story clipped before (same url, page or English title). Never Thai politics or lottery (`check` refuses them).
- Facts only from the dashboard and the pages the clip cites. Background goes in `story.facts` as `{"text", "url"}` with the page it was read on. A figure in `say` or `say_en` must be in the story; "over 17,000" may stand for 17,151 (`check`). Keep the source's certainty: a report stays "มีรายงานว่า".
- An owner-named story not on the dashboard: write `content/clips/<date>-<n>.json` by hand (facts in `story.summary_th`, pages in `story.url`, `story.pages`). A draft from an English-only article keeps the English in `story.title_th` and `summary_th`; rewrite them in Thai from the article.
- A death, disaster or loss gets `"tone": "gentle"`: read softly, no `!`, no halfway push, no sound effects, and its own `"hashtags"` when it isn't about AI.

**Length and shape**
- 45 to 70 seconds: `render` refuses under 45 or over 70, `check` a rendered clip over 70. Fill with sourced background and footage, never padding.
- `fit <spec>` prints each slot's seconds, the English words and Mandarin characters that fit, and `_total_seconds`, and warns over 67 s. Write to 67 s; over it, cut the weakest beats (every per-beat field, renumbered).
- About 6 to 7 beats, including background, causes and what comes next. Every beat reads alone.
- Order: hook, story, three recap lines (`card0` to `card2`), close. The close reads the takeaway and ends the clip: no question, no call to comment.
- Hook: the hook's `say` gives the outcome within about 2 seconds, after one short opener at most.
- Halfway push: one middle beat opens with a push such as `ยังไม่จบแค่นี้!` and gives the strongest fact not yet told. A turn (`แต่`) there is the push.
- One thread: one everyday picture for the story, chosen from what the facts do, never a pun, claiming no more than the story. It shows in the hook, the cover, some pictures and the takeaway. None if nothing fits or the story is a loss.

**Pictures and footage**
- At least 5 different stills from news pages (`draft --also URL`) and Wikimedia Commons (`commons`: CC0, PD, CC BY or CC BY-SA, author kept). Never ask the owner for Gemini images. In the clip itself use only the fighters below; they never count toward the 5.
- The picture is the clip (owner, 2026-12-28): one large picture or video on the cream ground, sometimes a motion graphic under it, and the subtitles. A cut that moves comes before a still, a photo before a drawing.
- Every beat and recap line has something true to show, set by `on` (`check`): a cut, a still, a drawn place, a `solo`, or an earlier picture that also shows what the line says (its entry again in `images`, with the new `on`). A line over about 4 seconds takes two or more. The close takes `on: "close"`. The hook takes none: the clip opens on its cover.
- Never a picture that is mostly words: a headline, a link card, a page of settings or code. Take the photo, the product or the place instead. A wide picture or video keeps its own shape, edge to edge: never cropped, zoomed or cut to fill (owner, 2026-12-28). `render` does this by itself.
- At least 3 YouTube cuts (`add-youtube`, 10 s at most) from `YT_CHANNELS` only; standard licence allowed; not counted in the 5 stills. Pick them without asking. If fewer than 3 honest cuts exist, say how many; never use footage of another event.
- `media_exception` in the spec opens other YouTube channels and X posts (`add-x`) for one clip. Only the owner grants it.
- Every image shows the story's own subject (people, company, product, place); cut a person the story doesn't name. Never generate a photo of a real person.
- **The clip opens on its cover** (owner, 2026-12-28): `cover.jpg` fills the screen while the hook is said, with the subtitles on a black strip. The hook takes no picture, graphic, place or effect (`check`). So design the cover before `render`, and let the hook's `say` say what its title says.
- **What shows is what is being said** (owner, 2026-12-30). A line that names a person or a company opens with that name, and its picture and drawing are of them: never one person's drawing over another's portrait, or a picture the line does not mention. Two people take two lines. Pictures on one line share its time equally, so put them in the order the voice names them.
- **Use the kit widely** (owner, 2026-12-30): give a beat a motion graphic, a drawn person or a mascot wherever one fits its line, with a different kind each time, plus drawn places and effects. It must match the line; one that only decorates is wrong. The `close` always has one, which brings the thread back. A recap line never has one (`check`). Never the same graphic twice. Pick by what the line says, from the tables in `docs/clip-style.md`. A motion graphic sits under the picture and draws the fact: amounts, a share, steps, places, dates, a switch, a route. Its labels are English, one to three words, and only what the drawing can't be read without. `cues` light each part on its spoken word: set them on every kind that takes them, in the order the voice says them. `check` refuses kinds that are lists of sentences.
- `character` (a drawn person) and `ai` or `versus` (mascots) stand on the picture; `solo`, up to 3 a clip and never side by side, fills the screen with one drawn thing. These four hold no words.
- **Fighters** (owner, 2026-12-28) suit stories about China, security or defence, and stories where AI companies compete or clash directly. As many beats as fit. **In the clip only, never on a cover.** Claude, ChatGPT, Gemini and Grok have theirs in the kit: use those through `ai` and `versus`. Only for a pose the kit lacks, or anyone else, have Gemini draw one in the owner's saved style `@gritty_martial_arts_anime`, through Claude in Chrome, without asking. How: `docs/clip-style.md`, The fighters. A fighter is always made up, never like a real person, with no flag or national symbol unless the story is about that state. It stands for a company or an act (guards, blocks, refuses, breaks in), never for a nationality as the villain. The act claims no more than the news: no strike for a suspicion, no fall unless something failed. No blood, no weapon, none in a gentle clip.
- Any other Gemini picture or video in the clip (owner-supplied only) is abstract, never realistic event footage; a video keeps three review frames. The other exception is the owner's drawn people, below.

**Drawn people, AIs, places and effects** (owner, 2026-12-26)
- No minimum and no maximum (owner, 2026-12-28): use one where it fits the line. A gentle clip has none. People in the library are the exception: they are required, below.
- A beat with no true picture of its own may take a drawn place in `spec.scenes` (20, listed in `docs/clip-style.md`), none in a gentle clip. They never count toward the 5 stills.
- `spec.effects` plays an effect over a beat's picture, one a beat, none in a gentle clip. A pen mark sits on the very thing the line names; look at the frame. Never `note`, `card` or `sticky`: they are words.
- A place, prop or effect claims no more than the news: no gavel before a ruling, no broken shield or open lock unless something got through, no confetti for bad news. Names come only from the lists in `docs/clip-style.md`.
- An AI the story names may appear as its mascot or fighter, through `ai` and `versus` (`docs/clip-style.md`, The AIs), none in a gentle clip. A pose that shows a result, any fighter and any `versus` need `because`, the story's own words. `lead` only when the story puts one ahead, never on that company's word alone. Treat every company alike. **A clip that talks about Claude always shows the Claude mascot** (owner, 2026-12-30), a new pose on each line it is on; not in a gentle clip.
- The owner's library `D:/ai-this-week/ai-2d-clips/alpha` holds 2D drawings of real people; `make_clip.py characters` lists them. Use only these, through the `character` graphic. Never draw a new real person or change one.
- **Always draw a person the clip mentions who is in the library** (owner, 2026-12-29): every one of them, in every clip but a gentle one, on a line about them or their company. List the story's people against `characters` before the text is written. Only people `characters` lists: anyone else gets no drawing (owner, 2026-12-29). They never count toward the 5 stills.
- **The pose changes with the content** (owner, 2026-12-29): pick it by what each line says (`docs/clip-style.md`). A person on two lines has two poses (`check`).
- The pose claims no more than the news. Any pose but a neutral one (`p01`, `ref01` to `ref03`) needs `because`: the story's own words for that act or feeling. No signing pose before a signing, no hearing microphone for written testimony.
- The drawn person never speaks: no moving mouth, no line of the narrator's put beside them as theirs.
- The picture above shows something else (place, product, logo), not the same face, and nothing that matters in its lower right corner, where the drawing stands.

**Screen**
- The words are the subtitles, Thai (`say`) over English (`say_en`), for the whole clip (owner, 2026-12-28), and the short labels in a motion graphic. No headline, card, topic, label, big figure or progress bar. What a viewer must know is said, so it is in the subtitles.
- With them only the Prompts with facts logo, top left, and a small `Made with AI` beside it while something drawn or AI-made shows. The caption explains that notice.
- Each image has a credit, a licence and the fixed Thai label for its kind (`KINDS`). References and credits go only in `comment.txt` (the pinned first comment). Never on screen or in the caption, and no line pointing to them. The YouTube description keeps only the author credits CC BY and CC BY-SA require.
- `title` (up to 70 characters) and `beats` (up to 45) are the outline in plain English, for `check` and the PR; `caption_th` (`hook`, 3 `cards`, `takeaway`) is the Thai caption and YouTube title. None is on screen.

**The cover** (owner, 2026-12-28)
- Every clip gets a cover designed for it alone: `clips/<id>/cover.html`, a 1080x1920 page, shot by `make_clip.py cover <id>` (and by `render`), which puts the logo in the top left corner. It is also the clip's first screen. Never a frame of footage.
- It names the story: one short Thai title, 8 to 40 characters (`check`), usually `caption_th.hook` or shorter. No second line, card or badge. Set the title in the page, never in the picture: Gemini misspells Thai.
- The colours are the channel's: cream ground, ink title, lime and one small coral accent (owner, 2026-12-28), no blue. The design is minimal and takes after the Fastwork website: one bold title, one flat vector drawing, rounded shapes, much empty space. Borrow the feel only, never its logo, name, mascot or pictures. Colours, type and the prompt to start from: `docs/clip-style.md`, The cover.
- Have Gemini (Nano Banana) draw a new picture for every cover, in the Gemini app through Claude in Chrome, without asking. One idea a stranger gets in a second: draft three (a swap, a size, a clash, an object doing the story), keep the clearest. Ask for no words, no logo and no real person, and nothing that passes for a photo of the event. Add it with `add-image <id> FILE --prompt "..."` and set its `on` to `"cover"` (`check`); it never counts toward the 5 stills. A real photo from the story may join it on a white rounded card. Once `cover.jpg` is made, move the drawing out of the owner's `Downloads` to `D:/ai-this-week/cover-art/<id>.jpeg`, without asking (owner, 2026-12-29); drawings tried and not used go to `cover-art/samples/`. Git ignores that folder; the clip's own copy is the one in `img/`.
- First open the last 6 covers side by side. The look is shared; the idea, the thing drawn and where the title stands are not.
- It claims no more than the story. Every photo is in `images`. Never put a real person in a scene, a pose or an object they weren't in.

**Voice**
- Thai main track: Long An Lu Feng, `"voice": "lufeng"` (owner, 2026-12-27), one reading of the whole script made in chat, see step 6. English and Mandarin tracks: Andrew (`en-US-AndrewMultilingualNeural`, edge-tts). All read at 1x throughout (`"speed": 1.25` in a spec changes one clip, only when the owner asks). Thai main from `say`, `english.mp3` from `say_en`, `mandarin.mp3` from `say_zh`: one line per slot (hook, beats, card0-2, close), same facts and certainty.
- Long An Lu Feng reads names in Latin letters, so write them that way in `say`; figures are spelled out for it. It misreads Anthropic and Claude, so `script` gives it those two in Thai letters (`SAID_AS` in `pipeline/reading.py`); add a name there when the owner hears one read wrong. It reads about 10.8 letters and spaces a second: keep the whole `say` near 670, or `fit` warns. `"feel": {"beat3": "amazed"}` sets a line's mood (`excited`, `amazed`, `curious`, `serious`, `sad`); without it the line's own words decide.
- `say`: exciting lines end with `!`, the turn line starts with `แต่` (its picture cuts in on a hit), card0 starts `สรุปประเด็น! หนึ่ง`, then `สอง`, `สาม`. Story lines explain the detail the story gives, not just the beat.
- `say_en`: plain spoken English, never more than `say`; shorten lines `render` flags as too fast. card0 starts `Recap! One:`, then `Two:`, `Three:`.
- `say_zh`: natural Mandarin, Latin-letter names, up to 118 characters. card0 starts `总结一下！第一`, then `第二`, `第三`.
- A gentle clip drops exclamation marks in all tracks.
- **The voice fits the story** (owner, 2026-12-30): a worrying story, such as spying or a leak, is read tense and worried but composed, with `"feel": "serious"` on its lines and no `!`. Lighter news stays lively, never shouted.
- `render` adds sound effects; `"sfx": false` only if the owner asks. New sounds: `sfx-kit` skill, WAV and `sounds.json` entry in `pipeline/sfx/`.

**Posting files** (`clips/<id>/`): `clip.mp4`, `english.mp3`, `mandarin.mp3`, `cover.jpg`, `caption.txt` (Thai, from `caption_th`; the YouTube description; the title is `caption_th.hook`), `comment.txt`.

## Steps

1. **Branch** `clips/<date>` from `main`.
2. **Outliers**, once per session: `make_clip.py outliers --match "\bAI\b|Claude|Gemini|GPT"` (`@handle`, `--tab shorts`) ranks views over each channel's median. Use it for hooks, cuts and posting order, never facts; trust news outlets over company channels (paid promotion). Skip it if YouTube refuses.
3. **Pick and draft** 2 stories: run `PYTHONUTF8=1 .venv/Scripts/python pipeline/make_clip.py stories`, choose 2, then `make_clip.py draft --url <article url>` for each (ids are `<today>-1`, `-2`). The PR says why each was picked. Then read the source article and primary document and add background to `story.facts`.
4. **Start agents in one message** (`subagent_type: pstack:poteto-agent`, `run_in_background: true`):
   - **1 x Sonnet** (`model: sonnet`) writes all text to `content/clips/drafts/<id>.text.json` (never `content/clips/*.json`): title, beats, graphics (every person the clip mentions whom `characters` lists, a new pose on each line), scenes, effects, caption_th, say, say_en, say_zh, voice. Give it these Rules, each story's thread and the `fit` numbers. It runs `problems()` on the merged spec until empty.
   - **1 x Opus per clip** (`model: opus`) brings the clip to 5+ stills and 3+ cuts via make_clip.py commands only, never text, designs its cover (The cover, above), and reports how each file shows the subject.
5. **Merge**: for each id, load the spec, `update()` it with the text file, save. Drop images that fail the subject rule; refill with `commons`. If a graphic is a `character`, run `make_clip.py characters <id>`, which copies its pose into the clip. Run `fit`, then `make_clip.py check`.
6. **Read, then render.** `make_clip.py script <id>` prints the text with its moods. Read it once, whole, in chat with the steps in `C:/Users/user/.claude/commands/qwen-voice.md` (`longanlufeng`, volume 60 and a STYLE that fits the story, such as `Clear, lively Thai news presenter. Natural, steady pitch, precise Thai tones, never shouting.` or `Grave, tense Thai news presenter. Worried but composed and authoritative, low steady pitch, precise Thai tones, never shouting.`; for a gentle clip a calm STYLE and lower volume, and say it is a first try). Then `make_clip.py voice <id> FILE.mp3` in the background, about 3 minutes: it cuts the reading into lines, times each word, and prints what was heard beside the script. Compare them; the listener often mishears Thai, so name a doubtful word to the owner and do not call it wrong. After changing a line, read only that line and add `--only beat3`. The plan forbids scripts, batches and scheduled tasks: one call per reading, at most one retry, the key never in this repository. If the plan's credits run out, stop and tell the owner; never fall back to Andrew or a paid key.
   Render in one background command: `make_clip.py render content/clips/<id>.json`. If only a track changed, `english <id>` or `mandarin <id>` leaves the video alone.
7. **Verify**: duration 45-70 s; both tracks as long as `clip.mp4`; `voice_starts()` matches `silencedetect` ends (d=0.15). Frames: 1 s, the middle of every beat, each drawn person, AI, place, solo and effect, a recap, the close. No words but the subtitles and a graphic's labels; a wide picture whole. At each name the voice says, the frame shows that person or company; a graphic under a portrait can cut off the head, which `"focus": "50% 0%"` on that image fixes. Open `cover.jpg` beside the last covers. Save pytest's exit code (`pytest > file; rc=$?`); never pipe it to tail before the commit.
8. **Ship**: commit, push, one PR listing per clip the hook, thread, the idea of the cover, each drawn person's pose and the words it rests on, image sources and any line not from the news, plus the 3 skipped stories, one line each on why. SendUserFile each clip.mp4, english.mp3, mandarin.mp3, cover.jpg. Say that ผ่าน publishes on YouTube and Instagram at once; name clips over one minute.
9. **ผ่าน** -> merge that PR, then do steps 10 to 12 in the same turn, without asking again or waiting for the night (owner, 2026-12-28). A time the owner gives wins (`docs/youtube-upload.md`). Add the clip's row to `D:/ai-this-week/english-audio/README.md`, linked to `../clips/<id>/english.mp3` and `mandarin.mp3`; don't copy the files there (owner, 2026-12-30). Other feedback: see **When the owner asks for changes**.
10. **YouTube, at once**: in the main checkout `D:/ai-this-week`, `git pull --ff-only`, then `upload_youtube.py upload <id>` (public). About 4 minutes later `upload_youtube.py thumbnail <id>` sends `cover.jpg`. Run it only there: its record, `clips/<id>/youtube.json`, keeps the nightly queue from uploading the clip twice. From 23:40 to midnight the queue may be uploading: let it finish, then upload only if there is no record. If YouTube refuses for the daily limit, tell the owner and leave the clip to the queue, which catches up at about 23:45. If an upload fails halfway, check Studio before trying again. Steps and trouble: `docs/youtube-upload.md`. Any copyright claim blocks a Short over 1 minute worldwide: check Studio notices next morning.
11. **Audio tracks**, right after the upload, are your job: Claude in Chrome, Prompts with facts channel, Studio > Languages > clip > Add language > Audio Add > Select file > Publish > Update (nothing saves without it). Pick the files in `D:/ai-this-week/clips/<id>/`. English: `english.mp3`; "Chinese (China)": `mandarin.mp3`. Then tick the clip's row in that README. Prefer `find`/`read_page` to screenshots.
12. **Instagram, at once too**, every clip the owner passes (owner, 2026-12-28), unless they say to leave it out. A clip passed before that date goes up only when the owner names it. `post_instagram.py post <id> --no-sources` from the main checkout (`docs/instagram-upload.md`); the owner adds sources by hand unless they ask. Public at once, undeletable by API, so post only the clip just passed. No queue catches a failed post: run the same command once more (it never posts twice), then tell the owner.

## When the owner asks for changes

From the review of 2026-12-30.

- Do all of it without asking back, then send each clip the moment it is rendered and checked, not all together. Say what changed and which words the owner should listen to.
- **"The text or the character doesn't match the voice"**: compare the frames with `voice_starts()` and the word times in `voice/lf*.json`, then rewrite the line so the name and its picture come together. Moving the picture alone seldom fixes it.
- **"The voice sounds wrong"**: change the word, don't only read it again. Heard wrong so far: เจาะระบบ (now บุกเข้าระบบ), หน่วยงาน (องค์กร), โค้ด (โปรแกรม). Many wrong words in one clip: read the whole clip again in a steadier STYLE.
- **"The graphics don't match" or "add more"**: go line by line, change each one that does not draw its line, then add kinds, places and effects the clip has not used.
- **A detail the owner names** (a file, a person, a figure): look it up first. If it belongs to the story, put it in both the voice and the picture, say whose finding it is, and add the source to `story.facts`. If it doesn't, tell the owner.
- After a changed line: check its facts again, change `say_en` and `say_zh` too, then `check`, `script --only`, one reading, `voice --only`, `fit`, `render`, both tracks. Render one clip at a time.

## Known traps

- `add-image` takes only Gemini pictures. Add another outlet's photo with `draft --also URL` before any text is written (draft rewrites the spec).
- On Andrew's tracks, edge-tts adds silence; `speak()` trims it. If a length jumps, look for silence first.
- Never read or print `.env`. Run Windows Python as `.venv/Scripts/python` with `PYTHONUTF8=1`.
- You can't hear audio: the owner checks pronunciation and sound-effect loudness.
