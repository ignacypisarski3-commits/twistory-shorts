"""Make the web copy of a finished Short in media/ (committed to the public repo) and print its public URL for Zapier.
Usage: python3 tools/publish.py <slug>"""
import sys, os, subprocess
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO_RAW = "https://raw.githubusercontent.com/ignacypisarski3-commits/twistory-shorts/main/bramblecott/media"
slug = sys.argv[1]
src = f"/home/user/twistory-shorts/bramblecott/output/{slug}.mp4"; os.makedirs(f"{ROOT}/media", exist_ok=True)
dst = f"{ROOT}/media/{slug}.mp4"
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", src, "-c:v", "libx264", "-preset", "slow", "-crf", "22",
                "-pix_fmt", "yuv420p", "-c:a", "copy", "-movflags", "+faststart", dst], check=True)
mb = os.path.getsize(dst) / 1e6
assert mb < 95, f"{dst} is {mb:.0f} MB, too big for GitHub"
print(f"{REPO_RAW}/{slug}.mp4  ({mb:.1f} MB)")
