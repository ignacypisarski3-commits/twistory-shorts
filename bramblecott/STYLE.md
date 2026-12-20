# STYLE.md: Bramblecott blocky-story Shorts (rebuilt with the /roblox kit)

Reference: 3 Shorts from one channel (3eL4UWdLGd8, Lx0githPnOc, WRjsIa25KMI), given by the owner.

## 0. What this guide is based on (read first)
- **The videos themselves could not be downloaded.** YouTube answered this server with "Sign in to confirm you're not a bot"
  and then HTTP 429. No cookies or bot-check workarounds were used. TubeAlfred (transcripts) had 0 credits.
- **What was measured:** the three 1080x1920 cover frames YouTube serves for these Shorts (`i.ytimg.com/vi/<id>/oardefault.jpg`),
  which are real frames from the videos. They are kept locally in `/home/user/ext/ref_videos/` and are **not committed**
  (they are someone else's copyrighted images).
- **Not measured (no access):** length, fps, shot list, cuts, camera motion, transcript and word timings, script beats,
  blink rate, sound and loudness. Those rules below come from our own proven formula (Bramblecott #1-#15 and Twistory) and
  are marked **[ours]**. Rules from the reference frames are marked **[ref, n/3]** with how many of the 3 frames show it.
- To upgrade this guide: put the three MP4s in `/home/user/ext/ref_videos/` and re-run the measurements (section 7).

## 1. Inventory
| Video | Resolution | Length / fps | Shots / transcript |
|---|---|---|---|
| 3eL4UWdLGd8 | 1080x1920 (cover frame) | not measurable | not measurable |
| Lx0githPnOc | 1080x1920 (cover frame) | not measurable | not measurable |
| WRjsIa25KMI | 1080x1920 (cover frame) | not measurable | not measurable |

What the frames show: real blocky-game avatars in a game world, one character centred and filling most of the frame,
camera at chest height looking slightly up, a 2-3 word caption across the lower middle.

## 2. Measurements (method: numpy on the 3 cover frames; "text" = pixels with R,G,B > 232 or the yellow class)
| Item | 3eL4 | Lx0g | WRjs | Rule |
|---|---|---|---|---|
| Words per caption card | 2 ("TO FORGET") | 1 ("WHILE") | 3 ("WHAT ANY GOOD") | **1-3 words, target 2-3** [ref, 3/3] |
| Caption letter height, % of frame height | 3.2 | 3.1 | (3.2 cap letters; 5.6 incl. other white) | **3.2% ± 0.3** (about 62 px) [ref, 3/3] |
| Caption centre, % of frame height from top | 64.3 | 64.4 | 63.2 | **64% ± 1.5** (y ≈ 1230 px) [ref, 3/3] |
| Caption width, % of frame width | 70 | 28 | 87 | **≤ 87%**, never past the safe margins [ref] |
| Font | heavy rounded sans, all caps | same | same | **weight 800-900, all caps** [ref, 3/3] |
| Outline | black, ~6 px each side | same | same | **6 px ± 2 black outline**, no box [ref, 3/3] |
| Highlight word colour | yellow #f5dd0f (1st word) | none visible (1-word card) | yellow #f8bd09 (1st word) | **one highlighted word per card** [ref, 2/3] |
| Median brightness (luma 0-255) | 145 | 113 | 134 | **115-145** [ref, 3/3] |
| Median saturation (HSV) | 0.68 | 0.41 | 0.49 | **0.40-0.70** [ref, 3/3] |
| Top 10% median colour | #8587a3 (grey-violet wall) | #9a8360 (stone) | #7b80a3 | muted, not pure sky |
| Bottom 10% median colour | #772209 (red bed) | #99795c (stone floor) | #635e12 | warm / textured |
| Darkest values (1st percentile luma) | 4.5 | 1.0 | 4.0 | **near-black ≤ 6** exists (outlines, shadows) |
| Framing | 1 hero centred, head at 10-20% from top | group, hero centred | 1 hero centred | **hero centred, fills 60-90% of width** [ref, 3/3] |
| Camera height | chest, slight low angle | eye/chest | chest, slight low angle | **chest height, 0-15° up** [ref, 3/3] |

## 3. Pattern vs one-off
- **In all 3 (become rules):** 1-3 word all-caps cards; caption centre at 63-64% height; black outline; one centred hero;
  chest-height camera; medium-high saturation; textured blocky surfaces.
- **In 2 of 3:** first word highlighted yellow. Treated as: one highlighted word per card (the spoken word). [ref + ours]
- **Only in 1:** group shot with glowing orbs (Lx0g); bedroom set with a red bed (3eL4 and WRjs share one set, so it
  counts as one location). Not rules.

## 4. The two piles
**Pile 1, FORMULA (we keep):**
- Caption grammar: 1-3 word cards, spoken word highlighted, all caps, heavy weight, black outline, centre at 64% height.
- Framing: one hero centred, chest-height camera, close shots; cut on every story beat.
- Story shape [ours]: rule + stakes in the first 5 s; rising problem; reveal; twist in the last line; ends on the twist, no outro.
- Pacing [ours]: 95-130 words, 3.0-3.6 words/s, 32-45 s, a new shot every 3-6 s, short punch-in at each cut.

**Pile 2, IDENTITY (we replace, never reuse):**
| Theirs | Ours |
|---|---|
| Real Roblox avatars, faces and game world | Original blocky characters built with the kit (no Roblox faces, logos, avatars or names) |
| Their characters (red-haired boy in a yellow or blue striped jumper, blonde girl) | Wren (yellow hooded raincoat, long brown hair), Brooke (pink top, blonde ponytail), Bramblecott townsfolk |
| Their font and yellow (#f5dd0f / #f8bd09) | Montserrat 800 (kit font, OFL) and Bramblecott amber #ffb84d |
| Their world (bedroom, stone plaza) | Bramblecott: classroom, bedroom, street, forest, lake |
| Their music and voice | Our synthesised eerie music bed; Chatterbox built-in voice (MIT) |
| Their channel name, catchphrases, logos | "In this town…" format words only; Bramblecott branding |

## 5. Rules (target ± tolerance)
| # | Rule | Target | Tolerance | Source |
|---|---|---|---|---|
| C1 | Words per caption card | 2-3 | 1-3 | ref 3/3 |
| C2 | Caption centre | 64% of height (1232 px) | ± 1.5% | ref 3/3 |
| C3 | Caption letter height | 3.2% of height (font 88 px) | ± 0.4% | ref 3/3 |
| C4 | Outline | 6 px black | ± 2 px | ref 3/3 |
| C5 | Highlight | the spoken word, amber #ffb84d | swap within ± 0.05 s of the word start | ref 2/3 + ours |
| C6 | Card on screen | from its first word's start to the next card | no gap > 0.4 s mid-sentence | ours |
| F1 | Hero framing | centred, 60-90% of frame width | hero's face never under a caption | ref 3/3 |
| F2 | Camera height | chest, looking 0-15° up | close shots most of the time; 1 wide per 3-4 shots | ref 3/3 + ours |
| M1 | Shot length | 3-6 s | 2-8 s | ours |
| M2 | Camera move | slow push or drift on every shot, eased (smoothstep) | never static for > 2 s | ours |
| M3 | Cut | hard cut with a 7% punch-in that settles in ~0.3 s | no dissolves | ours |
| L1 | Brightness | median luma 115-145 | night shots ≥ 70 | ref 3/3 |
| L2 | Saturation | 0.40-0.70 | one saturated colour per outfit | ref 3/3 + kit |
| S1 | Hook | rule + stakes in the first sentence, ≤ 5 s | ≤ 6.5 s | ours |
| S2 | Length | 32-45 s, 95-130 words | ≤ 60 s | ours |
| S3 | Twist | last line flips the story | must be readable with the sound off | ours |
| A1 | Narration loudness | -14 LUFS integrated, true peak ≤ -1 dBFS | ± 1.5 LU | ours |
| A2 | Music under voice | 17 dB below the voice on the same meter, ducked 45% while speaking | ± 3 dB | ours |
| A3 | Sound effects | whoosh on every cut, boom on reveals, pop on the rule label | never louder than the voice | ours |

## 6. Scoring rubric (8 categories; 5 = usable, 8 = good, 10 = matches the reference formula)
1. **Hook (first 5 s):** 5 = rule stated, no stakes. 8 = rule + stakes in one sentence with a matching image. 10 = rule + stakes + a moving, readable conflict image by 3 s.
2. **Captions:** 5 = readable but off-size or wrong position. 8 = C1-C4 met. 10 = C1-C6 met, highlight exactly on the spoken word, nothing covers a face.
3. **Framing:** 5 = hero visible but small or cut off. 8 = hero centred, chest-height camera. 10 = every shot frames the speaker; two-shots show both faces.
4. **Motion and cuts:** 5 = cuts on beats, static camera. 8 = every shot moves, punch-in on cuts. 10 = moves motivated by the action (push on reveals, low angle on threats).
5. **Acting (faces and poses):** 5 = default faces. 8 = a face change each beat. 10 = face and pose tell the beat with the sound off.
6. **Colour and light:** 5 = flat or murky. 8 = L1-L2 met. 10 = day/night reads instantly and night stays bright enough on a phone.
7. **Story:** 5 = clear but no twist. 8 = rivalry + twist. 10 = twist recontextualises the first line.
8. **Sound:** 5 = voice clear, no bed. 8 = A1-A2 met. 10 = A1-A3 met and the effects land on the cuts.

**Reference frames for side-by-side checks** (local, not in the repo: `/home/user/ext/ref_videos/`):
- Captions: `3eL4UWdLGd8_oardefault.jpg`, `Lx0githPnOc_oardefault.jpg`, `WRjsIa25KMI_oardefault.jpg`
- Framing and camera: `3eL4UWdLGd8_oardefault.jpg`, `WRjsIa25KMI_oardefault.jpg` (single hero), `Lx0githPnOc_oardefault.jpg` (group)
- Colour: all three. Our own frames to compare against: `build/qa/qa_sheet16.png` onward (each video's frame sheet).
- Motion, sound and story: no reference frames exist (videos not accessible).

## 7. Traps that look fine in a still but wrong in motion
- **Caption highlight drifting** ahead of or behind the voice: check the word times against the speech recogniser (we align to it).
- **Captions flashing** when cards are too short (< 0.25 s): merge 1-word cards into the next card.
- **Blink on every frame of a pose hold** looks like a twitch: blink at most every 3-4 s, never during scared/shocked faces.
- **Walk cycles sliding** (feet skating): keep walk speed low for the leg phase used; prefer cutting on arrival.
- **Camera passing through walls** in the bedroom set on wide shots: keep wide shots in street/forest sets.
- **Night too dark on a phone:** the kit's night light keeps walls blue and bright; check median luma ≥ 70.
- **Punch-in plus shake on the same cut** reads as a glitch: use shake only on "boom" beats.

## 8. Feasibility
- **Code can build everything here:** the /roblox kit (three.js, rendered in headless Chrome via HyperFrames) for the
  characters, sets, camera and captions; Chatterbox for the voice; our numpy music bed and effects; ffmpeg for the mix.
  Speed on this 4-core CPU: about 25-30 s of rendering per second of video (3D drawn at half resolution, captions at full).
- **Needs assets or filming:** nothing. No footage, no paid tools.
- **Copyright and trademark:** do not use Roblox's name, logo, faces, avatars or game names in videos, titles or tags,
  and do not reuse the reference channel's characters, font, colours, music or footage. The kit (MIT) and its fonts (OFL)
  are fine to use. The reference cover frames stay out of the repo.
- **To re-measure with the real videos:** `ffprobe` for length and fps; `ffmpeg -vf select='gt(scene,0.3)'` for cuts;
  sample 2 fps plus ±2 frames around each cut; the speech recogniser in `tools/asr.py` for word timings;
  `ffmpeg -af ebur128` with the voice and music measured on the same meter.
