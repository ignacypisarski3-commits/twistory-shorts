"""Make one Short end to end from videos/<slug>.json. Stops (non-zero exit) at the first failed step.
Usage: python3 tools/make.py <slug>"""
import sys, os, subprocess
T = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, T)
from scripts import index_of
slug = sys.argv[1]; i = str(index_of(slug))
FREE = os.environ.get("FREE") == "1"   # out of fal.ai credit: local images + local voice, no hook clip
if FREE: os.environ.setdefault("TTS_ENGINE", "chatterbox")
steps = [
    ("voiceover", ["tts.py", slug]),
    ("speech check", ["asr.py", i]),
    ("caption sync", ["align.py", i]),
    ("scene images (local SDXL-Turbo)", ["local_gen.py", slug]) if FREE else ("scene images (fal FLUX.2 Pro)", ["fal_gen.py", slug]),
    *([] if FREE else [("hook clip (fal Kling)", ["fal_hooks.py", slug])]),
    ("render + mix", ["build.py", i]),
    ("quality checks", ["qa.py", i]),
]
for name, cmd in steps:
    print(f"== {name}", flush=True)
    r = subprocess.run([sys.executable, os.path.join(T, cmd[0])] + cmd[1:])
    if r.returncode != 0:
        print(f"FAILED at step: {name}"); sys.exit(1)
print(f"OK: output/{slug}.mp4")
