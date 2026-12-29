# Upload a clip to YouTube Shorts

When the owner says ผ่าน in chat, Claude merges the clip's pull request and uploads it at once as a **public** video (owner, 2026-12-28), then sends the cover and attaches the English and Mandarin tracks. See **Upload on approval** below.

A nightly queue catches what is left, such as a clip refused for the daily limit. At about 23:45, a scheduled task in the Claude app on the owner's computer uploads each merged clip that isn't on YouTube yet, oldest first, as public. The computer and the Claude app must be on.

- A clip that fails its own check is skipped and reported, and the queue goes on.
- When YouTube refuses, usually because the channel's daily limit is reached, the queue stops and tries again the next night.
- In the queue, each clip's `cover.jpg` goes up as its thumbnail a few minutes after the upload, and again at the start of the next night's run, because YouTube can ignore a cover sent while the Short is still processing.
- To keep a clip off YouTube, say so before you approve its pull request. To pause the queue, turn the task off on the app's **Scheduled** page.

The queue's script is on that computer, not in this repository. It calls `pipeline/upload_youtube.py`, described below.

## Set up once (about 10 minutes)

You do this part, because it uses your Google account.

1. Open [Google Cloud Console](https://console.cloud.google.com/) and create a project.
2. Enable **YouTube Data API v3** in **APIs & Services > Library**.
3. Set up the OAuth consent screen as **External**. On the **Branding** page, use `https://korawitjung.github.io/ai-this-week/` as the home page, `https://korawitjung.github.io/ai-this-week/uploader.html#privacy` as the privacy policy, and `korawitjung.github.io` as the authorised domain. Then select **Publish app** on the **Audience** page. While the app is in **Testing**, only accounts listed as test users can sign in, and Google ends the sign-in every 7 days.
4. Create an OAuth client of type **Desktop app**.
5. Add its two values to `.env`, which git ignores. Don't paste them in chat.

   ```
   YOUTUBE_CLIENT_ID=
   YOUTUBE_CLIENT_SECRET=
   ```

6. Sign in, and pick the channel the clips belong to:

   ```powershell
   .venv\Scripts\python pipeline\upload_youtube.py login
   ```

Google may warn that it hasn't verified the app. The app is your own. The sign-in lets it upload and nothing else: it can't read, edit or delete videos.

## Upload on approval

Update the owner's main checkout with `git pull --ff-only` after the merge, and run it from there: the queue looks there for the record of each upload, and a clip uploaded from another folder would go up twice.

```powershell
.venv\Scripts\python pipeline\upload_youtube.py upload 2026-12-13-3 --dry-run
.venv\Scripts\python pipeline\upload_youtube.py upload 2026-12-13-3
.venv\Scripts\python pipeline\upload_youtube.py thumbnail 2026-12-13-3
```

The first command shows the title and description and sends nothing. The second uploads the clip as **public** (owner, 2026-12-20). Run the third about 4 minutes later, because YouTube can ignore a cover while the Short is processing. From 23:40 to midnight the queue may be uploading: let it finish first, and upload only a clip that still has no `youtube.json`. For a time the owner sets, `schedule_clip.py` beside the queue's script uploads the clip hidden and YouTube publishes it then. Add `--privacy private` only when the owner asks; then open the Studio link it prints, wait for the copyright check, and set the video to public.

## Thumbnails

```powershell
.venv\Scripts\python pipeline\upload_youtube.py thumbnail
.venv\Scripts\python pipeline\upload_youtube.py thumbnail 2026-12-13-3
```

The first command puts `cover.jpg` on every uploaded clip that has no `"thumbnail": true` in its `youtube.json`; the second does one clip. Only a cover identical to the one on `main` is sent. To send a changed cover, delete that line from `youtube.json` and run it again. The cover carries one short Thai title and no second line (owner, 2026-12-28); its rules are in `.claude/skills/ai-news-clips/SKILL.md`, The cover.

## What it does

| Item | Behavior |
|---|---|
| Which clips | Only files identical to the ones on `main`, so nothing goes up without your approval |
| Shorts | YouTube makes a square or vertical video of three minutes or less a Short. The command refuses anything else |
| Title | The Thai hook, from `caption_th.hook` |
| Description | `caption.txt`, then the author credits that CC BY and CC BY-SA pictures require. No other references |
| Audience | Not made for kids |
| Repeat runs | `clips/<id>/youtube.json` records the upload on this computer, and a second run skips the clip. Delete that file to upload again |

## Copyright on clips over one minute

[YouTube blocks a Short over one minute worldwide](https://support.google.com/youtube/answer/15424877) while it has any active copyright claim. The clips use news footage, and a clip is published without waiting for the check, so look at the notices in Studio the next morning. For a private upload, wait for the check before you make it public. A clip under one minute doesn't have this rule, but a claim can still limit it.

## Add the English and Mandarin tracks

`clips/<id>/english.mp3` and `mandarin.mp3` are the clip read in English and Mandarin, as long as the video. YouTube's API doesn't offer this, so Claude attaches them with Claude in Chrome on the Prompts with facts channel, after the clip is up. Use `find` and `read_page` rather than screenshots.

1. In [YouTube Studio](https://studio.youtube.com), open **Languages** and pick the clip.
2. Click **Add language**: English for `english.mp3`, **Chinese (China)** for `mandarin.mp3`.
3. Next to **Audio**, click **Add**, then **Select file**, and choose the MP3.
4. Click **Publish**, then **Update** at the top right. Without **Update** nothing is saved.
5. Reload the page. Each row should say **Processing** or **Published** under Audio.

The channel needs [Advanced features](https://support.google.com/youtube/answer/13338784). If YouTube already made an automatic dub in that language, delete it first.

## Not included

- The AI disclosure. [YouTube asks for it](https://support.google.com/youtube/answer/14328491) when realistic content is made or altered with AI. Turn it on in Studio if a clip needs it.
