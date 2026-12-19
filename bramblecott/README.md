# Bramblecott: "In this town…" Shorts (second channel)

A separate channel from Twistory. Each Short is one rule of the fictional village of Bramblecott, told by Wren
(12, two long dark-brown braids, mustard-yellow raincoat), with a twist ending. Hand-drawn 2D storybook look
(`tools/style.txt`), af_heart voice at speed 1.0, eerie music-box music, amber captions.

Channel kit (name, description, profile picture, banner): `channel/CHANNEL_KIT.md`.

## Making a Short
Same pipeline as Twistory, with its own copy of the tools (paths point to `/home/user/twistory-shorts/bramblecott`).
```bash
ln -sfn /home/user/shorts/models bramblecott/models   # models from the Twistory setup (run setup.sh there first)
cd bramblecott
python3 tools/make.py <slug>        # voice, speech check, captions, images, hook clip, render, checks
python3 tools/imgsheet.py <slug>    # then look at build/qa/imgs_<slug>.png and build/qa/qa_sheetNN.png
python3 tools/publish.py <slug>     # web copy in media/
python3 tools/queue_csv.py          # rebuilds queue.csv from specs with status ready/queued/posted
```
Spend: `spend.json` (estimates; real numbers on the fal.ai Usage page). fal.ai credit is shared with Twistory.

## New story ideas
Before writing one, search YouTube for "in this town <topic>" sorted by popularity. If a similar video on the same
topic has over 1 million views, drop the idea and make a new one (the owner's rule). Also skip topics with many
near-identical copies. Ideas already dropped: extra kid in class photos, haunted ice cream truck, goodnight to the moon,
rain falls upward, snowmen come alive, wishing well.

## Posting
Not set up yet: the YouTube channel must first be created by the owner and connected in Zapier. Then a Zap workflow
like Twistory's (`../zapier/workflow.ts`) can post from `bramblecott/queue.csv` via its own sheet.
