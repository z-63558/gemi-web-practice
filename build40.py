import pathlib, re
here = pathlib.Path(__file__).parent
prev = here.parent / "lesson-20261218-naiwa-lesson-39"
p = here / "naiwa-lesson-40.html"
# 每次从第39课源页面重建，保证可复现；只改眼睛大小
# （子俊张 2026-12-18 20:39：眼睛再缩小一点，其他不动）
s = (prev / "naiwa-lesson-39.html").read_text(encoding="utf-8")

def rep(old, new, n=1):
    global s
    assert old in s, old[:200]
    s = s.replace(old, new, n)

# ---- Blender 脚本同步：眼睛再缩小 + 眼组外移0.002保100%露出 ----
blender = (prev / "naiwa_blender.py").read_text(encoding="utf-8")
blender = blender.replace(
    "# 奶蛙建模第 39 课：眼睛再小一点、绿色眼珠露出100%（Blender 脚本同步）",
    "# 奶蛙建模第 40 课：眼睛再缩小一点（Blender 脚本同步）", 1)
blender = blender.replace(
    'EYE = {"x": 0.2021, "y": 0.9726, "iris_r": 0.115, "pupil_r": 0.068}',
    'EYE = {"x": 0.2021, "y": 0.9726, "iris_r": 0.104, "pupil_r": 0.061}', 1)
blender = blender.replace("z + 0.025", "z + 0.027", 1)
blender = blender.replace("z + 0.051", "z + 0.053", 1)
assert '"iris_r": 0.104' in blender and "z + 0.027" in blender
assert "z + 0.053" in blender
(here / "naiwa_blender.py").write_text(blender, encoding="utf-8")

# ---- 页面标题/说明/按钮 ----
rep("<title>奶蛙建模第 39 课：眼睛再小一点、绿色眼珠露出100%</title>",
    "<title>奶蛙建模第 40 课：眼睛再缩小一点</title>")
rep("<h1>奶蛙建模第 39 课：眼睛再小一点、绿色眼珠露出100%</h1>",
    "<h1>奶蛙建模第 40 课：眼睛再缩小一点</h1>")
lines = s.split("\n")
for i, l in enumerate(lines):
    if l.startswith("<p>子俊张 2026-12-18 20:24"):
        lines[i] = ("<p>子俊张 2026-12-18 20:39 反馈：眼睛再缩小一点。"
          "基于第39课只改眼睛大小：虹膜半径0.115缩到0.104（再小约一成）、"
          "瞳孔0.068缩到0.061、眼眶和高光同比例缩小；为保住上一课"
          "绿色眼珠露出100%，眼组只外移0.002（eyeSink 0.006降到0.004），"
          "整圈绿眼仍都露在脸外、边缘刚好贴着脸不悬空；眼距、眼高、"
          "朝向、头形、嘴、身体、腹部、手臂、腿脚、颜色、材质、相机"
          "全不动。点下面按钮可切回第39课的眼睛（大一点）对比。"
          "点身体仰头大笑，拖身体单侧拉伸，拖空白旋转，滚轮缩放。</p>")
s = "\n".join(lines)
rep('<button id="btnEye38v"',
    '<button id="btnEye39v" type="button">第39课的眼睛（大一点）</button> '
    '<button id="btnEye40" type="button">新眼睛（再缩小一点）</button> '
    '<button id="btnEye38v"', 1)
rep('<button id="btnEye39" type="button">新眼睛（小一点、绿眼露出100%）</button>',
    '<button id="btnEye39" type="button">第39课眼睛（绿眼露出100%）</button>')

# ---- 嵌入的 Blender 脚本换成同步后的版本 ----
old_embedded = s.split('id="blender31src">\n')[1].split("</script>")[0]
assert "</script>" not in blender
s = s.replace(old_embedded, blender, 1)

