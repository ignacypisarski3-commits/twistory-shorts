"""Render one Short: animated emoji scenes + word-by-word captions, piped into ffmpeg."""
import sys, os, json, math, re, subprocess, functools
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scripts import SCRIPTS

ROOT = "/home/user/shorts"
W, H, FPS = 1080, 1920, 30
FONT = "/usr/share/fonts/truetype/inter/Inter-Black.ttf"
CAP_Y = 1420          # caption centre line (clear of the Shorts UI at the bottom)
PROP_DY, SIZE_K = 120, 1.12
LABEL_Y = 360         # label centre line

def font(size):
    return _font(size)
@functools.lru_cache(None)
def _font(size):
    for p in [FONT, "/usr/share/fonts/opentype/inter/Inter-Black.otf"]:
        if os.path.exists(p): return ImageFont.truetype(p, size)
    return ImageFont.truetype(subprocess.check_output(["fc-match", "-f", "%{file}", "Inter:black"]).decode(), size)

# ---------------------------------------------------------------- easing
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def out_cubic(x): x = clamp(x); return 1 - (1 - x) ** 3
def out_back(x, s=1.9):
    x = clamp(x); x -= 1; return x * x * ((s + 1) * x + s) + 1
def out_bounce(x):
    x = clamp(x); n, d = 7.5625, 2.75
    if x < 1 / d: return n * x * x
    if x < 2 / d: x -= 1.5 / d; return n * x * x + 0.75
    if x < 2.5 / d: x -= 2.25 / d; return n * x * x + 0.9375
    x -= 2.625 / d; return n * x * x + 0.984375

# ---------------------------------------------------------------- backgrounds
def vgrad(c1, c2, h=H, w=W):
    t = np.linspace(0, 1, h)[:, None, None]
    a = np.array(c1, float)[None, None] * (1 - t) + np.array(c2, float)[None, None] * t
    return np.repeat(a, w, axis=1)

def rgb(hx): hx = hx.lstrip("#"); return tuple(int(hx[i:i + 2], 16) for i in (0, 2, 4))

def finish(arr, seed=0, vignette=0.55):
    arr = arr.astype(float)
    yy, xx = np.mgrid[0:H, 0:W]
    d = np.sqrt(((xx - W / 2) / (W * 0.75)) ** 2 + ((yy - H * 0.42) / (H * 0.62)) ** 2)
    arr *= (1 - vignette * clamp_arr(d - 0.45, 0, 1) ** 1.6)[..., None]
    rs = np.random.RandomState(seed)
    arr += rs.normal(0, 3.0, (H, W, 1))
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))

def clamp_arr(a, lo, hi): return np.minimum(np.maximum(a, lo), hi)

