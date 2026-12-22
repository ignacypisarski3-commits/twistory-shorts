"""Rebuild queue.csv (imported by the Google Sheet's IMPORTDATA) from every spec whose status is queued/ready/posted.
Newlines in descriptions are written as a literal \\n; the Zap workflow turns them back into line breaks."""
import os, json, glob, csv
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = "https://raw.githubusercontent.com/ignacypisarski3-commits/twistory-shorts/main/media"
rows = []
# Posting order: a spec's optional "queue_pos" (e.g. 7.1 = right after #7), otherwise its number.
specs = [json.load(open(p)) for p in glob.glob(f"{ROOT}/videos/*.json")]
specs.sort(key=lambda s: (float(s.get("queue_pos", int(s["slug"].split("_")[0]))), s["slug"]))
for s in specs:
    if s.get("status") not in ("queued", "ready", "posted"): continue
    if not os.path.exists(f"{ROOT}/media/{s['slug']}.mp4"): continue
    desc = (s["desc"] + "\n\n" + " ".join(s["tags"])).replace("\r", "").replace("\n", "\\n")
    rows.append([s["slug"], s["title"] + " #shorts", desc, f"{RAW}/{s['slug']}.mp4"])
with open(f"{ROOT}/queue.csv", "w", newline="", encoding="utf-8") as f:
    csv.writer(f, quoting=csv.QUOTE_ALL, lineterminator="\n").writerows(rows)
print(len(rows), "videos in queue.csv")