# ---- EYE40/FACE40/SECTIONS40 + eye40Metrics（纯函数，测试真跑）----
rep("""// ---- 第 34 课：顶高再低、头顶连接缓和（纯函数，测试真跑）----""",
"""// ---- 第 40 课眼睛（2026-12-18 20:39 反馈）----
// 子俊张：眼睛再缩小一点，只改眼睛大小、其他不动。基于
// 第39课：虹膜半径0.115->0.104（再小约一成）、瞳孔
// 0.068->0.061（占比不变）、眼眶同比例缩小（FACE40_RIM）、
// 高光随之收小。缩小后同位置绿眼边缘会有一丝埋回脸里
// （露出约99.98%、边缘椭圆值最小约0.994），为保住第39课
// 定下的绿色露出100%，眼组只外移0.002（eyeSink
// 0.006->0.004），外移后圆面和绿色环带露出都是100%、
// 边缘椭圆值最小约1.001刚好露全贴脸、背面仍埋在头里
// 不悬空。眼距/眼高/朝向/深度与第39课相同，头形、嘴、
// 身体、腹部、手臂、腿脚、颜色、材质、相机全不动。
const EYE40 = EYE39;
const SECTIONS40 = SECTIONS39;
const FACE40 = { ...FACE39, eyeR: 0.104, pupilR: 0.061, rimR: 0.106,
  eyeSink: 0.004, sparkR: 0.014, sparkX: 0.033, sparkY: 0.041 };
const FACE40_RIM = {
  rimInnerR: 0.0926, rimPeakR: 0.1089, rimOuterR: 0.1283,
  rimInnerZ: 0.002, rimPeakZ: 0.004, rimOuterZ: -0.018,
};
function rim40Profile(r) { return rim35Profile(r, FACE40_RIM); }
// 第 40 课体检：再小一成、绿眼仍露出100%、其余逐字不变
function eye40Metrics() {
  const e39 = irisExposed38(FACE39), e40 = irisExposed38(FACE40);
  const pz = surfaceZ(EYE40.y, EYE40.x, SECTIONS40) - FACE40.eyeSink;
  const cy = Math.cos(FACE40.eyeYaw), sy = Math.sin(FACE40.eyeYaw);
  let edgeMin = Infinity;
  for (let k = 0; k < 720; k++) {
    const th = k / 720 * 2 * Math.PI;
    const lx = FACE40.eyeR * Math.cos(th), ly = FACE40.eyeR * Math.sin(th);
    const x = EYE40.x + lx * cy, y = EYE40.y + ly, z = pz - lx * sy;
    const [, rx, front, back, cz] = sectionAt(y, SECTIONS40);
    const rz = z >= cz ? front : back;
    edgeMin = Math.min(edgeMin, (x / rx) ** 2 + ((z - cz) / rz) ** 2);
  }
  const bz = pz - FACE40.irisDepth;
  const [, brx, bfront, bback, bcz] = sectionAt(EYE40.y, SECTIONS40);
  const brz = bz >= bcz ? bfront : bback;
  const backEllipse = (EYE40.x / brx) ** 2 + ((bz - bcz) / brz) ** 2;
  const changed = ['eyeR', 'pupilR', 'rimR', 'eyeSink',
    'sparkR', 'sparkX', 'sparkY'];
  return {
    eyeR39: FACE39.eyeR, eyeR40: FACE40.eyeR,
    eyeScale40: FACE40.eyeR / FACE39.eyeR,
    pupilR39: FACE39.pupilR, pupilR40: FACE40.pupilR,
    pupilRatio40: FACE40.pupilR / FACE40.eyeR,
    eyeSink39: FACE39.eyeSink, eyeSink40: FACE40.eyeSink,
    movedOut: FACE39.eyeSink - FACE40.eyeSink,
    exposedDisc39: e39.disc, exposedDisc40: e40.disc,
    exposedGreen39: e39.green, exposedGreen40: e40.green,
    edgeEllipseMin40: edgeMin, backEllipse40: backEllipse,
    pupilProtrude39: FACE39.pupilZ + FACE39.pupilDepth - FACE39.eyeSink,
    pupilProtrude40: FACE40.pupilZ + FACE40.pupilDepth - FACE40.eyeSink,
    eyeX40: EYE40.x, eyeY40: EYE40.y, spacing40: 2 * EYE40.x,
    innerGap39: 2 * (EYE39.x - FACE39.eyeR),
    innerGap40: 2 * (EYE40.x - FACE40.eyeR),
    eyeYaw40: FACE40.eyeYaw, irisDepth40: FACE40.irisDepth,
    pupilDepth40: FACE40.pupilDepth,
    rimOuter40: FACE40_RIM.rimOuterR, rimOuter39: FACE39_RIM.rimOuterR,
    headTop40: SECTIONS40[SECTIONS40.length - 1][0],
    sectionsSameAs39: SECTIONS40 === SECTIONS39,
    faceOnlyEyeDiffers: Object.keys(FACE39).every(
      (k) => changed.includes(k) || FACE40[k] === FACE39[k]),
  };
}
// ---- 第 34 课：顶高再低、头顶连接缓和（纯函数，测试真跑）----""")

