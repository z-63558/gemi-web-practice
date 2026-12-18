import pathlib, re
here = pathlib.Path(__file__).parent
prev = here.parent / "lesson-20261218-naiwa-lesson-35"
p = here / "naiwa-lesson-36.html"
# 每次从第35课源页面重建，保证可复现；只改眼距+嵌入深度
s = (prev / "naiwa-lesson-35.html").read_text(encoding="utf-8")

def rep(old, new, n=1):
    global s
    assert old in s, old[:200]
    s = s.replace(old, new, n)

# ---- Blender 脚本同步：眼位内移 + 眼组外移（大小不变）----
blender = (prev / "naiwa_blender.py").read_text(encoding="utf-8")
blender = blender.replace(
    "# 奶蛙建模第 35 课：头部几何修正——蛋形圆弧、眼睛嵌入、嘴细缝、消横向环带（Blender 脚本同步）",
    "# 奶蛙建模第 36 课：眼距收窄、眼睛嵌入回调适中（Blender 脚本同步）", 1)
blender = blender.replace(
    'EYE = {"x": 0.255, "y": 0.99, "iris_r": 0.128, "pupil_r": 0.076}',
    'EYE = {"x": 0.215, "y": 0.99, "iris_r": 0.128, "pupil_r": 0.076}', 1)
# 眼组整体外移 0.007（与网页版 eyeSink 0.045->0.038 同量）
blender = blender.replace(
    '    iris = ellipsoid_mesh((x, y, z - 0.014),\n'
    '                          (EYE["iris_r"], EYE["iris_r"], 0.038))\n'
    '    pupil = ellipsoid_mesh((x, y, z + 0.012),\n'
    '                           (EYE["pupil_r"], EYE["pupil_r"], 0.022))',
    '    iris = ellipsoid_mesh((x, y, z - 0.007),\n'
    '                          (EYE["iris_r"], EYE["iris_r"], 0.038))\n'
    '    pupil = ellipsoid_mesh((x, y, z + 0.019),\n'
    '                           (EYE["pupil_r"], EYE["pupil_r"], 0.022))', 1)
(here / "naiwa_blender.py").write_text(blender, encoding="utf-8")

# ---- 页面标题/说明/按钮 ----
rep("<title>奶蛙建模第 35 课：头部几何修正（蛋形圆弧、眼睛嵌入、嘴细缝、消横向环带）</title>",
    "<title>奶蛙建模第 36 课：眼距收窄、眼睛嵌入回调适中</title>")
rep("<h1>奶蛙建模第 35 课：头部几何修正（蛋形圆弧、眼睛嵌入、嘴细缝、消横向环带）</h1>",
    "<h1>奶蛙建模第 36 课：眼距收窄、眼睛嵌入回调适中</h1>")
lines = s.split("\n")
for i, l in enumerate(lines):
    if l.startswith("<p>子俊张 2026-12-18 08:32"):
        lines[i] = ("<p>子俊张 2026-12-18 14:17 第35版验收反馈：眼距太宽、"
          "眼睛嵌入太深。基于第35课只改这两处，眼睛大小不变，头形、嘴、"
          "身体、腹部、手臂、腿脚、颜色、材质、相机全不动。改法：眼心"
          "从左右各0.255内移到各0.215，两眼中心距0.51收到0.43；眼组"
          "整体外移0.007，瞳孔前面凸出从约-0.001（与脸齐平、埋太深）"
          "回调到约+0.006，介于第35课和第34课（约+0.011）之间，嵌入"
          "适中不外挂。点下面按钮可切回第35课的眼睛对比。"
          "点身体仰头大笑，拖身体单侧拉伸，拖空白旋转，滚轮缩放。</p>")
s = "\n".join(lines)
rep('<button id="btnHead34v"',
    '<button id="btnEye35" type="button">第35课的眼睛（距宽、埋深）</button> '
    '<button id="btnEye36" type="button">新眼睛（距近、嵌入适中）</button> '
    '<button id="btnHead34v"', 1)
rep('<button id="btnHead35" type="button">新头（蛋形圆弧、消环带）</button>',
    '<button id="btnHead35" type="button">第35课新头（蛋形圆弧、消环带）</button>')

