# Bramblecott: "In this town…" Shorts (second channel)

A separate channel from Twistory. Each Short is one rule of the fictional village of Bramblecott, about Wren
(12, braids, mustard-yellow raincoat) and her rival Brooke (blonde ponytail, pink puffer jacket), told by a male
storyteller, with a twist ending and the rule plus the stakes in the first 5 seconds. Look per spec `"style"`:
`storybook` (#1, 2D) or `roblox` (#2-#12; the prompts and style text never use the brand name, the image checker blocks it),
`blockyfree` (#13+, free mode). Voice: **Orpheus TTS, voice "leo", on all Shorts #1-#25 and future videos** (the owner's
pick on 2026-12-20: free, local, Apache-2.0; `TTS_ENGINE=orpheus`, the default). Older engines still work:
ElevenLabs "Bill" via fal.ai (`TTS_ENGINE=eleven`), Chatterbox built-in voice (`TTS_ENGINE=chatterbox`), Kokoro.

## Voice setup (Orpheus, once per fresh session)
Orpheus 3B (Q8_0 GGUF) runs in llama.cpp's `llama-server`; `tools/orpheus_synth.py` sends each sentence, turns the audio
tokens into sound with the SNAC decoder and re-takes a sentence (up to 4 seeds) when the speech recogniser hears it wrong.
About 8 s of compute per 1 s of speech on 4 CPU cores; cached by sentence in `build/tts_cache/or_leo_*.wav`.
```bash
git clone --depth 1 https://github.com/ggml-org/llama.cpp /home/user/ext/llama.cpp
cd /home/user/ext/llama.cpp && cmake -B build -DLLAMA_CURL=OFF -DCMAKE_BUILD_TYPE=Release && cmake --build build -j4 --target llama-server
mkdir -p /home/user/models_orpheus && curl -L -o /home/user/models_orpheus/Orpheus-3b-FT-Q8_0.gguf \
  https://huggingface.co/lex-au/Orpheus-3b-FT-Q8_0.gguf/resolve/main/Orpheus-3b-FT-Q8_0.gguf
pip install snac
/home/user/ext/llama.cpp/build/bin/llama-server -m /home/user/models_orpheus/Orpheus-3b-FT-Q8_0.gguf -c 8192 -t 4 --port 8088 &
```
Re-voice and re-render existing Shorts: `bash tools/revoice_all.sh voice <slugs>` and, in parallel,
`bash tools/revoice_all.sh render <slugs>` (waits for each voice; kit Shorts re-render the 3D scenes because timing changes).

## Older voice: Chatterbox setup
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

## Kit-made Shorts (#16 onward): /roblox kit, no image model
Specs with `"engine": "kit"` describe every beat as **shots** (set, day/night, cast with actions and faces, camera framing)
instead of image prompts. `tools/kit_make.py <slug>` does voice (Orpheus) -> speech check -> word timings -> 3D render
with the kit (`kit/story_scene.js` on top of the /roblox STYLE KIT) -> music + effects -> mux -> `qa.py`.
Style rules and the scoring rubric: `STYLE.md`. Free; about 25-30 s of render per second of video on 4 CPU cores.

Setup (once per fresh session):
```bash
git clone https://github.com/artemnovitckii/claude-animation-skills.git /home/user/ext/claude-animation-skills   # MIT
cd /home/user/ext/claude-animation-skills/kit && PLAYWRIGHT_SKIP_BROWSER_DOWNLOAD=1 npm install
mkdir -p vendor && (cd /tmp && npm pack gsap@3.12.5 && tar xzf gsap-3.12.5.tgz && cp package/dist/gsap.min.js /home/user/ext/claude-animation-skills/kit/vendor/)
npx --yes hyperframes@0.8.34 --version      # downloads its headless Chrome once
```
- Sets: `classroom`, `bedroom`, `street`, `forest`, `lake`; `"night": true` for night light.
- Actions: stand talk walk run sneak laugh cheer yell panic point scared sad angry wave shrug sleep sleepwalk crouch hop leap
  (+ `freeze: true` to hold a pose). Faces: smile happy grin focus go yell yell2 shock scared wince worry sideeye awkward blink dizzy.
- Cameras: close (default), face, low, wide, two (centred between the first two), over, top, push.
- Characters: Wren and Brooke are built in (`tools/kit_make.py`); others go in the spec's `"chars"` (kit `makeKid` options + `scale`).
- `bash tools/voice_only.sh <slugs>` voices several in advance; then `SKIP_VOICE=1 python3 tools/kit_make.py <slug>`.
- Never use Roblox's name, logo, faces or avatars; design original characters (the kit's own rule).

## Posting
Sheet "Twistory queue": tab `bram_queue` (IMPORTDATA of `bramblecott/queue.csv` + status formula) and tab `bram_posted`
(log). Workflow code: `../zapier/bramblecott_workflow.ts` (same as Twistory's, own YouTube connection "YouTube #2" =
the Bramblecott channel @bramblecottshorts). Two Zap workflows, 3:00 PM and 8:00 PM Europe/Berlin, built and dry-run tested
2026-12-21 and left **switched off** at the owner's request ("don't post yet"); turn them on only when the owner says so:
`https://zapier.com/workflow/01a29a06-dcba-7470-85d1-ac7d94387cf6` (3 PM) and
`https://zapier.com/workflow/01a29a06-e209-7614-b950-cefcb6fe881d` (8 PM).
