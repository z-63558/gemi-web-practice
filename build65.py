import pathlib, re, shutil
here = pathlib.Path(__file__).parent
prev = here.parent / "lesson-20261222-naiwa-lesson-63"
# 第65版：用户2026-12-22 23:52：拖拽感改回原样（基于
# 63版整体单侧拉伸，不用64局部变形）、圣诞帽颜色稍红
# 一点、整体建模以他发的视频为标准优化（细节笔记
# video-model-notes.md）。帽子保留64版的长尖/毛球优化。
s = (prev / "naiwa-lesson-63.html").read_text(encoding="utf-8")
shutil.copyfile(prev / "naiwa_blender.py", here / "naiwa_blender.py")

repls = [
    # 帽子更红 + 64版帽尖/毛球优化
    ("const redTex63 = fabricTex63('#d92323', '#8f0f18', 7000, 3);",
     "const redTex63 = fabricTex63('#e01118', '#9c0a12', 7000, 3);"),
    ("new THREE.Vector3(0.59, 0.03, 0),\n    new THREE.Vector3(0.60, -0.13, 0),",
     "new THREE.Vector3(0.60, 0.01, 0),\n    new THREE.Vector3(0.62, -0.17, 0),"),
    ("pom63.position.set(0.615, -0.235, 0);",
     "pom63.position.set(0.645, -0.285, 0);"),
    # 视频标准：肚皮大圆椭圆、边缘界限更清楚
    ("const BELLY = { cy: -0.34, a: 0.56, b: 0.66, maxLift: 0.028,\n                edgeLift: 0.003, blendStart: 0.78 };",
     "const BELLY = { cy: -0.30, a: 0.62, b: 0.72, maxLift: 0.028,\n                edgeLift: 0.003, blendStart: 0.86 };"),
    # 视频标准：金黄更饱和、肚皮浅奶油、手脚深棕、虹膜更绿
    ("const BODY28 = 0xdfa83f; // 第28课身体黄：更沉的金黄",
     "const BODY28 = 0xf0b93e; // 第65版按视频：饱和金黄"),
    ("const PALETTE = { body: BODY28, belly: 0xf0dbab, brown: 0x6e5626,\n  beak: 0xe6ac45, iris: 0x8aa583, rim: 0x687550, mouthLine: 0x7a5a2c };",
     "const PALETTE = { body: BODY28, belly: 0xf6e7c3, brown: 0x5d4420,\n  beak: 0xe6ac45, iris: 0x7fae6d, rim: 0x5f7a4a, mouthLine: 0x7a5a2c };"),
    # 视频标准：腿直渐细（下段收细）
    ("  [-1.42, 0.405, 0.06, 0.160, 0.155],",
     "  [-1.42, 0.405, 0.06, 0.148, 0.144],"),
    ("  [-1.56, 0.42, 0.08, 0.120, 0.120],  // 脚踝收窄",
     "  [-1.56, 0.42, 0.08, 0.110, 0.110],  // 脚踝收窄"),
]
for old, new in repls:
    assert s.count(old) == 1, old
    s = s.replace(old, new, 1)

(here / "naiwa-lesson-65.html").write_text(s, encoding="utf-8")
print("source built", len(s))

three = (here.parent / "lesson-20261217-naiwa-lesson-12"
         / "three.module.js").read_text(encoding="utf-8")
three = three.replace("\nexport {", "\nconst THREE = {", 1)
assert "export {" not in three
single = s.replace(
    "import * as THREE from './three.module.js'; // 同仓库本地库，微信里不依赖外网CDN",
    "// three.js r160 内嵌（单文件版，零外网依赖，微信里能打开）\n" + three, 1)
assert "./three.module.js" not in single and "importmap" not in single
assert not re.search(r'<script[^>]+src="https?://', single)
(here / "naiwa-3d-65.html").write_text(single, encoding="utf-8")
print("single built", len(single))
