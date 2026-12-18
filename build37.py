import pathlib, re
here = pathlib.Path(__file__).parent
prev = here.parent / "lesson-20261218-naiwa-lesson-36"
p = here / "naiwa-lesson-37.html"
# 每次从第36课源页面重建，保证可复现；只把整个头部等比例缩小一点
s = (prev / "naiwa-lesson-36.html").read_text(encoding="utf-8")

def rep(old, new, n=1):
    global s
    assert old in s, old[:200]
    s = s.replace(old, new, n)

# ---- 第37课头部截面：SECTIONS35 头部绕颈部中心等比例 x0.94 ----
# y<=0.46 身体逐字不动；0.46~0.82 平滑过渡（脖子渐进收细，
# 头身连接不断口）；0.82 以上整头宽/深/高同乘 0.94。
SECTIONS35 = [
  [-1.280, 0.030, 0.030, 0.030, -0.040], [-1.260, 0.240, 0.220, 0.250, -0.040],
  [-1.200, 0.440, 0.400, 0.460, -0.030], [-1.020, 0.740, 0.660, 0.740,  0.000],
  [-0.720, 0.940, 0.900, 0.820,  0.020], [-0.360, 0.980, 0.990, 0.800,  0.040],
  [ 0.000, 0.920, 0.940, 0.760,  0.040], [ 0.340, 0.800, 0.770, 0.700,  0.040],
  [ 0.460, 0.705, 0.645, 0.625,  0.055], [ 0.580, 0.575, 0.540, 0.560,  0.062],
  [ 0.660, 0.502, 0.500, 0.535,  0.078], [ 0.740, 0.468, 0.488, 0.525,  0.108],
  [ 0.820, 0.458, 0.495, 0.522,  0.148], [ 0.900, 0.442, 0.498, 0.512,  0.176],
  [ 0.980, 0.428, 0.488, 0.490,  0.192], [ 1.060, 0.408, 0.470, 0.464,  0.198],
  [ 1.140, 0.382, 0.446, 0.438,  0.198], [ 1.220, 0.346, 0.412, 0.406,  0.195],
  [ 1.300, 0.298, 0.366, 0.362,  0.190], [ 1.370, 0.238, 0.308, 0.306,  0.185],
  [ 1.415, 0.168, 0.238, 0.238,  0.181], [ 1.440, 0.095, 0.150, 0.152,  0.178],
  [ 1.455, 0.030, 0.045, 0.050,  0.177],
]
SCALE, PIVOT_Y, PIVOT_Z = 0.94, 0.70, 0.09

def blend_w(y):
    t = max(0.0, min(1.0, (y - 0.46) / 0.36))
    return t * t * (3 - 2 * t)

SECTIONS37 = []
for y, rx, front, back, cz in SECTIONS35:
    se = 1 - (1 - SCALE) * blend_w(y)
    SECTIONS37.append([round(PIVOT_Y + se * (y - PIVOT_Y), 4),
                       round(se * rx, 4), round(se * front, 4),
                       round(se * back, 4),
                       round(PIVOT_Z + se * (cz - PIVOT_Z), 4)])
assert SECTIONS37[:9] == SECTIONS35[:9]          # 身体逐字不动
assert all(SECTIONS37[i][0] < SECTIONS37[i + 1][0]
           for i in range(len(SECTIONS37) - 1))  # 高度严格递增

def fmt_sections(rows):
    return "\n".join(
        "  [%7.4f, %.4f, %.4f, %.4f, %6.4f]," % tuple(r)
        if i >= 9 else
        "  [%7.3f, %.3f, %.3f, %.3f, %6.3f]," % tuple(r)
        for i, r in enumerate(rows))

# ---- Blender 脚本同步：新截面 + 眼位随头（大小不变）+ 喙随头 ----
blender = (prev / "naiwa_blender.py").read_text(encoding="utf-8")
blender = blender.replace(
    "# 奶蛙建模第 36 课：眼距收窄、眼睛嵌入回调适中（Blender 脚本同步）",
    "# 奶蛙建模第 37 课：整个头部等比例缩小一点（Blender 脚本同步）", 1)
old_sec = blender.split("SECTIONS = [\n")[1].split("\n]\n")[0]
new_sec = "\n".join("    [%s]," % ", ".join(repr(v) for v in r)
                    for r in SECTIONS37)
blender = blender.replace(old_sec, new_sec, 1)
blender = blender.replace(
    "# ---- 与网页版同一套参数（第35课截面 / 第28课颜色 / 眼位）----",
    "# ---- 与网页版同一套参数（第37课截面 / 第28课颜色 / 眼位）----", 1)
