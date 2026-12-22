import pathlib, re, shutil
here = pathlib.Path(__file__).parent
prev = here.parent / "lesson-20261223-naiwa-lesson-66"
# 第67版：用户要求自己对照原视频找差距、全部做好再给。
# 差距清单：躯干太胖圆、手太大、腿短、肚皮边缘、
# 眼睛偏正面、嘴太弱、脚厚。
# 改：下半身收窄、肚皮相对更满边缘更清、手缩小、
# 腿拉长、脚底下移、眼睛外移朝侧、嘴线加粗加宽。
s = (prev / "naiwa-lesson-66.html").read_text(encoding="utf-8")
shutil.copyfile(prev / "naiwa_blender.py", here / "naiwa_blender.py")

repls = [
    # 躯干下半收窄（视频梨形没那么胖圆）
    ("  [ -1.020, 0.740, 0.660, 0.740,  0.000],\n  [ -0.720, 0.940, 0.900, 0.820,  0.020],\n  [ -0.360, 0.980, 0.990, 0.800,  0.040],\n  [  0.000, 0.920, 0.940, 0.760,  0.040],\n  [  0.340, 0.800, 0.770, 0.700,  0.040],",
     "  [ -1.020, 0.700, 0.630, 0.700,  0.000],\n  [ -0.720, 0.880, 0.860, 0.780,  0.020],\n  [ -0.360, 0.920, 0.950, 0.760,  0.040],\n  [  0.000, 0.865, 0.900, 0.725,  0.040],\n  [  0.340, 0.765, 0.740, 0.670,  0.040],"),
    ("const BELLY = { cy: -0.30, a: 0.66, b: 0.72, maxLift: 0.028,\n                edgeLift: 0.003, blendStart: 0.94 };",
     "const BELLY = { cy: -0.30, a: 0.63, b: 0.72, maxLift: 0.028,\n                edgeLift: 0.003, blendStart: 0.96 };"),
    # 手缩小
    ("const HAND22 = { rx: 0.16, ry: 0.165, rz: 0.085 };",
     "const HAND22 = { rx: 0.135, ry: 0.14, rz: 0.075 };"),
    # 腿拉长：下段下移，脚底下移
    ("  [-1.42, 0.405, 0.06, 0.136, 0.132],\n  [-1.56, 0.42, 0.08, 0.110, 0.110],  // 脚踝收窄\n  [-1.68, 0.42, 0.10, 0.098, 0.105],\n  [-1.76, 0.42, 0.11, 0.090, 0.100],  // 末端埋进脚掌里",
     "  [-1.48, 0.405, 0.06, 0.136, 0.132],\n  [-1.64, 0.42, 0.08, 0.110, 0.110],  // 脚踝收窄\n  [-1.78, 0.42, 0.10, 0.098, 0.105],\n  [-1.88, 0.42, 0.11, 0.090, 0.100],  // 末端埋进脚掌里"),
    ("const FOOT26 = { cx: 0.42, heelZ: -0.13, bottomY: -1.82, maxHalfW: 0.315,",
     "const FOOT26 = { cx: 0.42, heelZ: -0.13, bottomY: -1.94, maxHalfW: 0.30,"),
    # 眼睛外移朝侧、嘴更明显
    ("const EYE40 = EYE39;",
     "const EYE40 = { x: 0.228, y: 0.99 };"),
    ("const FACE40 = { ...FACE39, eyeR: 0.096, pupilR: 0.056, rimR: 0.098,\n  eyeSink: 0.004, sparkR: 0.014, sparkX: 0.033, sparkY: 0.041 };",
     "const FACE40 = { ...FACE39, eyeR: 0.096, pupilR: 0.056, rimR: 0.098,\n  eyeYaw: 0.74, mouthLineR: 0.0062, mouthHalfW: 0.145,\n  eyeSink: 0.004, sparkR: 0.014, sparkX: 0.033, sparkY: 0.041 };"),
]
for old, new in repls:
    assert s.count(old) == 1, old
    s = s.replace(old, new, 1)

(here / "naiwa-lesson-67.html").write_text(s, encoding="utf-8")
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
(here / "naiwa-3d-67.html").write_text(single, encoding="utf-8")
print("single built", len(single))
