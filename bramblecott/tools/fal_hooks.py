"""Animate each video's opening image into a 5 s hook clip with Kling (image-to-video) on fal.ai."""
import os, sys, json, base64, time, urllib.request, urllib.error, concurrent.futures as cf
MODEL = "fal-ai/kling-video/v2.1/standard/image-to-video"
import glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from prompts import HOOK_STYLE
MOTION = {json.load(open(p))["slug"]: json.load(open(p))["hook_motion"] for p in sorted(glob.glob(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "videos", "*.json")))}
ONLY = sys.argv[1:]
if ONLY: MOTION = {k: v for k, v in MOTION.items() if k in ONLY}
LOG = "/home/user/twistory-shorts/bramblecott/spend.json"
def run(slug):
    out = f"/home/user/twistory-shorts/bramblecott/build/{slug}/hook.mp4"
    if os.path.exists(out): return slug, "exists"
    img = base64.b64encode(open(f"/home/user/twistory-shorts/bramblecott/build/{slug}/fal_00_0.jpg", "rb").read()).decode()
    body = json.dumps({"prompt": MOTION[slug] + HOOK_STYLE[slug], "image_url": "data:image/jpeg;base64," + img,
                       "duration": "5", "negative_prompt": "blur, distort, low quality, morphing faces, extra limbs"}).encode()
    t = time.time()
    for attempt in range(3):   # long requests can drop (connection reset); retry those, never credit refusals
        try:
            r = json.load(urllib.request.urlopen(urllib.request.Request(f"https://fal.run/{MODEL}", data=body, headers={"Content-Type": "application/json"}), timeout=1200))
            break
        except urllib.error.HTTPError:
            raise
        except Exception as e:
            print(f"retry {slug} after: {e}", flush=True)
            if attempt == 2: raise
            time.sleep(20)
    urllib.request.urlretrieve(r["video"]["url"], out)
    sp = json.load(open(LOG)); sp["clip_calls"] += 1; sp["est_usd"] = round(sp["est_usd"] + 0.5, 2); json.dump(sp, open(LOG, "w"), indent=1)
    return slug, f"{round(time.time() - t)}s"
BAD = []
with cf.ThreadPoolExecutor(2) as ex:
    for f in cf.as_completed([ex.submit(run, s) for s in MOTION]):
        try: print(*f.result(), flush=True)
        except Exception as e:
            msg = str(e)
            if hasattr(e, "read"):
                try: msg += " " + e.read().decode()[:300]
                except Exception: pass
            print("FAILED", msg, flush=True); BAD.append(msg)
print("HOOKS DONE", flush=True)
sys.exit(1 if BAD else 0)