blender = blender.replace(
    'EYE = {"x": 0.215, "y": 0.99, "iris_r": 0.128, "pupil_r": 0.076}',
    'EYE = {"x": 0.2021, "y": 0.9726, "iris_r": 0.128, "pupil_r": 0.076}', 1)
blender = blender.replace("    y = 0.86\n", "    y = 0.8363\n", 1)
(here / "naiwa_blender.py").write_text(blender, encoding="utf-8")

# ---- 页面标题/说明/按钮 ----
rep("<title>奶蛙建模第 36 课：眼距收窄、眼睛嵌入回调适中</title>",
    "<title>奶蛙建模第 37 课：整个头部等比例缩小一点</title>")
rep("<h1>奶蛙建模第 36 课：眼距收窄、眼睛嵌入回调适中</h1>",
    "<h1>奶蛙建模第 37 课：整个头部等比例缩小一点</h1>")
lines = s.split("\n")
for i, l in enumerate(lines):
    if l.startswith("<p>子俊张 2026-12-18 14:17"):
        lines[i] = ("<p>子俊张 2026-12-18 14:18 补充反馈：整个头部也稍微"
          "等比例缩小一点。基于第36课只改这一处：头部宽、深、高一起"
          "乘0.94（约小6%），头顶从1.455降到约1.410，脖子一带平滑"
          "过渡、身体逐字不动；眼睛大小不变、位置随头等比例走，"
          "第36课的眼距和嵌入保持；嘴随头等比例。点下面按钮可切回"
          "第36课的头对比。点身体仰头大笑，拖身体单侧拉伸，"
          "拖空白旋转，滚轮缩放。</p>")
s = "\n".join(lines)
rep('<button id="btnEye35"',
    '<button id="btnHead36" type="button">第36课的头（大一点）</button> '
    '<button id="btnHead37" type="button">新头（等比例小一点）</button> '
    '<button id="btnEye35"', 1)
rep('<button id="btnEye36" type="button">新眼睛（距近、嵌入适中）</button>',
    '<button id="btnEye36" type="button">第36课眼睛（距近、嵌入适中）</button>')

# ---- 嵌入的 Blender 脚本换成同步后的版本 ----
old_embedded = s.split('id="blender31src">\n')[1].split("</script>")[0]
assert "</script>" not in blender
s = s.replace(old_embedded, blender, 1)

# ---- HEAD37/SECTIONS37/EYE37/FACE37 + head37Metrics（纯函数）----
rep("""// ---- 第 34 课：顶高再低、头顶连接缓和（纯函数，测试真跑）----""",
"""// ---- 第 37 课头部（2026-12-18 14:18 补充反馈）----
// 子俊张：整个头部也稍微等比例缩小一点。基于第36课只改
// 这一处：头部绕颈部中心 (y0.70, z0.09) 等比例乘0.94，
// 宽/深/高同比例（约小6%），头顶1.455 -> 约1.410；
// y<=0.46 身体逐字不动，0.46~0.82 平滑过渡（脖子渐进
// 收细、头身连接不断口无折痕），0.82 以上整头同乘0.94。
// 眼睛大小不变（虹膜0.128/瞳孔0.076），眼心随头等比例
// (0.215,0.99) -> (0.2021,0.9726)，第36课嵌入深度不变
// （eyeSink0.038、瞳孔凸出约+0.006）；嘴随头等比例
// （位置和尺寸同乘0.94）。腹部/手臂/腿脚/颜色/材质/
// 相机/灯光全不动。
const HEAD37 = { scale: 0.94, pivotY: 0.70, pivotZ: 0.09,
                 blendLo: 0.46, blendHi: 0.82 };
const SECTIONS37 = [
""" + fmt_sections(SECTIONS37) + """
];
const EYE37 = { x: 0.2021, y: 0.9726 };
const FACE37 = {
  eyeR: 0.128, pupilR: 0.076, rimR: 0.130, eyeYaw: 0.60,
  beakY: 0.8363, beakBaseW: 0.0395, beakBaseH: 0.0169,
  beakProtrude: 0.0113, mouthHalfW: 0.1269,
  eyeSink: 0.038, irisDepth: 0.024, pupilDepth: 0.022, pupilZ: 0.022,
  rimDepth: 0.018, rimZ: -0.008,
  sparkR: 0.018, sparkX: 0.040, sparkY: 0.050, sparkZ: 0.042,
  mouthLineR: 0.0039, beakTipRx: 0.0094, beakTipRy: 0.0056,
  beakTaperX: 0.90, beakTaperY: 0.95, beakRise: 0.0075, beakDrop: 0.0056,
  mouthDrop: 0.0226, mouthBaseLift: 0.0038, mouthLift: 0.0075,
};
// 第 37 课体检：等比例量、身体逐字不动、眼睛大小/嵌入不变、
// 嘴随头、轮廓转角仍小（过渡无折痕）
function head37Metrics() {
  const maxTurn = (S, pick) => {
    const pts = [];
    for (let y = 0.40; y <= S[S.length - 1][0] - 0.04; y += 0.002)
      pts.push([pick(sectionAt(y, S)), y]);
    let worst = 0;
    for (let i = 1; i + 1 < pts.length; i++) {
      const a = Math.atan2(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]);
      const b = Math.atan2(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]);
      worst = Math.max(worst, Math.abs(b - a) * 180 / Math.PI);
    }
    return worst;
  };
  let lowerSame = true;
  for (let i = 0; i < 9; i++)
    if (JSON.stringify(SECTIONS37[i]) !== JSON.stringify(SECTIONS35[i]))
      lowerSame = false;
  const eyeRow36 = sectionAt(EYE36.y, SECTIONS35);
  const eyeRow37 = sectionAt(EYE37.y, SECTIONS37);
  return {
    scale: HEAD37.scale, lowerSame,
    top36: SECTIONS35[SECTIONS35.length - 1][0],
    top37: SECTIONS37[SECTIONS37.length - 1][0],
    headWRatio: eyeRow37[1] / eyeRow36[1],
    headDepthRatio: (eyeRow37[2] + eyeRow37[3]) / (eyeRow36[2] + eyeRow36[3]),
    neckWRatio: sectionAt(0.7379, SECTIONS37)[1] / sectionAt(0.74, SECTIONS35)[1],
    eyeX36: EYE36.x, eyeX37: EYE37.x, eyeY37: EYE37.y,
    spacing37: 2 * EYE37.x,
    eyeR37: FACE37.eyeR, pupilR37: FACE37.pupilR,
    pupilProtrude37: FACE37.pupilZ + FACE37.pupilDepth - FACE37.eyeSink,
    beakY37: FACE37.beakY, mouthHalfWRatio: FACE37.mouthHalfW / FACE36.mouthHalfW,
    turnRx37: maxTurn(SECTIONS37, (r) => r[1]),
    turnFront37: maxTurn(SECTIONS37, (r) => r[4] + r[2]),
    turnBack37: maxTurn(SECTIONS37, (r) => r[4] - r[3]),
    surfaceZ37: surfaceZ(EYE37.y, EYE37.x, SECTIONS37),
  };
}
// ---- 第 34 课：顶高再低、头顶连接缓和（纯函数，测试真跑）----""")

