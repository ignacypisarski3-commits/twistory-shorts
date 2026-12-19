"""FREE mode: generate scene images locally with SDXL-Turbo on CPU (no fal.ai credit). Writes fal_BB_K.jpg like fal_gen.py.
Usage: python3 tools/local_gen.py <slug>"""
import os, sys, time, torch
os.environ.setdefault("HF_HOME", "/home/user/shorts/models/hf")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from prompts import PROMPTS, STYLES, STYLE
from diffusers import AutoPipelineForText2Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
torch.set_num_threads(4)
slug = sys.argv[1]
missing = [(bi, k) for bi, ps in enumerate(PROMPTS[slug]) for k, _ in enumerate(ps) if not os.path.exists(f"{ROOT}/build/{slug}/fal_{bi:02d}_{k}.jpg")]
if not missing:
    print("ALL DONE (local): nothing missing", flush=True); sys.exit(0)
pipe = AutoPipelineForText2Image.from_pretrained("stabilityai/sdxl-turbo", variant="fp16", dtype=torch.bfloat16)
pipe.set_progress_bar_config(disable=True)
t0 = time.time(); n = 0
for bi, ps in enumerate(PROMPTS[slug]):
    for k, p in enumerate(ps):
        out = f"{ROOT}/build/{slug}/fal_{bi:02d}_{k}.jpg"
        if os.path.exists(out): continue
        os.makedirs(os.path.dirname(out), exist_ok=True)
        seed = int(os.environ.get("SEED_OFFSET", "0")) + 1000 + bi * 10 + k
        im = pipe(prompt=f"{STYLES.get(slug, STYLE)}, {p}", width=int(os.environ.get("GW", "768")), height=int(os.environ.get("GH", "1344")), num_inference_steps=int(os.environ.get("STEPS", "4")), guidance_scale=0.0,
                  generator=torch.Generator().manual_seed(seed)).images[0]
        im.convert("RGB").save(out, quality=95); n += 1
        print(f"[{n}] {slug} beat {bi} img {k} ({round(time.time() - t0)}s)", flush=True)
print("ALL DONE (local)", flush=True)