def skyline(d, rs, base, col, hmin, hmax, win=None, wmin=70, wmax=170):
    x = -20
    while x < W + 20:
        w = rs.randint(wmin, wmax); h = rs.randint(hmin, hmax)
        d.rectangle([x, base - h, x + w, base], fill=col)
        if rs.rand() < 0.3: d.polygon([(x, base - h), (x + w // 2, base - h - rs.randint(30, 70)), (x + w, base - h)], fill=col)
        if win:
            for yy in range(base - h + 25, base - 30, 46):
                for xx in range(x + 16, x + w - 24, 34):
                    if rs.rand() < 0.55: d.rectangle([xx, yy, xx + 14, yy + 20], fill=win)
        x += w + rs.randint(-10, 12)

def waves(d, y0, y1, col, step=70, rs=None):
    for y in range(y0 + 30, y1, step):
        for x in range(-40, W + 40, 160):
            off = (y // step % 2) * 80
            d.arc([x + off, y, x + off + 90, y + 30], 200, 340, fill=col, width=6)

@functools.lru_cache(None)
def background(name):
    rs = np.random.RandomState(abs(hash(name)) % 2**31)
    if name in ("city_old", "city", "paris"):
        sky = {"city_old": ("#f6dfae", "#e6b27a"), "city": ("#9fd3ff", "#e3f3ff"), "paris": ("#f7b9a6", "#9384c9")}[name]
        a = vgrad(rgb(sky[0]), rgb(sky[1]))
        im = Image.fromarray(a.astype(np.uint8)); d = ImageDraw.Draw(im)
        if name != "city": d.ellipse([700, 250, 940, 490], fill=(255, 240, 200) if name == "city_old" else (255, 220, 200))
        far = {"city_old": "#c99a6b", "city": "#9bb4cc", "paris": "#7b6aa8"}[name]
        near = {"city_old": "#8d6545", "city": "#5f7894", "paris": "#4e3f7a"}[name]
        win = {"city_old": "#f3cf8a", "city": "#d7ecff", "paris": "#ffd58a"}[name]
        skyline(d, rs, 1260, far, 300, 600)
        skyline(d, rs, 1260, near, 140, 420, win=win)
        ground = {"city_old": "#6b4e36", "city": "#59646f", "paris": "#3b2f5c"}[name]
        d.rectangle([0, 1260, W, H], fill=ground)
        d.rectangle([0, 1260, W, 1276], fill=tuple(min(255, c + 30) for c in rgb(ground)))
        return finish(np.array(im), 1)
    if name in ("sea", "harbor", "river", "night_sea"):
        top, bot, wtop, wbot, horizon = {
            "sea": ("#7cc4ff", "#d8f0ff", "#2f86c9", "#174f86", 1030),
            "harbor": ("#a6d4f5", "#f0e6cf", "#3a7fb0", "#1d4d73", 1150),
            "river": ("#cfe3c7", "#efe3b8", "#7a6a35", "#4a3f1c", 1090),
            "night_sea": ("#060b1f", "#1b2650", "#0d1a36", "#050a18", 1090)}[name]
        a = vgrad(rgb(top), rgb(bot))
        a[horizon:] = vgrad(rgb(wtop), rgb(wbot), h=H - horizon)
        im = Image.fromarray(a.astype(np.uint8)); d = ImageDraw.Draw(im)
        if name == "night_sea":
            for _ in range(140):
                x, y, r = rs.randint(0, W), rs.randint(0, horizon - 40), rs.choice([1, 1, 2, 3])
                d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255))
        else:
            for _ in range(3):
                x, y = rs.randint(0, W), rs.randint(120, 520)
                for k in range(4): d.ellipse([x + k * 60 - 90, y - 30 - (k % 2) * 25, x + k * 60 + 40, y + 40], fill=(255, 255, 255))
        if name == "harbor":
            d.rectangle([0, horizon - 10, 380, horizon + 30], fill=(110, 80, 55))
            for x in range(20, 380, 70): d.rectangle([x, horizon + 30, x + 16, horizon + 160], fill=(90, 62, 40))
        wc = (255, 255, 255, 90) if name != "night_sea" else (80, 110, 170)
        waves(d, horizon, H, tuple(min(255, c + 45) for c in rgb(wtop)))
        return finish(np.array(im), 2)
    if name == "hot":
        yy, xx = np.mgrid[0:H, 0:W]
        dd = np.sqrt((xx - W / 2) ** 2 + (yy - 700) ** 2) / 1200
        a = np.array(rgb("#ffe27a"))[None, None] * (1 - dd[..., None]) + np.array(rgb("#f0662c"))[None, None] * dd[..., None]
        im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
        for i in range(24):
            ang = i * math.pi / 12
            d.line([(W / 2 + math.cos(ang) * 420, 700 + math.sin(ang) * 420), (W / 2 + math.cos(ang) * 1500, 700 + math.sin(ang) * 1500)], fill=(255, 220, 120), width=18)
        return finish(np.array(im), 3)
    if name == "paper":
        a = vgrad(rgb("#f5ead2"), rgb("#e8d6b0"))
        im = Image.fromarray(a.astype(np.uint8)); d = ImageDraw.Draw(im)
        for y in range(160, H, 64): d.line([(0, y), (W, y)], fill=(220, 200, 165), width=2)
        d.line([(120, 0), (120, H)], fill=(230, 150, 140), width=3)
        return finish(np.array(im), 4, 0.45)
    if name == "dark":
        yy, xx = np.mgrid[0:H, 0:W]
        dd = clamp_arr(np.sqrt((xx - W / 2) ** 2 + (yy - 760) ** 2) / 1100, 0, 1)
        a = np.array(rgb("#3a3f52"))[None, None] * (1 - dd[..., None]) + np.array(rgb("#08090d"))[None, None] * dd[..., None]
        return finish(a, 5, 0.3)
    if name == "parliament":
        a = vgrad(rgb("#7a2323"), rgb("#3e0f13"))
        im = Image.fromarray(a.astype(np.uint8)); d = ImageDraw.Draw(im)
        for x in range(60, W, 240):
            d.rectangle([x, 220, x + 150, 1130], outline=(150, 60, 55), width=6)
            d.arc([x, 160, x + 150, 320], 180, 360, fill=(150, 60, 55), width=6)
        d.rectangle([0, 1170, W, H], fill=rgb("#5a3a22"))
        d.rectangle([0, 1170, W, 1186], fill=rgb("#c9a14a"))
        for x in range(0, W, 120): d.line([(x, 1186), (x, H)], fill=rgb("#4a2f1b"), width=4)
        return finish(np.array(im), 6)
    if name in ("lab", "map"):
        a = vgrad(rgb("#123a63"), rgb("#0b2440")) if name == "lab" else vgrad(rgb("#3f95d6"), rgb("#1f5f9c"))
        im = Image.fromarray(a.astype(np.uint8)); d = ImageDraw.Draw(im)
        step = 60 if name == "lab" else 135
        col = (40, 90, 140) if name == "lab" else (110, 175, 230)
        for x in range(0, W, step): d.line([(x, 0), (x, H)], fill=col, width=2)
        for y in range(0, H, step): d.line([(0, y), (W, y)], fill=col, width=2)
        if name == "map":
            d.ellipse([-260, 1150, 380, 1700], fill=rgb("#d9c48a"))
            d.ellipse([820, 180, 1300, 520], fill=rgb("#d9c48a"))
        return finish(np.array(im), 7)
    if name in ("sky",):
        a = vgrad(rgb("#5fb2ff"), rgb("#d9efff"))
        im = Image.fromarray(a.astype(np.uint8)); d = ImageDraw.Draw(im)
        for _ in range(6):
            x, y = rs.randint(-100, W), rs.randint(150, 1500)
            for k in range(5): d.ellipse([x + k * 55 - 100, y - 30 - (k % 2) * 30, x + k * 55 + 50, y + 50], fill=(255, 255, 255))
        return finish(np.array(im), 8, 0.4)
    if name == "jungle":
        a = vgrad(rgb("#3f8f4a"), rgb("#123a1c"))
        im = Image.fromarray(a.astype(np.uint8)); d = ImageDraw.Draw(im)
        for _ in range(60):
            x, y = rs.randint(-100, W + 100), rs.randint(-100, H)
            if 180 < x < 900 and 550 < y < 1280 and rs.rand() < 0.8: continue
            g = rs.randint(25, 70)
            d.ellipse([x - 160, y - 60, x + 160, y + 60], fill=(15, g + 40, 25))
        d.rectangle([0, 1280, W, H], fill=rgb("#24411c"))
        return finish(np.array(im), 9)
    if name == "outdoor":
        a = vgrad(rgb("#8fd0ff"), rgb("#e6f6ff"))
        a[1230:] = vgrad(rgb("#6cb84a"), rgb("#3c7a2a"), h=H - 1230)
        im = Image.fromarray(a.astype(np.uint8)); d = ImageDraw.Draw(im)
        d.ellipse([-200, 1110, 600, 1370], fill=rgb("#5fa844")); d.ellipse([500, 1130, 1300, 1390], fill=rgb("#57a03e"))
        return finish(np.array(im), 10)
    if name in ("hospital", "interior"):
        wall1, wall2, panel, floor = {"hospital": ("#e3f4ef", "#c4e4db", "#8fc7b9", "#a9bfb9"),
                                      "interior": ("#f1dcb7", "#dfc092", "#a0714a", "#7a5235")}[name]
        a = vgrad(rgb(wall1), rgb(wall2))
        im = Image.fromarray(a.astype(np.uint8)); d = ImageDraw.Draw(im)
        d.rectangle([0, 1130, W, 1240], fill=rgb(panel))
        d.rectangle([0, 1240, W, H], fill=rgb(floor))
        for x in range(-200, W + 200, 180): d.line([(W / 2 + (x - W / 2) * 0.4, 1240), (x, H)], fill=tuple(c - 18 for c in rgb(floor)), width=4)
        if name == "interior":
            d.rectangle([700, 220, 960, 560], fill=(250, 240, 220), outline=(120, 85, 55), width=14)
            d.line([(830, 220), (830, 560)], fill=(120, 85, 55), width=10); d.line([(700, 390), (960, 390)], fill=(120, 85, 55), width=10)
        return finish(np.array(im), 11)
    if name == "sewer":
        a = vgrad(rgb("#4a4f45"), rgb("#23271f"))
        im = Image.fromarray(a.astype(np.uint8)); d = ImageDraw.Draw(im)
        for row, y in enumerate(range(0, 1330, 70)):
            off = (row % 2) * 70
            for x in range(-140 + off, W, 140): d.rectangle([x, y, x + 134, y + 64], outline=(70, 75, 62), width=4)
        d.rectangle([0, 1280, W, H], fill=rgb("#33452c"))
        waves(d, 1280, H, (70, 95, 60))
        return finish(np.array(im), 12)
    raise ValueError(name)

# ---------------------------------------------------------------- sprites
def ekey(e): return "-".join(f"{ord(c):x}" for c in e if ord(c) != 0xfe0f)

@functools.lru_cache(None)
def base_sprite(e):
    if e == "EIFFEL":
        im = Image.open(f"{ROOT}/assets/emoji/{ekey('🗼')}.png").convert("RGBA")
        g = ImageOps.grayscale(im)
        col = ImageOps.colorize(g, black="#2b1f16", white="#c79a63", mid="#7a5a3c").convert("RGBA")
        col.putalpha(im.getchannel("A"))
        return col
    return Image.open(f"{ROOT}/assets/emoji/{ekey(e)}.png").convert("RGBA")

@functools.lru_cache(maxsize=4096)
def sprite(e, size, rot=0):
    im = base_sprite(e)
    s = max(8, int(size))
    im = im.resize((s, s), Image.LANCZOS)
    if rot: im = im.rotate(rot, resample=Image.BICUBIC, expand=True)
    a = im.getchannel("A")
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
    sh.putalpha(a.point(lambda v: int(v * 0.35)).filter(ImageFilter.GaussianBlur(max(2, s // 40))))
    return im, sh

# ---------------------------------------------------------------- props
ENTRANCES = {"pop", "slide_l", "slide_r", "drop", "fade"}

def prop_state(anim, lt, bdur, seed):
    parts = anim.split("+")
    if not ENTRANCES & set(parts): parts = ["pop"] + parts
    dx = dy = 0.0; sc = 1.0; rot = 0.0; al = 1.0
    if lt < 0: return None
    for p in parts:
        if p == "pop": sc *= 0.5 + 0.5 * out_back(lt / 0.26)
        elif p == "slide_l": dx -= 650 * (1 - out_cubic(lt / 0.32))
        elif p == "slide_r": dx += 650 * (1 - out_cubic(lt / 0.32))
        elif p == "drop": dy -= 800 * (1 - out_bounce(lt / 0.55))
        elif p == "fade": al *= 0.35 + 0.65 * clamp(lt / 0.45)
        elif p == "bob": dy += 16 * math.sin(2 * math.pi * 0.75 * lt + seed)
        elif p == "shake":
            k = int(lt * FPS); r = np.random.RandomState((seed * 1000 + k) % 2**31)
            dx += r.uniform(-8, 8); dy += r.uniform(-8, 8)
        elif p == "grow": sc *= 0.72 + 0.4 * out_cubic(lt / max(0.5, bdur))
        elif p == "spin": rot += -120 * lt
        elif p == "pulse": sc *= 1 + 0.05 * math.sin(2 * math.pi * 1.4 * lt)
        elif p == "drift": dx += 55 * lt
        elif p == "tilt": rot += 9 * math.sin(2 * math.pi * 0.7 * lt)
    return dx, dy, max(0.0, sc), rot, al

def paste_prop(canvas, e, x, y, size, st):
    dx, dy, sc, rot, al = st
    s = size * sc
    if s < 8 or al <= 0.01: return
    s = round(s / 2) * 2
    r = round(rot / 3) * 3 if rot else 0
    im, sh = sprite(e, s, r)
    if al < 1:
        im = im.copy(); im.putalpha(im.getchannel("A").point(lambda v: int(v * al)))
        sh = sh.copy(); sh.putalpha(sh.getchannel("A").point(lambda v: int(v * al)))
    cx, cy = int(x + dx - im.width / 2), int(y + dy - im.height / 2)
    off = max(6, int(s * 0.035))
    _safe(canvas, sh, cx + off, cy + int(off * 1.6))
    _safe(canvas, im, cx, cy)

def _safe(canvas, im, x, y):
    # alpha_composite requires non-negative dest; crop when partly off-canvas
    sx, sy = max(0, -x), max(0, -y)
    if sx >= im.width or sy >= im.height or x >= W or y >= H: return
    crop = im.crop((sx, sy, min(im.width, W - x), min(im.height, H - y)))
    if crop.width <= 0 or crop.height <= 0: return
    canvas.alpha_composite(crop, (max(0, x), max(0, y)))

# ---------------------------------------------------------------- labels & captions
ACCENTS = ["#ff3b3b", "#ff8a00", "#2d7ff9", "#00a86b", "#8b5cf6", "#e91e63", "#0097a7", "#f4511e", "#3949ab", "#c2185b"]

def fmt_num(v, end):
    return f"{int(round(v)):,}" if end >= 10000 else str(int(round(v)))

@functools.lru_cache(maxsize=512)
def label_img(text, accent, size=86, minw=0):
    f = font(size)
    while f.getlength(text) > 900 and size > 40:
        size -= 4; f = font(size)
    tw = max(f.getlength(text), minw); bb = f.getbbox("0AYg")
    th = bb[3] - bb[1]
    pad_x, pad_y = 44, 30
    w, h = int(tw + 2 * pad_x), int(th + 2 * pad_y)
    im = Image.new("RGBA", (w + 24, h + 24), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([12, 20, 12 + w, 20 + h], 28, fill=(0, 0, 0, 110))
    d.rounded_rectangle([12, 12, 12 + w, 12 + h], 28, fill=rgb(accent) + (255,), outline=(255, 255, 255, 255), width=6)
    d.text((12 + w / 2, 12 + h / 2), text, font=f, fill=(255, 255, 255), anchor="mm")
    return im, size

def clean_word(w):
    w = w.upper().replace("\u2014", "")
    return re.sub(r"[.,;:\"]", "", w)

def build_chunks(words):
    chunks = []; cur = []
    for i, w in enumerate(words):
        cur.append(i)
        txt = " ".join(clean_word(words[j]["w"]) for j in cur)
        nxt = words[i + 1] if i + 1 < len(words) else None
        brk = (len(cur) >= 3 or len(txt) >= 13 or re.search(r"[,.;:!?\u2014]$", w["w"])
               or nxt is None or nxt["beat"] != w["beat"])
        if nxt is not None and not brk:
            if len(txt) + 1 + len(clean_word(nxt["w"])) > 17: brk = True
        # don't strand a short clause-ending word on its own
        if brk and nxt is not None and nxt["beat"] == w["beat"] and not re.search(r"[,.;:!?\u2014]$", w["w"]) \
           and re.search(r"[,.;:!?\u2014]$", nxt["w"]) and len(clean_word(nxt["w"])) <= 5 \
           and len(txt) + 1 + len(clean_word(nxt["w"])) <= 19 and len(cur) <= 3:
            brk = False
        if brk: chunks.append(cur); cur = []
    out = []
    for k, c in enumerate(chunks):
        s = words[c[0]]["s"]
        e = words[chunks[k + 1][0]]["s"] if k + 1 < len(chunks) else words[c[-1]]["e"] + 0.4
        if e - words[c[-1]]["e"] > 0.45: e = words[c[-1]]["e"] + 0.45
        out.append({"idx": c, "s": s, "e": e})
    return out

@functools.lru_cache(maxsize=4096)
def caption_img(words_t, active):
    size = 100
    f = font(size)
    space = f.getlength(" ")
    while sum(f.getlength(w) for w in words_t) + space * (len(words_t) - 1) > 960 and size > 50:
        size -= 4; f = font(size); space = f.getlength(" ")
    total = sum(f.getlength(w) for w in words_t) + space * (len(words_t) - 1)
    stroke = max(6, size // 9)
    im = Image.new("RGBA", (int(total + 4 * stroke + 20), int(size * 1.6)), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    x = 2 * stroke + 10; y = im.height / 2
    for i, w in enumerate(words_t):
        col = (255, 225, 60) if i == active else (255, 255, 255)
        d.text((x, y + 8), w, font=f, fill=(0, 0, 0, 150), anchor="lm", stroke_width=stroke, stroke_fill=(0, 0, 0, 150))
        d.text((x, y), w, font=f, fill=col, anchor="lm", stroke_width=stroke, stroke_fill=(0, 0, 0))
        x += f.getlength(w) + space
    return im


# ---------------------------------------------------------------- generated scene images
MOVES = ["in", "left", "out", "right", "in", "up", "out", "down"]
def segments(script, beats):
    """Split each beat into shots, one per generated image; the opening shot plays the hook clip if present."""
    d = f"{ROOT}/build/{script['slug']}"; segs = []
    hook = f"{d}/hook.mp4"; HOOK_LEN = 5.0
    for bi, b in enumerate(beats):
        bs = 0.0 if bi == 0 else b["s"]; be = b["e"]
        k = 0; paths = []
        while os.path.exists(f"{d}/fal_{bi:02d}_{k}.jpg"): paths.append(f"{d}/fal_{bi:02d}_{k}.jpg"); k += 1
        assert paths, f"missing image for {script['slug']} beat {bi}"
        if bi == 0 and os.path.exists(hook):
            he = min(HOOK_LEN, be)
            segs.append({"s": 0.0, "e": he, "path": hook, "beat": 0, "move": "video"})
            rest = paths[1:]
            if be - he > 0.3:
                if not rest: rest = [paths[0]]
                step = (be - he) / len(rest)
                for j, pth in enumerate(rest):
                    segs.append({"s": he + j * step, "e": he + (j + 1) * step, "path": pth, "beat": 0, "move": "out"})
            else:
                segs[-1]["e"] = be
            continue
        n = len(paths); step = (be - bs) / n
        cuts = [bs + k * step for k in range(n)] + [be]
        # one image per sentence: cut where each sentence starts (word timings), not at equal slices
        try:
            ws = [w for w in json.load(open(f"{d}/timing.json"))["words"] if w.get("beat") == bi]
            starts = [ws[0]["s"]] + [ws[i + 1]["s"] for i, w in enumerate(ws[:-1]) if re.search(r"[.!?]['\"]*$", w["w"])]
            if len(starts) == n and n > 1:
                cuts = [bs] + starts[1:] + [be]
        except Exception:
            pass
        for k, pth in enumerate(paths):
            # no hook clip: the opening shot gets a stronger "fake hook" camera move instead
            segs.append({"s": cuts[k], "e": cuts[k + 1], "path": pth, "beat": bi,
                         "move": "hook" if (bi == 0 and k == 0) else MOVES[(len(segs) * 3 + bi) % len(MOVES)]})
    if script.get("pace") == "fast" or os.environ.get("PACE") == "fast":
        segs = fast_cuts(segs)
    return segs

# "fast" pace: more cuts without more images. A shot longer than the limit is split into sub-shots of the same
# image, each framed differently (full, then close-ups on different parts). Shorter limit in the first seconds.
FOCUS = [(0.5, 0.45, 1.3), (0.42, 0.55, 1.38), (0.58, 0.5, 1.35), (0.5, 0.62, 1.3)]
def fast_cuts(segs):
    out = []
    for sg in segs:
        if sg["move"] == "video": out.append(sg); continue
        dur = sg["e"] - sg["s"]; lim = 1.25 if sg["s"] < 5.0 else 2.1
        n = max(1, int(math.ceil(dur / lim)))
        for j in range(n):
            x = dict(sg, s=sg["s"] + dur * j / n, e=sg["s"] + dur * (j + 1) / n)
            if j > 0:
                fx_, fy_, zm = FOCUS[(j - 1 + len(out)) % len(FOCUS)]
                x.update(focus=(fx_, fy_), zoom=zm, move=MOVES[(len(out) * 5 + j) % len(MOVES)])
            out.append(x)
    return out

class ClipReader:
    """Sequential frame reader for a video clip, resampled to 30 fps and cropped to 1080x1920."""
    def __init__(self, path):
        self.p = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-i", path, "-vf",
            f"fps={FPS},scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
            stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
        self.i = -1; self.last = None
    def get(self, idx):
        while self.i < idx:
            buf = self.p.stdout.read(W * H * 3)
            if len(buf) < W * H * 3: break
            self.last = Image.frombytes("RGB", (W, H), buf); self.i += 1
        return self.last.copy()

@functools.lru_cache(maxsize=3)
def scene_image(path):
    im = Image.open(path).convert("RGB")
    im = im.resize((im.width * 2, im.height * 2), Image.LANCZOS)
    return im.filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=2))

def _overlay():
    a = np.zeros((H, W, 4), np.uint8)
    y = np.arange(H)
    band = np.clip(1 - np.abs(y - CAP_Y) / 330, 0, 1) ** 1.5 * 120          # dark band behind captions
    top = np.clip(1 - y / 520, 0, 1) ** 2 * 70                                # slight darkening behind labels
    a[..., 3] = np.maximum(band, top)[:, None].astype(np.uint8)
    return Image.fromarray(a, "RGBA")
OVERLAY = [None]
READERS = {}

# ---------------------------------------------------------------- frame
def render(script, index, preview=None):
    d = f"{ROOT}/build/{script['slug']}"
    tm = json.load(open(f"{d}/timing.json"))
    beats, words = tm["beats"], tm["words"]
    chunks = build_chunks(words)
    accent = ACCENTS[index % len(ACCENTS)]
    dur = tm["duration"]; n = int(math.ceil(dur * FPS))
    out = f"{d}/video_noaudio.mp4"
    if preview is not None:
        frames = sorted(int(p * FPS) for p in preview)
    else:
        frames = range(n)
    ff = None if preview is not None else subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "18",
                           "-pix_fmt", "yuv420p", "-threads", "2", out], stdin=subprocess.PIPE)
    if OVERLAY[0] is None: OVERLAY[0] = _overlay()
    READERS.clear()
    segs = segments(script, beats)
    ci = 0; si = 0
    for fi in frames:
        t = fi / FPS
        bi = 0
        while bi + 1 < len(beats) and t >= beats[bi + 1]["s"]: bi += 1
        b = script["beats"][bi]; bs, be = beats[bi]["s"], beats[bi]["e"]
        if bi == 0: bs = 0.0
        bt = t - bs; bdur = be - bs
        text, bgname, props, label, fx = b
        while si + 1 < len(segs) and t >= segs[si + 1]["s"]: si += 1
        sg = segs[si]; st = t - sg["s"]; sdur = sg["e"] - sg["s"]
        # camera on the generated image: per-shot Ken Burns move + punch-in at every cut + shake
        if sg["move"] == "video":
            if READERS.get(sg["path"]) is None: READERS[sg["path"]] = ClipReader(sg["path"])
            frame = READERS[sg["path"]].get(int(round(st * FPS)))
            if fx in ("boom", "shake") and bt < 0.7:
                r = np.random.RandomState(fi); amp = 20 * (1 - bt / 0.7)
                frame = frame.resize((W, H), Image.BICUBIC, box=(20 + r.uniform(-amp, amp), 36 + r.uniform(-amp, amp), W - 20 + r.uniform(-amp, amp), H - 36 + r.uniform(-amp, amp)))
            frame.paste(OVERLAY[0], (0, 0), OVERLAY[0])
            img = None
        else:
            img = scene_image(sg["path"])
        if img is not None:
          IW, IH = img.size
          move = sg["move"]; u = clamp(st / max(sdur, 0.1))
          ease = u * u * (3 - 2 * u)
          z = {"in": 1.0 + 0.13 * ease, "out": 1.13 - 0.13 * ease}.get(move, 1.09)
          if move == "hook":
              # fake hook clip: fast-then-settling push-in, slow drift and a light handheld sway
              hk = 1 - (1 - clamp(st / max(sdur, 0.1))) ** 2.2
              z = 1.0 + 0.34 * hk
          z *= 1 + 0.07 * math.exp(-st * 11)
          z *= sg.get("zoom", 1.0)
          ch = IH / z; cw = ch * W / H
          if cw > IW: cw = IW; ch = cw * H / W
          cx, cy = (IW * sg["focus"][0], IH * sg["focus"][1]) if "focus" in sg else (IW / 2, IH / 2)
          mx, my = (IW - cw) / 2, (IH - ch) / 2
          if move == "hook":
              cx += IW * (0.035 * hk + 0.012 * math.sin(st * 1.7))
              cy += IH * (-0.02 * hk + 0.008 * math.cos(st * 1.3))
          if move == "left": cx += mx * (0.8 - 1.6 * ease)
          elif move == "right": cx -= mx * (0.8 - 1.6 * ease)
          elif move == "up": cy += my * (0.8 - 1.6 * ease)
          elif move == "down": cy -= my * (0.8 - 1.6 * ease)
          if fx in ("boom", "shake") and bt < 0.7:
              r = np.random.RandomState(fi); amp = 30 * (1 - bt / 0.7)
              cx += r.uniform(-amp, amp); cy += r.uniform(-amp, amp)
          x0 = clamp(cx - cw / 2, 0, IW - cw); y0 = clamp(cy - ch / 2, 0, IH - ch)
          frame = img.resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + cw, y0 + ch))
          frame.paste(OVERLAY[0], (0, 0), OVERLAY[0])
        # label
        if label:
            lt = bt - 0.05
            if lt >= 0:
                if isinstance(label, tuple):
                    end = label[1]; start = label[3] if len(label) > 3 else 0
                    v = start + (end - start) * out_cubic(lt / 1.3)
                    final = fmt_num(end, end) + label[2]
                    txt = fmt_num(v, end) + label[2]
                    f0 = label_img(final, accent)[1]
                    minw = font(f0).getlength(final)
                    im, _ = label_img(txt, accent, f0, minw)
                else:
                    im, _ = label_img(label, accent)
                sc = 0.4 + 0.6 * out_back(lt / 0.26)
                if sc > 0.02:
                    im2 = im.resize((max(2, int(im.width * sc)), max(2, int(im.height * sc))), Image.BILINEAR)
                    frame.paste(im2, (int(W / 2 - im2.width / 2), int(LABEL_Y - im2.height / 2)), im2)
        # captions
        while ci + 1 < len(chunks) and t >= chunks[ci + 1]["s"]: ci += 1
        c = chunks[ci]
        if c["s"] <= t < c["e"]:
            ws = tuple(clean_word(words[j]["w"]) for j in c["idx"])
            act = 0
            for k, j in enumerate(c["idx"]):
                if t >= words[j]["s"]: act = k
            cim = caption_img(ws, act)
            sc = 0.82 + 0.18 * out_back((t - c["s"]) / 0.13, 2.4)
            if abs(sc - 1) > 0.01:
                cim = cim.resize((max(2, int(cim.width * sc)), max(2, int(cim.height * sc))), Image.BILINEAR)
            frame.paste(cim, (int(W / 2 - cim.width / 2), int(CAP_Y - cim.height / 2)), cim)
        # flash
        if fx in ("flash", "boom") and bt < 0.3:
            a = 0.55 * math.exp(-bt * 12)
            frame = Image.blend(frame, Image.new("RGB", (W, H), (255, 255, 255)), a)
        if ff is None:
            frame.save(f"{d}/preview_{fi:05d}.png"); continue
        ff.stdin.write(frame.tobytes())
    if ff is None: return None, len(frames)
    ff.stdin.close(); ff.wait()
    assert ff.returncode == 0
    return out, n

if __name__ == "__main__":
    only = sys.argv[1:]
    for i, s in enumerate(SCRIPTS):
        if only and s["slug"] not in only: continue
        import time; t0 = time.time()
        out, n = render(s, i)
        print(s["slug"], n, "frames", round(time.time() - t0), "s", flush=True)
