"""Generate every scene image with FLUX.2 Pro on fal.ai (key injected by the network proxy)."""
import os, sys, json, time, urllib.request, concurrent.futures as cf
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from prompts import PROMPTS, STYLE, STYLES
MODEL = "fal-ai/flux-2-pro"; PRICE = 0.03
LOG = "/home/user/twistory-shorts/bramblecott/spend.json"
spend = json.load(open(LOG))
def call(slug, bi, k, p):
    out = f"/home/user/twistory-shorts/bramblecott/build/{slug}/fal_{bi:02d}_{k}.jpg"
    if os.path.exists(out): return None
    body = json.dumps({"prompt": f"{p}, {STYLES.get(slug, STYLE)}", "image_size": {"width": 768, "height": 1360}, "num_images": 1}).encode()
    for attempt in range(3):
        try:
            req = urllib.request.Request(f"https://fal.run/{MODEL}", data=body, headers={"Content-Type": "application/json"})
            r = json.load(urllib.request.urlopen(req, timeout=240))
            urllib.request.urlretrieve(r["images"][0]["url"], out)
            return (slug, bi, k)
        except Exception as e:
            err = str(e)
            if hasattr(e, "read"):
                try: err += " " + e.read().decode()[:300]
                except Exception: pass
            if "401" in err or "403" in err or "402" in err: print("FAL REFUSED:", err, flush=True)
            if "401" in err or "403" in err or "402" in err: raise
            if "content_policy_violation" in err:
                print(f"BLOCKED by content checker: {slug} beat {bi} image {k}. Reword that prompt.", flush=True); return None
            time.sleep(5 * (attempt + 1))
    raise RuntimeError(f"failed {slug} {bi} {k}: {err}")
only = sys.argv[1:]
todo = [(s, bi, k, p) for s, beats in PROMPTS.items() for bi, ps in enumerate(beats) for k, p in enumerate(ps) if not only or s in only]
t0 = time.time(); n = 0
with cf.ThreadPoolExecutor(2) as ex:
    for f in cf.as_completed([ex.submit(call, *t) for t in todo]):
        res = f.result()
        if res:
            n += 1; spend["image_calls"] += 1; spend["est_usd"] = round(spend["est_usd"] + PRICE, 2)
            json.dump(spend, open(LOG, "w"))
            print(f"[{n}] {res} est total ${spend['est_usd']} ({round(time.time()-t0)}s)", flush=True)
print("ALL DONE", spend, flush=True)
