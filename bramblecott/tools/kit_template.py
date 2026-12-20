"""Assemble the Bramblecott story template from the /roblox STYLE KIT (claude-animation-skills, MIT) + kit/story_scene.js."""
import os, re
from pathlib import Path
SKILLS = Path(os.environ.get("ANIM_SKILLS", "/home/user/ext/claude-animation-skills"))
HERE = Path(__file__).resolve().parent.parent
def build_template(out):
    src = (SKILLS / "skills/roblox/template.html").read_text(encoding="utf-8")
    cut = src.index("// #  SCENE")
    head = src[:src.rindex("\n", 0, src.rindex("\n", 0, cut))]   # drop the '// ####' line above the SCENE banner
    # render the 3D at a lower internal resolution (captions stay sharp in the SVG layer): PR from SPEC, default 0.5
    head = head.replace("const W = 1080, H = 1920,", "const PR = SPEC.pr || .5, SAMPLES = SPEC.samples ?? 2, SHADOW = SPEC.shadow || 2048;\nconst W = 1080, H = 1920,")
    head = head.replace("renderer.setPixelRatio(1);", "renderer.setPixelRatio(PR);")
    head = head.replace("new THREE.WebGLRenderTarget(W, H, { type: THREE.HalfFloatType, samples: 4 })", "new THREE.WebGLRenderTarget(W * PR, H * PR, { type: THREE.HalfFloatType, samples: SAMPLES })")
    head = head.replace("new THREE.WebGLRenderTarget(W / k, H / k,", "new THREE.WebGLRenderTarget(W * PR / k, H * PR / k,")
    head = head.replace("sunL.shadow.mapSize.set(3072, 3072)", "sunL.shadow.mapSize.set(SHADOW, SHADOW)")
    for needle in ["setPixelRatio(PR)", "samples: SAMPLES", "W * PR / k", "mapSize.set(SHADOW"]:
        assert needle in head, f"template changed upstream: {needle}"
    scene = (HERE / "kit/story_scene.js").read_text(encoding="utf-8")
    tail = "\nwindow.addEventListener('hf-seek', (e) => renderAt(e.detail.time));\nrenderAt(window.__hfThreeTime || 0);\n</script>\n</div>\n</body></html>\n"
    Path(out).write_text(head + "\n" + scene + tail, encoding="utf-8")
    return out
if __name__ == "__main__":
    print(build_template("/tmp/story_test.html"))
