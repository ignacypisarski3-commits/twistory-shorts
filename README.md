# twistory-shorts

Automated YouTube Shorts for the **Twistory** channel: true stories that sound made up, animated in under a minute.

- `videos/`: one spec per Short (script beats, on-screen labels, image prompts, hook motion).
- `tools/make.py <slug>`: makes a Short end to end (voiceover, speech check, caption sync, FLUX.2 Pro scenes and a Kling hook clip via fal.ai, render, quality checks).
- Finished videos are published as GitHub releases; a Zap workflow posts them from the "Twistory queue" Google Sheet twice a day.
- `CLAUDE.md`: the procedure scheduled sessions follow. `channel/`: channel kit and upload guide.
- `spend.json` / `config.json`: estimated fal.ai spend and the budget cap.
