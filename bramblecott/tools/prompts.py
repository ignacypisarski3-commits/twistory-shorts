import os, json, glob
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STYLE = open(f"{ROOT}/tools/style.txt").read().strip()
_specs = [json.load(open(p)) for p in sorted(glob.glob(f"{ROOT}/videos/*.json"))]
PROMPTS = {s["slug"]: s["prompts"] for s in _specs}
# per-video look: spec "style" = "roblox" | "storybook" (default storybook)
STYLES = {s["slug"]: open(f"{ROOT}/tools/style_{s.get('style', 'storybook')}.txt").read().strip() for s in _specs}
HOOK_SUFFIX = {"blockyfree": "", "roblox": ", 3D online game animation, blocky game avatar characters, smooth motion, keep the same look",
               "storybook": ", flat 2D hand-drawn animation, subtle smooth motion, keep the illustrated style, eerie mood"}
HOOK_STYLE = {s["slug"]: HOOK_SUFFIX[s.get("style", "storybook")] for s in _specs}
