import os, json, glob
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STYLE = open(f"{ROOT}/tools/style.txt").read().strip()
PROMPTS = {json.load(open(p))["slug"]: json.load(open(p))["prompts"] for p in sorted(glob.glob(f"{ROOT}/videos/*.json"))}
