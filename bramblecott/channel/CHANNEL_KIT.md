# Bramblecott: channel kit

**Name:** Bramblecott
**Handle (suggested):** @BramblecottTown (fallbacks: @BramblecottRules, @WrenOfBramblecott)
**Format:** "In this town…" Shorts. Each video is one rule of a fictional village and what happens when someone breaks it,
told by a male storyteller about Wren (12, mustard-yellow raincoat) and her rival Brooke (blonde ponytail, pink puffer jacket).
Short #1 is in the 2D storybook look; #2 onward use a blocky 3D game look. Twist endings, hook in the first 5 seconds.

## Description (paste into YouTube Studio → Customization → Basic info)

Welcome to Bramblecott, a little village with very strange rules.

Hum when you walk past the lake. Never whistle after dark. And whatever you do, don't grow taller than the mayor.

Meet Wren, and her rival Brooke. Every Short is one of the town's rules, and what happens when someone breaks it.

Follow so you don't miss a rule. You never know which one will matter.

All stories are original fiction. Visuals and voice are made with AI.

## Keywords
in this town, scary stories, creepy stories, story time, horror shorts, town rules, animated stories, bramblecott, wren

## Files
**Use these (they match the videos' blocky game look):**
- `blocky_profile_picture_1024x1024.png` / `blocky_profile_picture_800x800.png`: Wren with her lantern and the full moon.
- `blocky_banner_2560x1440.jpg`: blocky village at night, title and tagline inside the 1546x423 safe area.

Older 2D storybook versions (matching only Short #1):
- `profile_picture_2048x2048.png`: profile picture (Wren with her lantern). YouTube shows it as a circle; the face is centred.
- `profile_picture_800x800.png`: smaller copy of the same.
- `banner_2560x1440.jpg`: banner. Title and tagline are inside the 1546×423 safe area, so they show on phones, desktop and TV.

## Creating the channel (only the owner can do this)
1. youtube.com → profile picture → **Settings** → **Add or manage your channel(s)** → **Create a channel**.
2. Name: **Bramblecott** → Create. This makes a separate Brand Account channel; your personal name is untouched.
3. YouTube Studio → **Customization**:
   - **Branding**: upload the profile picture and the banner.
   - **Basic info**: paste the description, set the handle.
4. Tell Claude when it exists. Then: connect the channel in Zapier (YouTube app → add connection → pick Bramblecott)
   and Claude points a posting workflow at `bramblecott/queue.csv`, the same way Twistory posts.

## Videos
Specs: `videos/*.json`. Finished web copies: `media/<slug>.mp4`. Posting list: `queue.csv`.