# ---- 嵌入的 Blender 脚本换成同步后的版本 ----
old_embedded = s.split('id="blender31src">\n')[1].split("</script>")[0]
assert "</script>" not in blender
s = s.replace(old_embedded, blender, 1)

# ---- EYE36/FACE36 + eye36Metrics（纯函数，测试真跑）----
rep("""// ---- 第 34 课：顶高再低、头顶连接缓和（纯函数，测试真跑）----""",
"""// ---- 第 36 课眼睛（2026-12-18 14:17 第35版验收反馈）----
// 子俊张：眼距太宽了、眼睛嵌入太深了。只改这两处，眼睛
// 大小不变（虹膜0.128/瞳孔0.076），头形/嘴/身体全不动。
// 眼距：眼心 x 0.255 -> 0.215，两眼中心距 0.51 -> 0.43，
// 两眼内缘间距约0.254 -> 约0.174；眼高/朝向不变，z 仍按
// 新 x 处的脸面 surfaceZ 贴放（内移后脸面更靠前，自动跟上）。
// 嵌入：eyeSink 0.045 -> 0.038，眼组整体外移0.007，瞳孔
// 前面凸出约-0.001 -> 约+0.006，介于第35课（齐平埋深）和
// 第34课（约+0.011）之间，轻微立体、嵌入适中、不外挂；
// 虹膜/瞳孔深度、眼眶、绿圈与第35课逐字相同。
const EYE36 = { x: 0.215, y: 0.99 };
const FACE36 = {
  eyeR: 0.128, pupilR: 0.076, rimR: 0.130, eyeYaw: 0.60,
  beakY: 0.845, beakBaseW: 0.042, beakBaseH: 0.018,
  beakProtrude: 0.012, mouthHalfW: 0.135,
  eyeSink: 0.038, irisDepth: 0.024, pupilDepth: 0.022, pupilZ: 0.022,
  rimDepth: 0.018, rimZ: -0.008,
  sparkR: 0.018, sparkX: 0.040, sparkY: 0.050, sparkZ: 0.042,
  mouthLineR: 0.0042, beakTipRx: 0.010, beakTipRy: 0.006,
  beakTaperX: 0.90, beakTaperY: 0.95, beakRise: 0.008, beakDrop: 0.006,
  mouthDrop: 0.024, mouthBaseLift: 0.004, mouthLift: 0.008,
};
// 第 36 课体检：眼距/内缘间距、凸出回调量、大小朝向不变、
// 头部截面仍是第35课（只改眼睛）
function eye36Metrics() {
  return {
    eyeX35: EYE.x, eyeX36: EYE36.x, eyeY36: EYE36.y,
    spacing35: 2 * EYE.x, spacing36: 2 * EYE36.x,
    innerGap35: 2 * (EYE.x - FACE35.eyeR),
    innerGap36: 2 * (EYE36.x - FACE36.eyeR),
    pupilProtrude34: FACE.pupilZ + FACE.pupilDepth - FACE.eyeSink,
    pupilProtrude35: FACE35.pupilZ + FACE35.pupilDepth - FACE35.eyeSink,
    pupilProtrude36: FACE36.pupilZ + FACE36.pupilDepth - FACE36.eyeSink,
    eyeSink35: FACE35.eyeSink, eyeSink36: FACE36.eyeSink,
    eyeR35: FACE35.eyeR, eyeR36: FACE36.eyeR,
    pupilR36: FACE36.pupilR, eyeYaw36: FACE36.eyeYaw,
    irisDepth36: FACE36.irisDepth, pupilDepth36: FACE36.pupilDepth,
    surfaceZ35: surfaceZ(EYE.y, EYE.x, SECTIONS35),
    surfaceZ36: surfaceZ(EYE36.y, EYE36.x, SECTIONS35),
    sectionsIs35: SECTIONS === SECTIONS35,
    headTop: SECTIONS[SECTIONS.length - 1][0],
  };
}
// ---- 第 34 课：顶高再低、头顶连接缓和（纯函数，测试真跑）----""")