# ---- 第37课身体（默认显示，第36课身体保留作对比）----
rep("""const body = new THREE.Mesh(loftGeometry(), MAT.body);""",
"""const body = new THREE.Mesh(loftGeometry(), MAT.body);
body.visible = false; // 默认显示第37课小头身体，第36课留作对比
// 第37课身体：头部等比例小一点（SECTIONS37），身体以下与
// 第36课逐字相同，法线仍是解析法线 surfaceNormal35。
const body37 = new THREE.Mesh(loftGeometry(SECTIONS37), MAT.body);
frog.add(body37);""")

# ---- 第37课眼睛+嘴（默认显示，36组隐藏作对比）----
rep("""for (const e of eyes35) e.visible = false; // 默认显示第36课眼睛""",
"""for (const e of eyes35) e.visible = false; // 默认显示第36课眼睛
// 第37课眼睛：大小/嵌入与第36课相同，眼心随头等比例走。
const eyes37 = [], rims37 = [];
for (const side of [-1, 1]) {
  const eye = new THREE.Group();
  eye.position.set(EYE37.x * side, EYE37.y,
    surfaceZ(EYE37.y, EYE37.x, SECTIONS37) - FACE37.eyeSink);
  eye.rotation.y = side * FACE37.eyeYaw;
  eye.userData.side = side;
  const rim37 = new THREE.Mesh(rim35Geometry(), rim27Mat);
  rims37.push(rim37);
  const iris = ball(MAT.green, FACE37.eyeR, FACE37.eyeR, FACE37.irisDepth);
  const pupil = ball(MAT.black, FACE37.pupilR, FACE37.pupilR, FACE37.pupilDepth);
  pupil.position.z = FACE37.pupilZ;
  const spark = ball(MAT.white, FACE37.sparkR, FACE37.sparkR, 0.013);
  spark.position.set(FACE37.sparkX, FACE37.sparkY, FACE37.sparkZ);
  eye.add(rim37, iris, pupil, spark);
  frog.add(eye);
  eyes37.push(eye);
}
for (const e of eyes36) e.visible = false; // 默认显示第37课眼睛""")
rep("""frog.add(beak35);
beak.visible = false; // 默认显示第35课嘴，旧的留作对比""",
"""frog.add(beak35);
beak35.visible = false; // 默认显示第37课嘴，第35/36课留作对比
// 第37课嘴：随头等比例（位置/尺寸同乘0.94），仍是水平细缝。
const beak37 = new THREE.Group();
beak37.position.set(0, FACE37.beakY, 0);
beak37.add(new THREE.Mesh(beakGeometry(FACE37, SECTIONS37), MAT.beak));
beak37.add(new THREE.Mesh(
  sweepGeometry((t) => {
    const [x, y, z] = mouthLinePoint35(t * 2 - 1, FACE37, SECTIONS37);
    return [x, y - FACE37.beakY, z];
  }, (t) => mouthRadius35(t * 2 - 1, FACE37), 64, 10), MAT.mouthLine));
frog.add(beak37);
beak.visible = false; // 默认显示第37课嘴，旧的留作对比""")

