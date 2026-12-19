"""Quality checks on a finished Short: streams, sync, black/frozen frames, silence, loudness, clipping, frame sheets."""
import sys, os, json, subprocess, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scripts import SCRIPTS
from PIL import Image
ROOT = "/home/user/twistory-shorts/bramblecott"; SP = "/home/user/twistory-shorts/bramblecott/build/qa"
def run(cmd): return subprocess.run(cmd, capture_output=True, text=True).stderr + subprocess.run(cmd, capture_output=True, text=True).stdout
def qa(i):
    s = SCRIPTS[i]; f = f"{ROOT}/output/{s['slug']}.mp4"; tm = json.load(open(f"{ROOT}/build/{s['slug']}/timing.json"))
    p = json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", f]))
    v = [x for x in p["streams"] if x["codec_type"] == "video"][0]; a = [x for x in p["streams"] if x["codec_type"] == "audio"][0]
    issues = []
    if (int(v["width"]), int(v["height"])) != (1080, 1920): issues.append("size")
    vd, ad = float(v["duration"]), float(a["duration"])
    if abs(vd - ad) > 0.1: issues.append(f"av-length-mismatch {vd} vs {ad}")
    if vd > 60: issues.append(f"too long for Shorts {vd}")
    nb = int(v.get("nb_frames", 0))
    log = subprocess.run(["ffmpeg", "-hide_banner", "-i", f, "-vf", "blackdetect=d=0.1:pix_th=0.08,freezedetect=n=0.001:d=2.5",
                          "-af", "silencedetect=n=-45dB:d=1.2,ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
    blacks = re.findall(r"black_start:([\d.]+)", log); freezes = re.findall(r"freeze_start: ([\d.]+)", log)
    sil = re.findall(r"silence_start: ([\d.]+)", log)
    I = re.findall(r"I:\s+(-?[\d.]+) LUFS", log)[-1]; peak = re.findall(r"Peak:\s+(-?[\d.]+) dBFS", log)[-1]
    if blacks: issues.append(f"black frames at {blacks}")
    if freezes: issues.append(f"frozen video at {freezes}")
    if [x for x in sil if float(x) < vd - 1.5]: issues.append(f"silence at {sil}")
    if float(peak) > -0.5: issues.append(f"peak {peak} dBFS")
    if "error" in log.lower() and "Error while" in log: issues.append("decode errors")
    # frame sheet from the real file: each cut +0.05s (punch/flash) and mid-beat
    ts = []
    for b in tm["beats"]: ts += [b["s"] + 0.05, (b["s"] + b["e"]) / 2]
    os.makedirs(f"{SP}/qa{i+1:02d}", exist_ok=True)
    ims = []
    for k, t in enumerate(ts):
        out = f"{SP}/qa{i+1:02d}/f{k:02d}.png"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{t:.3f}", "-i", f, "-frames:v", "1", out], check=True)
        ims.append(Image.open(out).resize((180, 320)))
    cols = 10; rows = (len(ims) + cols - 1) // cols
    sheet = Image.new("RGB", (180 * cols, 320 * rows), "black")
    for k, im in enumerate(ims): sheet.paste(im, ((k % cols) * 180, (k // cols) * 320))
    sheet.save(f"{SP}/qa_sheet{i+1:02d}.png")
    print(f"{s['slug']}: {vd:.1f}s, {nb} frames, loudness {I} LUFS, peak {peak} dBFS -> {'OK' if not issues else issues}")
    return issues
if __name__ == "__main__":
    bad = {i: qa(i) for i in map(int, sys.argv[1:])}
    sys.exit(1 if any(bad.values()) else 0)
