# Post a clip to Instagram Reels

`pipeline/post_instagram.py` posts a merged clip as a Reel, with its cover and caption, the AI label, and the sources in the first comment. Claude runs it as soon as the owner says ผ่าน in chat, with `--no-sources`, unless they say to leave the clip off Instagram (owner, 2026-12-28). A post is public at once, and the API can't delete one, so a mistake has to be removed in the Instagram app.

It uses the [Instagram API with Unified Login](https://developers.facebook.com/documentation/instagram-platform/instagram-api-with-unified-login/get-started), the setup Meta gives new apps. It needs a business portfolio but no Facebook Page. Meta's pages say Standard Access is enough to test with accounts of people who have a role in the app, so App Review should not be needed for your own account.

## Set up once

Sign in, accept terms and handle the token yourself.

1. In Instagram, check that the account is public and professional (Creator or Business).
2. In the [Meta App Dashboard](https://developers.facebook.com/apps/), create an app with the use case **Manage messaging & content on Instagram**.
3. Open **Use cases > Customize > API setup with Unified login** and connect a business portfolio.
4. Under **Configure your app**, create a configuration. The script needs `instagram_basic`, `instagram_content_publish` and `instagram_manage_comments`. Meta also requires `instagram_manage_messages`, which the script never uses. Remove the ads permissions. The configuration also sets when the token expires.
5. Under **Generate access tokens**, add the Instagram account as a tester. Accept the invitation on Instagram's website: **Settings > Website permissions > Apps and websites > Tester invites**.
6. Select **Generate token** and finish signing in. Meta shows the token once. Add it to `.env` in the main checkout, which git ignores. Don't paste it in chat.

   ```
   INSTAGRAM_ACCESS_TOKEN=
   ```

7. Check it. This prints the account name and which clips are already on it, and posts nothing:

   ```powershell
   .venv\Scripts\python pipeline\post_instagram.py check
   ```

   Look at the list of posts that match no clip. If one is a clip you posted under another headline, don't post that clip again.

Meta changes the dashboard's wording now and then, so a button may have a slightly different name.

The script does not renew the token. When it expires, repeat step 6.

## Post

Run it from the owner's main checkout, where the record of each post is kept.

```powershell
.venv\Scripts\python pipeline\post_instagram.py post 2026-12-14-1 --dry-run
.venv\Scripts\python pipeline\post_instagram.py post 2026-12-14-1
```

The first command shows the caption and comments and sends nothing. Add `--no-sources` when the owner will write the sources comment by hand.

## What it does

| Item | Behavior |
|---|---|
| Which account | Only `@promptswithfacts`, even when the token covers others |
| Which clips | Only files identical to the ones on `main`. Instagram downloads the video from this public repository |
| Already posted by hand | It compares the headline with the account's latest 100 posts. A match is recorded and left alone |
| Sources | `comment.txt` as the first comment, split when it is long |
| AI label | Always on, because every clip has an AI voice |
| Repeat runs | `clips/<id>/instagram.json` records the post on this computer. A failed comment is sent again without a second post |
| Limit | Instagram allows 50 to 100 API posts in 24 hours; its own pages disagree |

## Seen on the first real posts (2026-12-14)

- 14 clips went up with the app still unpublished. Instagram accepted the edit lists ffmpeg writes and the `application/octet-stream` type GitHub serves. The first one was checked: it played at full length, with the AI label, and its embed page opened signed out.
- A run that stops halfway, for example on a network drop, can be started again with the same clip IDs. It carries on without a second post.
- Not tried yet: the sources comment, because the owner added the sources by hand. After the first one, check from another account that a comment with many links isn't hidden.
