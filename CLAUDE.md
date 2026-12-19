# Twistory: automated YouTube Shorts

This repo makes and posts one YouTube Short per scheduled run: a true "wait, why?" history or science story,
told in a fast narrative style, with generated cartoon scenes, an animated hook clip, voiceover and captions.

## Start of every session
```bash
[ "$PWD" = /home/user/shorts ] || ln -sfn "$PWD" /home/user/shorts   # tools expect this path
bash setup.sh                                                       # packages + voice/speech models (skips what exists)
```
fal.ai calls (`https://fal.run/...`) need no key in code: the environment's network proxy adds it.

## One run = keep the posting queue stocked
1. **Check the queue.** Read the Google Sheet "Twistory queue" with the Zapier connector. If it has 4 or more rows with
   status `ready`, stop: nothing to do. Otherwise make new videos (steps 2-6), at most 2 per run.
2. **Choose a new story.**
   - It must be true, checkable and surprising, with a twist. It can't repeat any `title`/topic already in `videos/`,
     and it must not copy another channel's video. Mix eras and fields (history, science, inventions, crime, nature).
   - **Fact-check with web search**: at least 2 independent reliable sources for every date, number and name you use. If facts are shaky, pick another story.
3. **Write the spec** `videos/NN_short_slug.json` (next number) in the same format as the existing files:
   - `title`: curiosity-gap, ≤ 60 chars. `desc`: 1–2 sentences. `tags`: 5 hashtags starting with `#shorts`.
   - `beats`: 8–10 beats, 140–170 words total (~50–58 s). Beat 1 is a paradox or shock line with no intro.
     The middle escalates, then pivots with "You see, …", and the last line lands the twist. Spell numbers as words in `text`.
     `label`: short on-screen box text, `["count", end, " SUFFIX", start?]` for counters, or null. `fx`: null|"boom"|"flash"|"shake".
   - `prompts`: one list per beat, with 1 prompt (short beat) or 2 (long beat). Describe the scene concretely, with explicit period
     details (clothing, vehicles; "no cars" before 1900s), "one single" for single people, and no text or signs.
   - `hook_motion`: what moves in the first image (for the 5 s animated hook).
   - `"status": "draft"`.
4. **Make it:** `python3 tools/make.py <slug>`. It runs voiceover, speech check, caption sync, images, hook clip, render and quality checks, and stops on any failure.
   - Speech check: names may be misheard. If a name is mispronounced, add a respelling to `SAY` in `tools/tts.py` and rerun.
5. **Look at it yourself.** Never skip this step.
   - `python3 tools/imgsheet.py <slug>` then view `build/qa/imgs_<slug>.png`; also view `build/qa/qa_sheetNN.png`.
   - Reject images with duplicated or merged people, extra limbs, wrong era, garbled text, or anything off-story: rename to
     `fal_BB_K.rejected.jpg`, improve that prompt in the spec, rerun `make.py` (it only regenerates what's missing).
   - Only post if all checks print OK and you saw no visual problems. If it can't be fixed in 2 attempts, **don't post**; set `"status": "failed"` with a note.
6. **Queue it for posting.** Posting is done by a **Zap workflow**, not by this session: it reads the next `ready` row
   from the Google Sheet **"Twistory queue"** twice a day and uploads it to YouTube.
   - Publish the web copy: `python3 tools/publish.py <slug>` writes `media/<slug>.mp4` and prints its public URL
     (`https://raw.githubusercontent.com/ignacypisarski3-commits/twistory-shorts/main/media/<slug>.mp4`).
     Commit and push it to `main` **before** adding the sheet row, so the URL works when Zapier fetches it.
     (GitHub releases are not allowed from these sessions; don't use `gh release`.)
   - Add a row to the sheet with the Zapier connector (Google Sheets "Create Spreadsheet Row"): slug, title (`<title> #shorts`),
     description (`<desc>` + blank line + tags), video_url, status `ready`.
   - Set `"status": "queued"` in the spec. The Zap workflow fills in youtube_url and status `posted` in the sheet.
7. **Budget guard.** `spend.json` tracks estimated fal.ai spend (images ~$0.03, hook clip ~$0.50, about $1 per new video).
   Don't start a new video if `est_usd` would exceed `budget_usd` in `config.json`. If fal returns 402/403 (out of credit), stop and don't post.
8. **Commit and push** the spec, `spend.json`, `media/` and any tool fixes to `main` with a short message.
   To keep the repo small, delete `media/<slug>.mp4` for videos the sheet shows as `posted` more than 3 days ago.

## Rules
- Never post a video that failed a check, a duplicate topic, or unverified facts.
- Never put API keys in files, commits or logs.
- Keep the style varied: different settings, palettes and story types from one post to the next.

## Posting (Zapier, already live)
Two Zap workflows post the next `ready` row from the "Twistory queue" sheet at 5:00 PM and 11:00 PM Europe/Berlin
(Warsaw time): `https://zapier.com/workflow/01a28efa-4e65-7580-bcec-e3fe8e6bb76c` and
`https://zapier.com/workflow/01a28f00-e983-75de-8752-857c68fb344d`. Their code is in `zapier/workflow.ts`.
They mark rows `posted` (with the Shorts URL), or `failed: …` / `check: …` if something is wrong. Never post directly from a session.
