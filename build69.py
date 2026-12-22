import pathlib, re, shutil
here = pathlib.Path(__file__).parent
prev = here.parent / "lesson-20261223-naiwa-lesson-68"
# 第69版：68自查剩余：躯干胖、肚皮未占满、手脚大、
# 眼太靠侧帽檐压眼、颜色暗、腿棕渐变像袜子。
s = (prev / "naiwa-lesson-68.html").read_text(encoding="utf-8")
shutil.copyfile(prev / "naiwa_blender.py", here / "naiwa_blender.py")

repls = [
    ("  [ -0.720, 0.815, 0.820, 0.740,  0.020],\n  [ -0.360, 0.855, 0.905, 0.725,  0.040],\n  [  0.000, 0.805, 0.860, 0.695,  0.040],",
     "  [ -0.720, 0.775, 0.790, 0.715,  0.020],\n  [ -0.360, 0.815, 0.870, 0.700,  0.040],\n  [  0.000, 0.770, 0.830, 0.670,  0.040],"),
    ("const BELLY = { cy: -0.26, a: 0.60, b: 0.76, maxLift: 0.028,",
     "const BELLY = { cy: -0.24, a: 0.64, b: 0.78, maxLift: 0.028,"),
    ("const HAND22 = { rx: 0.115, ry: 0.12, rz: 0.068 };",
     "const HAND22 = { rx: 0.10, ry: 0.105, rz: 0.062 };"),
    ("const BODY28 = 0xf7cd55; // 第68版按视频：明亮奶黄",
     "const BODY28 = 0xf9d976; // 第69版按视频：明亮奶黄"),
    ("const EYE40 = { x: 0.228, y: 0.99 };",
     "const EYE40 = { x: 0.212, y: 1.0 };"),
    ("  eyeYaw: 0.74, mouthLineR: 0.0078, mouthHalfW: 0.155,",
     "  eyeYaw: 0.62, mouthLineR: 0.0078, mouthHalfW: 0.155,"),
    ("hat55.scale.setScalar(0.90);",
     "hat55.scale.setScalar(0.85);"),
    ("hat55.position.set(-0.02, 1.205, 0.180);",
     "hat55.position.set(-0.02, 1.225, 0.180);"),
    ("const FOOT26 = { cx: 0.42, heelZ: -0.13, bottomY: -2.03, maxHalfW: 0.27,\n  centerZ: 0.27, frontBase: 0.569, toeBumpZ: 0.101, toeSigma: 0.205,",
     "const FOOT26 = { cx: 0.42, heelZ: -0.13, bottomY: -2.03, maxHalfW: 0.25,\n  centerZ: 0.27, frontBase: 0.52, toeBumpZ: 0.101, toeSigma: 0.205,"),
    ("  const t = smooth01((-1.32 - y) / 0.30); // -1.32 开始变、-1.62 全棕",
     "  const t = smooth01((-1.62 - y) / 0.26); // 脚踝附近才变棕"),
]
for old, new in repls:
    assert s.count(old) == 1, old
    s = s.replace(old, new, 1)

(here / "naiwa-lesson-69.html").write_text(s, encoding="utf-8")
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
(here / "naiwa-3d-69.html").write_text(single, encoding="utf-8")
print("single built", len(single))
