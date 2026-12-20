# Bramblecott: "In this town…" Shorts (second channel)

A separate channel from Twistory. Each Short is one rule of the fictional village of Bramblecott, about Wren
(12, braids, mustard-yellow raincoat) and her rival Brooke (blonde ponytail, pink puffer jacket), told by a male
storyteller, with a twist ending and the rule plus the stakes in the first 5 seconds. Look per spec `"style"`:
`storybook` (#1, 2D) or `roblox` (#2-#12; the prompts and style text never use the brand name, the image checker blocks it),
`blockyfree` (#13+, free mode). Voice: ElevenLabs "Bill" via fal.ai (#1-#9, `TTS_ENGINE=eleven`); **Chatterbox built-in
voice for #10 onward and all future videos** (the owner's pick: free, local, MIT licence, inaudible AI watermark).

## Voice setup (Chatterbox, once per fresh session)
Chatterbox pins old library versions, so it lives in its own environment that reuses the system PyTorch:
```bash
python3 -m venv --system-site-packages /home/user/cbenv
/home/user/cbenv/bin/pip install --no-deps chatterbox-tts==0.1.7
/home/user/cbenv/bin/pip install s3tokenizer resemble-perth conformer==0.3.2 librosa pyloudnorm omegaconf pykakasi "setuptools<81"
```
`tools/tts.py` voices all sentences of a script in one run of `tools/cb_synth.py` (about 4 s of compute per 1 s of audio on
CPU; cached by sentence). Model download needs `HF_HUB_DISABLE_XET=1` (the Xet host is blocked).

## Free mode (no fal.ai credit)
`FREE=1 python3 tools/make.py <slug>`: local SDXL-Turbo images (`tools/local_gen.py`, CPU, ~15 s each;
use `GW=576 GH=1024` and short prompts, max ~70 tokens, one character per shot, or it duplicates people), Chatterbox voice,
no hook clip. Never load the image model twice at once (out of memory). `tools/run_queue.sh` builds several in a row.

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
Sheet "Twistory queue": tab `bram_queue` (IMPORTDATA of `bramblecott/queue.csv` + status formula) and tab `bram_posted`
(log). Workflow code: `../zapier/bramblecott_workflow.ts` (same as Twistory's, own YouTube connection). It goes live once
the owner has created the Bramblecott channel and connected it in Zapier (YouTube app, choosing the Bramblecott channel).
