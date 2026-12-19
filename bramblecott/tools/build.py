"""Full pipeline per Short: render frames -> mix audio -> mux final MP4."""
import sys, os, subprocess, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scripts import SCRIPTS
import render, audio
ROOT = "/home/user/twistory-shorts/bramblecott"
def build(i):
    s = SCRIPTS[i]; d = f"{ROOT}/build/{s['slug']}"; t0 = time.time()
    render.render(s, i); audio.mix(s, i)
    os.makedirs(f"{ROOT}/output", exist_ok=True)
    out = f"{ROOT}/output/{s['slug']}.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{d}/video_noaudio.mp4", "-i", f"{d}/mix.wav",
                    "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
                    "-movflags", "+faststart", out], check=True)
    print(s["slug"], "done in", round(time.time() - t0), "s", flush=True)
if __name__ == "__main__":
    for a in sys.argv[1:]: build(int(a))