# 大笑眯眼/收嘴带上37组
rep("for (const eye of [...eyes, ...eyes35, ...eyes36, ...oldEyes, ...eyes23]) eye.scale.y",
    "for (const eye of [...eyes, ...eyes35, ...eyes36, ...eyes37, ...oldEyes, ...eyes23]) eye.scale.y")
rep("  beak35.scale.y = Math.max(0.02, 1 - pose.mouth);",
    "  beak35.scale.y = Math.max(0.02, 1 - pose.mouth);\n"
    "  beak37.scale.y = Math.max(0.02, 1 - pose.mouth);")

# ---- 旧对比开关别把37组叠在一起 ----
for fn in ["applyHead24", "applyHead32", "applyHead33", "applyHead34"]:
    rep(f"""function {fn}(isNew) {{
  for (const e of eyes36) e.visible = false;""",
        f"""function {fn}(isNew) {{
  for (const e of eyes36) e.visible = false;
  body37.visible = false;
  for (const e of eyes37) e.visible = false;
  beak37.visible = false;""")
rep("""function applyHead35(isNew) {
  for (const e of eyes36) e.visible = false;""",
"""function applyHead35(isNew) {
  for (const e of eyes36) e.visible = false;
  body37.visible = false;
  for (const e of eyes37) e.visible = false;
  beak37.visible = false;""")
rep("""function applyEye36(isNew) {
  body.visible = true;""",
"""function applyEye36(isNew) {
  body37.visible = false;
  for (const e of eyes37) e.visible = false;
  beak37.visible = false;
  body.visible = true;""")

# ---- 对比开关：第36课的头 / 第37课新头（整头一起换）----
rep("""document.getElementById('btnEye35').addEventListener('click', () => applyEye36(false));
document.getElementById('btnEye36').addEventListener('click', () => applyEye36(true));""",
"""document.getElementById('btnEye35').addEventListener('click', () => applyEye36(false));
document.getElementById('btnEye36').addEventListener('click', () => applyEye36(true));

// 对比开关（第 37 课）：第36课的头（大一点）/ 新头（等比例
// 小一点）。整头一起换：身体截面（y<=0.46 相同）+ 眼组 +
// 喙/嘴线；腹部、手臂、腿脚、材质、姿势不动。
function applyHead37(isNew) {
  body37.visible = isNew;
  body.visible = !isNew;
  body34.visible = false;
  body33.visible = false;
  body32.visible = false;
  body31.visible = false;
  body23.visible = false;
  body21.visible = false;
  for (const e of eyes37) e.visible = isNew;
  for (const e of eyes36) e.visible = !isNew;
  for (const e of eyes35) e.visible = false;
  for (const e of eyes) e.visible = false;
  for (const e of eyes23) e.visible = false;
  beak37.visible = isNew;
  beak35.visible = !isNew;
  beak.visible = false;
  beak23.visible = false;
}
document.getElementById('btnHead36').addEventListener('click', () => applyHead37(false));
document.getElementById('btnHead37').addEventListener('click', () => applyHead37(true));""")

# applyBody28 重建眼眶几何时带上37眼眶
rep("  for (const r of rims36) swap(r, rim35Geometry());",
    "  for (const r of rims36) swap(r, rim35Geometry());\n"
    "  for (const r of rims37) swap(r, rim35Geometry());")

p.write_text(s, encoding="utf-8")
print("source built", len(s))

three = (here.parent / "lesson-20261217-naiwa-lesson-12"
         / "three.module.js").read_text(encoding="utf-8")
three = three.replace("\nexport {", "\nconst THREE = {", 1)
assert "export {" not in three
single = s.replace(
    "import * as THREE from './three.module.js'; // 同仓库本地库，微信里不依赖外网CDN",
    "// three.js r160 内嵌（单文件版，零外网依赖，微信里能打开）\n" + three, 1)
assert "./three.module.js" not in single and "importmap" not in single
assert not re.search(r'src="https?://', single)
(here / "naiwa-3d-37.html").write_text(single, encoding="utf-8")
print("single built", len(single))
