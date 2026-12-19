"""Generate Bramblecott channel art with FLUX.2 Pro on fal.ai (key injected by the network proxy)."""
import json, sys, os, urllib.request, concurrent.futures as cf
D = os.path.dirname(os.path.abspath(__file__)); LOG = os.path.join(os.path.dirname(D), "spend.json")
WREN = "a 12-year-old girl with two long dark brown braids and a mustard yellow raincoat"
JOBS = {
 "pfp_A": ({"width": 1024, "height": 1024}, f"centered emblem-like portrait of {WREN} holding up a glowing old brass lantern, seen from the waist up, smiling slightly mysteriously, behind her a tiny crooked storybook village on a hill under a huge pale moon, deep teal and indigo night, warm lantern glow on her face, strong simple silhouette that reads well when small, hand-drawn 2D storybook illustration, thick ink outlines, flat gouache colors, simple stylized shapes, slightly spooky children's picture book look, muted teal and indigo with warm amber lantern light, visible paper grain texture, flat 2D art, not photorealistic, not 3D, no text"),
 "pfp_B": ({"width": 1024, "height": 1024}, "a single crooked storybook cottage with one glowing window and a tall twisted chimney on a small round hill under a huge pale full moon, a little girl in a mustard yellow raincoat holding a lantern at the garden gate, thin mist, deep teal and indigo night, warm amber window glow, bold simple centered composition that reads well when small, hand-drawn 2D storybook illustration, thick ink outlines, flat gouache colors, simple stylized shapes, slightly spooky children's picture book look, muted teal and indigo with warm amber lantern light, visible paper grain texture, flat 2D art, not photorealistic, not 3D, no text"),
 "banner": ({"width": 2048, "height": 1152}, f"wide panoramic view of a crooked old English storybook village at dusk, leaning cottages with glowing amber windows, a stone town gate, a misty lake on the left, a dark pine forest on the right, iron streetlamps, a church bell tower, {WREN} small in the middle of the cobblestone main street holding a lantern, the center of the sky is calm and empty for a title, deep teal and indigo sky with a pale moon, soft volumetric fog, hand-drawn 2D storybook illustration, thick ink outlines, flat gouache colors, simple stylized shapes, slightly spooky children's picture book look, muted teal and indigo with warm amber lantern light, visible paper grain texture, flat 2D art, not photorealistic, not 3D, no text"),
}
def run(name):
    size, prompt = JOBS[name]; out = f"{D}/src/{name}.jpg"
    if os.path.exists(out): return name, "exists"
    body = json.dumps({"prompt": prompt, "image_size": size, "num_images": 1, "output_format": "jpeg"}).encode()
    r = json.load(urllib.request.urlopen(urllib.request.Request("https://fal.run/fal-ai/flux-2-pro", data=body, headers={"Content-Type": "application/json"}), timeout=300))
    urllib.request.urlretrieve(r["images"][0]["url"], out); return name, "ok"
names = sys.argv[1:] or list(JOBS)
with cf.ThreadPoolExecutor(3) as ex:
    for f in cf.as_completed([ex.submit(run, n) for n in names]):
        n, st = f.result(); print(n, st, flush=True)
        if st == "ok":
            sp = json.load(open(LOG)); sp["image_calls"] += 1; sp["est_usd"] = round(sp["est_usd"] + (0.08 if n == "banner" else 0.03), 2); json.dump(sp, open(LOG, "w"))
