import sys, glob, os
from PIL import Image, ImageDraw
slug = sys.argv[1]
fs = sorted(glob.glob(f"/home/user/twistory-shorts/bramblecott/build/{slug}/fal_*.jpg"))
cols = 6; tw, th = 240, 420; rows = (len(fs) + cols - 1) // cols
sheet = Image.new("RGB", (cols * tw, rows * (th + 24)), "white"); d = ImageDraw.Draw(sheet)
for k, f in enumerate(fs):
    x, y = (k % cols) * tw, (k // cols) * (th + 24)
    sheet.paste(Image.open(f).resize((tw - 6, th)), (x + 3, y + 24))
    d.text((x + 6, y + 4), f.split("/")[-1], fill="black")
os.makedirs("/home/user/twistory-shorts/bramblecott/build/qa", exist_ok=True); sheet.save(f"/home/user/twistory-shorts/bramblecott/build/qa/imgs_{slug}.png"); print(f"/home/user/twistory-shorts/bramblecott/build/qa/imgs_{slug}.png")