# ---- 第40课眼睛（默认显示，39组隐藏作对比）----
rep("""for (const e of eyes38) e.visible = false; // 默认显示第39课眼睛""",
"""for (const e of eyes38) e.visible = false; // 默认显示第39课眼睛
// 第40课眼睛：再小一成（虹膜0.104/瞳孔0.061/眼眶同比例），
// 眼组外移0.002保绿眼整圈露出100%（eyeSink0.004），眼距/朝向不变。
const eyes40 = [], rims40 = [];
for (const side of [-1, 1]) {
  const eye = new THREE.Group();
  eye.position.set(EYE40.x * side, EYE40.y,
    surfaceZ(EYE40.y, EYE40.x, SECTIONS40) - FACE40.eyeSink);
  eye.rotation.y = side * FACE40.eyeYaw;
  eye.userData.side = side;
  const rim40 = new THREE.Mesh(rim35Geometry(24, 64, FACE40_RIM), rim27Mat);
  rims40.push(rim40);
  const iris = ball(MAT.green, FACE40.eyeR, FACE40.eyeR, FACE40.irisDepth);
  const pupil = ball(MAT.black, FACE40.pupilR, FACE40.pupilR, FACE40.pupilDepth);
  pupil.position.z = FACE40.pupilZ;
  const spark = ball(MAT.white, FACE40.sparkR, FACE40.sparkR, 0.013);
  spark.position.set(FACE40.sparkX, FACE40.sparkY, FACE40.sparkZ);
  eye.add(rim40, iris, pupil, spark);
  frog.add(eye);
  eyes40.push(eye);
}
for (const e of eyes39) e.visible = false; // 默认显示第40课眼睛""")

# 大笑眯眼带上40组
rep("for (const eye of [...eyes, ...eyes35, ...eyes36, ...eyes37, ...eyes38, ...eyes39, ...oldEyes, ...eyes23]) eye.scale.y",
    "for (const eye of [...eyes, ...eyes35, ...eyes36, ...eyes37, ...eyes38, ...eyes39, ...eyes40, ...oldEyes, ...eyes23]) eye.scale.y")

# ---- 旧对比开关别把40组叠在一起 ----
s = s.replace("  for (const e of eyes39) e.visible = false;\n",
              "  for (const e of eyes39) e.visible = false;\n"
              "  for (const e of eyes40) e.visible = false;\n")
assert s.count("eyes40) e.visible = false") >= 6, s.count("eyes40) e.visible = false")

# applyHead37 切到第37课新头时用第40课眼睛（头是同一颗头）
rep("  for (const e of eyes39) e.visible = isNew;\n"
    "  for (const e of eyes36) e.visible = !isNew;",
    "  for (const e of eyes39) e.visible = false;\n"
    "  for (const e of eyes40) e.visible = isNew;\n"
    "  for (const e of eyes36) e.visible = !isNew;")

# applyEye39 切38/39眼睛时藏40组
rep("""  for (const e of eyes39) e.visible = isNew;
  for (const e of eyes38) e.visible = !isNew;""",
    """  for (const e of eyes39) e.visible = isNew;
  for (const e of eyes40) e.visible = false;
  for (const e of eyes38) e.visible = !isNew;""")

# ---- 对比开关：第39课的眼睛（大一点）/ 新眼睛（再缩小一点）----
rep("""document.getElementById('btnEye38v').addEventListener('click', () => applyEye39(false));
document.getElementById('btnEye39').addEventListener('click', () => applyEye39(true));""",
"""document.getElementById('btnEye38v').addEventListener('click', () => applyEye39(false));
document.getElementById('btnEye39').addEventListener('click', () => applyEye39(true));

// 对比开关（第 40 课）：第39课的眼睛（大一点）/ 新眼睛
// （再缩小一点）。只换眼组，头形（第37课截面）、嘴、身体、
// 腹部、手臂、腿脚、材质、姿势全不动。
function applyEye40(isNew) {
  body37.visible = true;
  body.visible = false;
  body34.visible = false;
  body33.visible = false;
  body32.visible = false;
  body31.visible = false;
  body23.visible = false;
  body21.visible = false;
  for (const e of eyes40) e.visible = isNew;
  for (const e of eyes39) e.visible = !isNew;
  for (const e of eyes38) e.visible = false;
  for (const e of eyes37) e.visible = false;
  for (const e of eyes36) e.visible = false;
  for (const e of eyes35) e.visible = false;
  for (const e of eyes) e.visible = false;
  for (const e of eyes23) e.visible = false;
  beak37.visible = true;
  beak35.visible = false;
  beak.visible = false;
  beak23.visible = false;
}
document.getElementById('btnEye39v').addEventListener('click', () => applyEye40(false));
document.getElementById('btnEye40').addEventListener('click', () => applyEye40(true));""")

# applyBody28 重建眼眶几何时带上40眼眶（缩放参数）
rep("  for (const r of rims39) swap(r, rim35Geometry(24, 64, FACE39_RIM));",
    "  for (const r of rims39) swap(r, rim35Geometry(24, 64, FACE39_RIM));\n"
    "  for (const r of rims40) swap(r, rim35Geometry(24, 64, FACE40_RIM));")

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
(here / "naiwa-3d-40.html").write_text(single, encoding="utf-8")
print("single built", len(single))
