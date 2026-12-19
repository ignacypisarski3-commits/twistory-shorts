"""Re-mix audio and re-mux into the existing rendered video (no re-render)."""
import sys, os, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scripts import SCRIPTS
import audio
for a in sys.argv[1:]:
    i = int(a); s = SCRIPTS[i]; d = f"/home/user/twistory-shorts/bramblecott/build/{s['slug']}"
    audio.mix(s, i)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{d}/video_noaudio.mp4", "-i", f"{d}/mix.wav", "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart",
                    f"/home/user/twistory-shorts/bramblecott/output/{s['slug']}.mp4"], check=True)
    print("remuxed", s["slug"], flush=True)
