import pathlib, re, shutil
here = pathlib.Path(__file__).parent
prev = here.parent / "lesson-20261223-naiwa-lesson-69"
# 第70版：用户01:10指出：腿太细、胳肢窝鼓包、手肘无
# 过渡、背太平屁股背连接要圆润、嘴轻微噘起、白色
# 肚皮穿模。逐项改。
s = (prev / "naiwa-lesson-69.html").read_text(encoding="utf-8")
shutil.copyfile(prev / "naiwa_blender.py", here / "naiwa_blender.py")

repls = [
    # 腿加粗（太细了）
    ("  [-1.08, 0.35, 0.02, 0.215, 0.200],",
     "  [-1.08, 0.35, 0.02, 0.245, 0.228],"),
    ("  [-1.26, 0.38, 0.04, 0.162, 0.156],  // 大腿渐细",
     "  [-1.26, 0.38, 0.04, 0.190, 0.182],  // 大腿渐细"),
    ("  [-1.52, 0.405, 0.06, 0.118, 0.114],",
     "  [-1.52, 0.405, 0.06, 0.140, 0.135],"),
    ("  [-1.70, 0.42, 0.08, 0.096, 0.096],  // 脚踝收窄",
     "  [-1.70, 0.42, 0.08, 0.112, 0.112],  // 脚踝收窄"),
    # 胳肢窝鼓包：身体收窄后手臂点没跟进来，肩/上臂/肘
    # 全部内收贴身，半径收细平滑（手肘过渡）
    ("""    [0.55 * side,  0.34, 0.10],  // 肩根埋进身体，连接无接缝
    [0.74 * side,  0.22, 0.26],  // 肩头从身体侧面长出
    [0.84 * side, -0.02, 0.44],  // 上臂贴身体侧面向下
    [0.82 * side, -0.26, 0.68],  // 肘在腹部侧面，开始前弯
    [0.70 * side, -0.34, 0.90],  // 前臂向前、向内绕腹""",
     """    [0.48 * side,  0.34, 0.10],  // 肩根埋进身体，连接无接缝
    [0.64 * side,  0.22, 0.24],  // 肩头贴身体侧面（不鼓包）
    [0.72 * side, -0.02, 0.40],  // 上臂贴身体侧面向下
    [0.71 * side, -0.18, 0.58],  // 肘部圆润过渡
    [0.66 * side, -0.30, 0.78],  // 前臂向前、向内绕腹
    [0.60 * side, -0.35, 0.92],  // 腕部顺滑进掌"""),
    ("""function armRadius(t) {
  return profileLerp(
    [[0, 0.22], [0.30, 0.185], [0.55, 0.145], [0.714, 0.118],
     [0.857, 0.098], [1, 0.072]], Math.min(1, Math.max(0, t)));
}""",
     """function armRadius(t) {
  return profileLerp(
    [[0, 0.19], [0.25, 0.165], [0.45, 0.14], [0.62, 0.12],
     [0.78, 0.10], [0.90, 0.085], [1, 0.068]],
    Math.min(1, Math.max(0, t)));
}"""),
    # 背部太平：下半身背面加深，屁股和背圆润连接
    ("  [ -1.020, 0.650, 0.600, 0.660,  0.000],\n  [ -0.720, 0.775, 0.790, 0.715,  0.020],\n  [ -0.360, 0.815, 0.870, 0.700,  0.040],\n  [  0.000, 0.770, 0.830, 0.670,  0.040],",
     "  [ -1.020, 0.650, 0.600, 0.740,  0.000],\n  [ -0.720, 0.775, 0.790, 0.800,  0.020],\n  [ -0.360, 0.815, 0.870, 0.780,  0.040],\n  [  0.000, 0.770, 0.830, 0.730,  0.040],"),
    # 嘴轻微噘起
    ("  eyeYaw: 0.62, mouthLineR: 0.0078, mouthHalfW: 0.155,",
     "  eyeYaw: 0.62, mouthLineR: 0.0078, mouthHalfW: 0.155,\n  beakProtrude: 0.032, beakBaseH: 0.026, beakBaseW: 0.05,"),
    # 白色肚皮穿模：收窄一点、整体抬离身体表面
    ("const BELLY = { cy: -0.24, a: 0.64, b: 0.78, maxLift: 0.028,\n                edgeLift: 0.003, blendStart: 0.96 };",
     "const BELLY = { cy: -0.24, a: 0.60, b: 0.76, maxLift: 0.052,\n                edgeLift: 0.014, blendStart: 0.96 };"),
]
for old, new in repls:
    assert s.count(old) == 1, old
    s = s.replace(old, new, 1)

(here / "naiwa-lesson-70.html").write_text(s, encoding="utf-8")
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
(here / "naiwa-3d-70.html").write_text(single, encoding="utf-8")
print("single built", len(single))
