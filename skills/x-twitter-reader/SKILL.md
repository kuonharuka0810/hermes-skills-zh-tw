---
name: x-twitter-reader
description: "Use when given an X/Twitter link. Read via FxTwitter API."
version: 1.0.0
author: kuonharuka0810
license: MIT
platforms: [windows, macos, linux]
metadata:
  hermes:
    tags: [x, twitter, fxtwitter, web]
---

# X / Twitter Reader

x.com / twitter.com pages need login and JS; direct fetch returns 403 or an empty shell. Read them through the public FxEmbed API (https://github.com/FxEmbed/FxEmbed, docs https://docs.fxembed.com). No key, no login. FxEmbed is a third-party service: it sees which links you look up, and it can change or go down.

## When to Use

Any link on `x.com`, `twitter.com`, `mobile.twitter.com`, `fxtwitter.com`, `fixupx.com`, `vxtwitter.com`. Do not fetch x.com directly first.

## Procedure

Swap the host for `api.fxtwitter.com`, keep the path, drop query string (`?s=20`, `?t=`):

| Input | API call |
|---|---|
| `https://x.com/USER/status/ID` | `https://api.fxtwitter.com/USER/status/ID` |
| `https://x.com/i/status/ID` or `/i/web/status/ID` | `https://api.fxtwitter.com/i/status/ID` |
| `https://x.com/USER` (profile) | `https://api.fxtwitter.com/USER` |
| translation | append `/LANG`, e.g. `.../status/ID/zh-tw` -> `tweet.translation.text` |

```bash
curl -s -m 20 https://api.fxtwitter.com/USER/status/ID
```

Read the JSON (`code` must be 200):
- Post: `tweet.text`, `tweet.author.{name,screen_name}`, `tweet.created_at`, counts (`likes`, `retweets`, `replies`, `views`).
- Media: `tweet.media.photos[].url`, `tweet.media.videos[].url`.
- Quote: `tweet.quote` (same shape). Reply parent: `tweet.replying_to_status` -> fetch that ID for thread context.
- Long post: `tweet.is_note_tweet`; `text` may be truncated.
- X Article: `tweet.text` is only an `x.com/i/article/...` link. Full body is `tweet.article` = `title`, `cover_media`, `content` (Draft.js: `blocks` + `entityMap` list of `{key,value}`; entity types LINK / MEDIA / TWEET), `media_entities` (`media_id` -> `media_info.original_img_url`).
- Article to Markdown: save the JSON, then `python scripts/fx_article_md.py in.json out.md` (skill dir). Handles headers, lists, blockquotes, Bold, links, images, embedded tweets; has a built-in self-check. Keep the raw JSON next to the .md as the source.
- Profile: `user.{name,description,followers,tweets,joined}`.

## Pitfalls

- Non-200 or an HTML body (starts `<!DOCTYPE`) = post deleted, protected, or bad ID. Report it; do not invent content.
- The API returns one post, not full threads or reply lists. Walk `replying_to_status` upward if context is needed; say replies below were not read.
- Quote the API's text verbatim when citing; note source as api.fxtwitter.com.
- Fallback if api.fxtwitter.com is down (https://status.fxtwitter.com): `https://api.vxtwitter.com/USER/status/ID` (different JSON shape).

## Verification

`code` == 200 and `tweet.id` equals the ID in the input link.