# ---- 眼睛36组（默认显示，第35课眼组默认隐藏作对比）----
rep("""for (const e of eyes) e.visible = false; // 默认显示第35课眼睛""",
"""for (const e of eyes) e.visible = false; // 默认显示第35课眼睛
// 第36课眼睛：眼距收窄（x0.255->0.215）、嵌入回调适中
// （eyeSink0.045->0.038），大小/朝向/眼眶与第35课相同。
// 第35课眼组保留作对比，默认隐藏。
const eyes36 = [], rims36 = [];
for (const side of [-1, 1]) {
  const eye = new THREE.Group();
  eye.position.set(EYE36.x * side, EYE36.y,
    surfaceZ(EYE36.y, EYE36.x, SECTIONS35) - FACE36.eyeSink);
  eye.rotation.y = side * FACE36.eyeYaw;
  eye.userData.side = side;
  const rim36 = new THREE.Mesh(rim35Geometry(), rim27Mat);
  rims36.push(rim36);
  const iris = ball(MAT.green, FACE36.eyeR, FACE36.eyeR, FACE36.irisDepth);
  const pupil = ball(MAT.black, FACE36.pupilR, FACE36.pupilR, FACE36.pupilDepth);
  pupil.position.z = FACE36.pupilZ;
  const spark = ball(MAT.white, FACE36.sparkR, FACE36.sparkR, 0.013);
  spark.position.set(FACE36.sparkX, FACE36.sparkY, FACE36.sparkZ);
  eye.add(rim36, iris, pupil, spark);
  frog.add(eye);
  eyes36.push(eye);
}
for (const e of eyes35) e.visible = false; // 默认显示第36课眼睛""")

# 大笑眯眼带上36组
rep("for (const eye of [...eyes, ...eyes35, ...oldEyes, ...eyes23]) eye.scale.y",
    "for (const eye of [...eyes, ...eyes35, ...eyes36, ...oldEyes, ...eyes23]) eye.scale.y")

# ---- 旧对比开关别把眼组叠在一起 ----
for fn in ["applyHead24", "applyHead32", "applyHead33", "applyHead34"]:
    rep(f"""function {fn}(isNew) {{""",
        f"""function {fn}(isNew) {{
  for (const e of eyes36) e.visible = false;""")
rep("""function applyHead35(isNew) {
  body.visible = isNew;""",
"""function applyHead35(isNew) {
  for (const e of eyes36) e.visible = false;
  body.visible = isNew;""")

# ---- 对比开关：第36课新眼睛 / 第35课的眼睛 ----
rep("""document.getElementById('btnHead34v').addEventListener('click', () => applyHead35(false));
document.getElementById('btnHead35').addEventListener('click', () => applyHead35(true));""",
"""document.getElementById('btnHead34v').addEventListener('click', () => applyHead35(false));
document.getElementById('btnHead35').addEventListener('click', () => applyHead35(true));

// 对比开关（第 36 课）：第35课的眼睛（眼距宽、嵌入深）/
// 新眼睛（眼距近、嵌入适中）。只换眼组，头形（第35课截面）、
// 嘴、身体、腹部、手臂、腿脚、材质、姿势全不动。
function applyEye36(isNew) {
  body.visible = true;
  body34.visible = false;
  body33.visible = false;
  body32.visible = false;
  body31.visible = false;
  body23.visible = false;
  body21.visible = false;
  for (const e of eyes36) e.visible = isNew;
  for (const e of eyes35) e.visible = !isNew;
  for (const e of eyes) e.visible = false;
  for (const e of eyes23) e.visible = false;
  beak35.visible = true;
  beak.visible = false;
  beak23.visible = false;
}
document.getElementById('btnEye35').addEventListener('click', () => applyEye36(false));
document.getElementById('btnEye36').addEventListener('click', () => applyEye36(true));""")

# applyBody28 重建眼眶几何时带上36眼眶（与35同几何，顶点颜色渐变端同色）
rep("  for (const r of rims35) swap(r, rim35Geometry());",
    "  for (const r of rims35) swap(r, rim35Geometry());\n"
    "  for (const r of rims36) swap(r, rim35Geometry());")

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
(here / "naiwa-3d-36.html").write_text(single, encoding="utf-8")
print("single built", len(single))
