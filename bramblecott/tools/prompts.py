import os, json, glob
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STYLE = open(f"{ROOT}/tools/style.txt").read().strip()
_specs = [json.load(open(p)) for p in sorted(glob.glob(f"{ROOT}/videos/*.json"))]
PROMPTS = {s["slug"]: s.get("prompts", []) for s in _specs}
# per-video look: spec "style" = "roblox" | "storybook" (default storybook)
_sf = lambda st: f"{ROOT}/tools/style_{st}.txt"
STYLES = {s["slug"]: (open(_sf(s.get('style', 'storybook'))).read().strip() if os.path.exists(_sf(s.get('style', 'storybook'))) else "") for s in _specs}
HOOK_SUFFIX = {"blockyfree": "", "roblox": ", 3D online game animation, blocky game avatar characters, smooth motion, keep the same look",
               "storybook": ", flat 2D hand-drawn animation, subtle smooth motion, keep the illustrated style, eerie mood"}
HOOK_STYLE = {s["slug"]: HOOK_SUFFIX.get(s.get("style", "storybook"), "") for s in _specs}
