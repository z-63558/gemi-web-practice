import pathlib, re, shutil
here = pathlib.Path(__file__).parent
prev = here.parent / "lesson-20261223-naiwa-lesson-67"
# 第68版：67自查仍差：躯干太胖圆、肚皮占七成偏低、
# 手大、腿短粗、脚大厚三趾不清、帽檐压眼、嘴淡、
# 颜色偏芥末。加大修正幅度。
s = (prev / "naiwa-lesson-67.html").read_text(encoding="utf-8")
shutil.copyfile(prev / "naiwa_blender.py", here / "naiwa_blender.py")

repls = [
    ("  [ -1.020, 0.700, 0.630, 0.700,  0.000],\n  [ -0.720, 0.880, 0.860, 0.780,  0.020],\n  [ -0.360, 0.920, 0.950, 0.760,  0.040],\n  [  0.000, 0.865, 0.900, 0.725,  0.040],\n  [  0.340, 0.765, 0.740, 0.670,  0.040],",
     "  [ -1.020, 0.650, 0.600, 0.660,  0.000],\n  [ -0.720, 0.815, 0.820, 0.740,  0.020],\n  [ -0.360, 0.855, 0.905, 0.725,  0.040],\n  [  0.000, 0.805, 0.860, 0.695,  0.040],\n  [  0.340, 0.720, 0.710, 0.645,  0.040],"),
    ("const BELLY = { cy: -0.30, a: 0.63, b: 0.72, maxLift: 0.028,",
     "const BELLY = { cy: -0.26, a: 0.60, b: 0.76, maxLift: 0.028,"),
    ("const HAND22 = { rx: 0.135, ry: 0.14, rz: 0.075 };",
     "const HAND22 = { rx: 0.115, ry: 0.12, rz: 0.068 };"),
    ("const BODY28 = 0xf5c542; // 第66版按视频：明亮金黄",
     "const BODY28 = 0xf7cd55; // 第68版按视频：明亮奶黄"),
    # 腿更细更长
    ("  [-1.08, 0.35, 0.02, 0.250, 0.230],",
     "  [-1.08, 0.35, 0.02, 0.215, 0.200],"),
    ("  [-1.26, 0.38, 0.04, 0.188, 0.180],  // 大腿渐细",
     "  [-1.26, 0.38, 0.04, 0.162, 0.156],  // 大腿渐细"),
    ("  [-1.48, 0.405, 0.06, 0.136, 0.132],",
     "  [-1.52, 0.405, 0.06, 0.118, 0.114],"),
    ("  [-1.64, 0.42, 0.08, 0.110, 0.110],  // 脚踝收窄\n  [-1.78, 0.42, 0.10, 0.098, 0.105],\n  [-1.88, 0.42, 0.11, 0.090, 0.100],  // 末端埋进脚掌里",
     "  [-1.70, 0.42, 0.08, 0.096, 0.096],  // 脚踝收窄\n  [-1.86, 0.42, 0.10, 0.086, 0.092],\n  [-1.97, 0.42, 0.11, 0.080, 0.088],  // 末端埋进脚掌里"),
    # 脚更扁更窄、趾沟更深
    ("const FOOT26 = { cx: 0.42, heelZ: -0.13, bottomY: -1.94, maxHalfW: 0.30,",
     "const FOOT26 = { cx: 0.42, heelZ: -0.13, bottomY: -2.03, maxHalfW: 0.27,"),
    ("  cornerCut: 0.07, domeBase: 0.60, grooveY: 0.060, toeBumpY: 0.018,",
     "  cornerCut: 0.07, domeBase: 0.60, grooveY: 0.095, toeBumpY: 0.018,"),
    ("  instep26: true, ankleV: 0.24, heelThick: 0.16, ankleThick: 0.25,\n  toeThick: 0.155, toeRoll: 0.048, toeRollStart: 0.76,",
     "  instep26: true, ankleV: 0.24, heelThick: 0.13, ankleThick: 0.21,\n  toeThick: 0.125, toeRoll: 0.048, toeRollStart: 0.76,"),
    # 帽檐抬高不压眼、嘴更明显
    ("hat55.position.set(-0.02, 1.175, 0.180);",
     "hat55.position.set(-0.02, 1.205, 0.180);"),
    ("  eyeYaw: 0.74, mouthLineR: 0.0062, mouthHalfW: 0.145,",
     "  eyeYaw: 0.74, mouthLineR: 0.0078, mouthHalfW: 0.155,"),
]
for old, new in repls:
    assert s.count(old) == 1, old
    s = s.replace(old, new, 1)

(here / "naiwa-lesson-68.html").write_text(s, encoding="utf-8")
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
(here / "naiwa-3d-68.html").write_text(single, encoding="utf-8")
print("single built", len(single))
