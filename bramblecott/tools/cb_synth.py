"""Chatterbox voice (free, local, MIT licence, inaudible AI watermark). Runs inside /home/user/cbenv.
Usage: /home/user/cbenv/bin/python tools/cb_synth.py jobs.json   (jobs.json = [[text, out_wav], ...])"""
import os, sys, json, time
os.environ.setdefault("HF_HUB_DISABLE_XET", "1"); os.environ.setdefault("HF_HOME", "/home/user/shorts/models/hf")
import torch, soundfile as sf
from chatterbox.tts import ChatterboxTTS
torch.set_num_threads(int(os.environ.get("CB_THREADS", "4")))
jobs = json.load(open(sys.argv[1]))
EXAG = float(os.environ.get("CB_EXAGGERATION", "0.5")); CFG = float(os.environ.get("CB_CFG", "0.5"))
REF = os.environ.get("CB_REF") or None          # None = Chatterbox built-in voice (the owner's pick, voice "A")
m = ChatterboxTTS.from_pretrained(device="cpu")
for i, (text, out) in enumerate(jobs):
    torch.manual_seed(1234 + i)
    t = time.time()
    wav = m.generate(text, audio_prompt_path=REF, exaggeration=EXAG, cfg_weight=CFG) if REF else m.generate(text, exaggeration=EXAG, cfg_weight=CFG)
    sf.write(out + ".part.wav", wav.squeeze().cpu().numpy(), m.sr); os.replace(out + ".part.wav", out)
    print(f"[{i+1}/{len(jobs)}] {round(wav.shape[-1] / m.sr, 1)} s in {round(time.time() - t)} s", flush=True)
