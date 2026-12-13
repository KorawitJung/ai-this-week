# Upload a clip to YouTube Shorts

Use this after a clip's pull request is merged. Each clip goes up as a private video. You make it public in YouTube Studio.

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

## Upload

```powershell
.venv\Scripts\python pipeline\upload_youtube.py upload 2026-12-13-3 --dry-run
.venv\Scripts\python pipeline\upload_youtube.py upload 2026-12-13-3
```

The first command shows the title and description and sends nothing. The second uploads the clip.

Then open the Studio link it prints, wait for the copyright check, and set the video to public.

## What it does

| Item | Behavior |
|---|---|
| Which clips | Only files identical to the ones on `main`, so nothing goes up without your approval |
| Shorts | YouTube makes a square or vertical video of three minutes or less a Short. The command refuses anything else |
| Title | The clip's hook |
| Description | `caption.txt`, with the sources from `comment.txt` in place of the line about the first comment |
| Audience | Not made for kids |
| Repeat runs | `clips/<id>/youtube.json` records the upload on this computer, and a second run skips the clip. Delete that file to upload again |

## Copyright on clips over one minute

[YouTube blocks a Short over one minute worldwide](https://support.google.com/youtube/answer/15424877) while it has any active copyright claim. The clips use news footage, so wait for the check in Studio before you make one public. A clip under one minute doesn't have this rule, but a claim can still limit it.

## Not included

- The cover. Pick a frame in the YouTube app.
- The AI disclosure. [YouTube asks for it](https://support.google.com/youtube/answer/14328491) when realistic content is made or altered with AI. Turn it on in Studio if a clip needs it.
