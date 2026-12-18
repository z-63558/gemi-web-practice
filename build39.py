import pathlib, re
here = pathlib.Path(__file__).parent
prev = here.parent / "lesson-20261218-naiwa-lesson-38"
p = here / "naiwa-lesson-39.html"
# 每次从第38课源页面重建，保证可复现；只改眼睛大小+露出
# （子俊张 2026-12-18 20:24：眼睛再小一点、绿色眼珠露出100%）
s = (prev / "naiwa-lesson-38.html").read_text(encoding="utf-8")

def rep(old, new, n=1):
    global s
    assert old in s, old[:200]
    s = s.replace(old, new, n)

# ---- Blender 脚本同步：眼睛缩小 + 眼组外移0.020 ----
blender = (prev / "naiwa_blender.py").read_text(encoding="utf-8")
blender = blender.replace(
    "# 奶蛙建模第 38 课：眼睛嵌入回调、绿色眼球露出约70%（Blender 脚本同步）",
    "# 奶蛙建模第 39 课：眼睛再小一点、绿色眼珠露出100%（Blender 脚本同步）", 1)
blender = blender.replace(
    'EYE = {"x": 0.2021, "y": 0.9726, "iris_r": 0.128, "pupil_r": 0.076}',
    'EYE = {"x": 0.2021, "y": 0.9726, "iris_r": 0.115, "pupil_r": 0.068}', 1)
blender = blender.replace(
    '    iris = ellipsoid_mesh((x, y, z + 0.005),\n'
    '                          (EYE["iris_r"], EYE["iris_r"], 0.038))\n'
    '    pupil = ellipsoid_mesh((x, y, z + 0.031),',
    '    iris = ellipsoid_mesh((x, y, z + 0.025),\n'
    '                          (EYE["iris_r"], EYE["iris_r"], 0.038))\n'
    '    pupil = ellipsoid_mesh((x, y, z + 0.051),', 1)
assert '"iris_r": 0.115' in blender and "z + 0.025" in blender
assert "z + 0.051" in blender
(here / "naiwa_blender.py").write_text(blender, encoding="utf-8")

# ---- 页面标题/说明/按钮 ----
rep("<title>奶蛙建模第 38 课：眼睛嵌入回调、绿色眼球露出约70%</title>",
    "<title>奶蛙建模第 39 课：眼睛再小一点、绿色眼珠露出100%</title>")
rep("<h1>奶蛙建模第 38 课：眼睛嵌入回调、绿色眼球露出约70%</h1>",
    "<h1>奶蛙建模第 39 课：眼睛再小一点、绿色眼珠露出100%</h1>")
lines = s.split("\n")
for i, l in enumerate(lines):
    if l.startswith("<p>子俊张 2026-12-18 14:34"):
        lines[i] = ("<p>子俊张 2026-12-18 20:24 反馈：眼睛再小一点，"
          "绿色眼珠露出100%（完全露出、不埋）。基于第38课只改眼睛："
          "虹膜半径0.128缩到0.115（约小一成）、瞳孔0.076缩到0.068、"
          "眼眶同比例缩小，眼组再外移0.020（eyeSink 0.026降到0.006），"
          "绿色虹膜圆面和绿色环带露出头外的比例从约72%/68%升到100%，"
          "整圈绿眼都露在脸外、边缘刚好贴着脸不悬空；眼距、眼高、"
          "朝向、头形、嘴、身体、腹部、手臂、腿脚、颜色、材质、相机"
          "全不动。点下面按钮可切回第38课的眼睛（大一点、绿眼露约70%）"
          "对比。点身体仰头大笑，拖身体单侧拉伸，拖空白旋转，"
          "滚轮缩放。</p>")
s = "\n".join(lines)
rep('<button id="btnEye37v"',
    '<button id="btnEye38v" type="button">第38课的眼睛（大一点、绿眼露约70%）</button> '
    '<button id="btnEye39" type="button">新眼睛（小一点、绿眼露出100%）</button> '
    '<button id="btnEye37v"', 1)
rep('<button id="btnEye38" type="button">新眼睛（绿眼露出约70%）</button>',
    '<button id="btnEye38" type="button">第38课眼睛（绿眼露出约70%）</button>')

# ---- 嵌入的 Blender 脚本换成同步后的版本 ----
old_embedded = s.split('id="blender31src">\n')[1].split("</script>")[0]
assert "</script>" not in blender
s = s.replace(old_embedded, blender, 1)

# ---- 眼眶轮廓函数泛化：可传缩放后的眼眶参数（默认不变）----
rep("""function rim35Profile(r) {
  const F = FACE35_RIM;""",
    """function rim35Profile(r, F = FACE35_RIM) {""")
rep("""function rim35Geometry(rings = 24, sectors = 64) {""",
    """function rim35Geometry(rings = 24, sectors = 64, F = FACE35_RIM) {""")
rep("""    const r = FACE35_RIM.rimInnerR
      + (FACE35_RIM.rimOuterR - FACE35_RIM.rimInnerR) * i / rings;
    const prof = rim35Profile(r);""",
    """    const r = F.rimInnerR + (F.rimOuterR - F.rimInnerR) * i / rings;
    const prof = rim35Profile(r, F);""")

# ---- EYE39/FACE39/SECTIONS39 + eye39Metrics（纯函数，测试真跑）----
rep("""// ---- 第 34 课：顶高再低、头顶连接缓和（纯函数，测试真跑）----""",
"""// ---- 第 39 课眼睛（2026-12-18 20:24 反馈）----
// 子俊张：眼睛再小一点，绿色眼珠露出100%（完全露出、
// 不埋）。基于第38课只改眼睛大小+露出：虹膜半径
// 0.128->0.115（约小一成）、瞳孔0.076->0.068（占比不变）、
// 眼眶同比例缩小（FACE39_RIM）、高光随之收小；眼组再外移
// 0.020（eyeSink 0.026->0.006）。量法同第38课：虹膜圆面
// 密采样数落在头截面外的比例——第38课约72%/绿色环带约
// 68%，缩小后同位置只露约66%/60%（眼越小、边缘越贴脸面
// 曲率），外移到 eyeSink0.006 后圆面和绿色环带都是100%，
// 虹膜边缘一圈刚好全部在头外（截面椭圆值最小约1.003）、
// 眼球背面仍埋在头里，不悬空。眼距/眼高/朝向/深度与
// 第38课相同，头形、嘴、身体、腹部、手臂、腿脚、颜色、
// 材质、相机全不动。
const EYE39 = EYE38;
const SECTIONS39 = SECTIONS38;
const FACE39 = { ...FACE38, eyeR: 0.115, pupilR: 0.068, rimR: 0.117,
  eyeSink: 0.006, sparkR: 0.016, sparkX: 0.036, sparkY: 0.045 };
const FACE39_RIM = {
  rimInnerR: 0.1024, rimPeakR: 0.1204, rimOuterR: 0.1419,
  rimInnerZ: 0.002, rimPeakZ: 0.004, rimOuterZ: -0.018,
};
function rim39Profile(r) { return rim35Profile(r, FACE39_RIM); }
// 第 39 课体检：露出100%、只动大小+露出、其余逐字不变
function eye39Metrics() {
  const e38 = irisExposed38(FACE38), e39 = irisExposed38(FACE39);
  // 虹膜边缘一圈的截面椭圆值：>1 整圈在头外；最小值贴近1
  // 说明边缘刚好露全、没有飘离脸面
  const pz = surfaceZ(EYE39.y, EYE39.x, SECTIONS39) - FACE39.eyeSink;
  const cy = Math.cos(FACE39.eyeYaw), sy = Math.sin(FACE39.eyeYaw);
  let edgeMin = Infinity;
  for (let k = 0; k < 720; k++) {
    const th = k / 720 * 2 * Math.PI;
    const lx = FACE39.eyeR * Math.cos(th), ly = FACE39.eyeR * Math.sin(th);
    const x = EYE39.x + lx * cy, y = EYE39.y + ly, z = pz - lx * sy;
    const [, rx, front, back, cz] = sectionAt(y, SECTIONS39);
    const rz = z >= cz ? front : back;
    edgeMin = Math.min(edgeMin, (x / rx) ** 2 + ((z - cz) / rz) ** 2);
  }
  // 眼球背面中心仍在头里（椭圆值<1）：整只眼还连在头上
  const bz = pz - FACE39.irisDepth;
  const [, brx, bfront, bback, bcz] = sectionAt(EYE39.y, SECTIONS39);
  const brz = bz >= bcz ? bfront : bback;
  const backEllipse = (EYE39.x / brx) ** 2 + ((bz - bcz) / brz) ** 2;
  const changed = ['eyeR', 'pupilR', 'rimR', 'eyeSink',
    'sparkR', 'sparkX', 'sparkY'];
  return {
    eyeR38: FACE38.eyeR, eyeR39: FACE39.eyeR,
    eyeScale39: FACE39.eyeR / FACE38.eyeR,
    pupilR38: FACE38.pupilR, pupilR39: FACE39.pupilR,
    pupilRatio39: FACE39.pupilR / FACE39.eyeR,
    eyeSink38: FACE38.eyeSink, eyeSink39: FACE39.eyeSink,
    movedOut: FACE38.eyeSink - FACE39.eyeSink,
    exposedDisc38: e38.disc, exposedDisc39: e39.disc,
    exposedGreen38: e38.green, exposedGreen39: e39.green,
    edgeEllipseMin39: edgeMin, backEllipse39: backEllipse,
    pupilProtrude38: FACE38.pupilZ + FACE38.pupilDepth - FACE38.eyeSink,
    pupilProtrude39: FACE39.pupilZ + FACE39.pupilDepth - FACE39.eyeSink,
    eyeX39: EYE39.x, eyeY39: EYE39.y, spacing39: 2 * EYE39.x,
    innerGap38: 2 * (EYE38.x - FACE38.eyeR),
    innerGap39: 2 * (EYE39.x - FACE39.eyeR),
    eyeYaw39: FACE39.eyeYaw, irisDepth39: FACE39.irisDepth,
    pupilDepth39: FACE39.pupilDepth,
    rimOuter39: FACE39_RIM.rimOuterR, rimOuter38: FACE35_RIM.rimOuterR,
    headTop39: SECTIONS39[SECTIONS39.length - 1][0],
    sectionsSameAs38: SECTIONS39 === SECTIONS38,
    faceOnlyEyeDiffers: Object.keys(FACE38).every(
      (k) => changed.includes(k) || FACE39[k] === FACE38[k]),
  };
}
// ---- 第 34 课：顶高再低、头顶连接缓和（纯函数，测试真跑）----""")

# ---- 第39课眼睛（默认显示，38组隐藏作对比）----
rep("""for (const e of eyes37) e.visible = false; // 默认显示第38课眼睛""",
"""for (const e of eyes37) e.visible = false; // 默认显示第38课眼睛
// 第39课眼睛：小一成（虹膜0.115/瞳孔0.068/眼眶同比例），
// 眼组外移到绿眼整圈露出100%（eyeSink0.006），眼距/朝向不变。
const eyes39 = [], rims39 = [];
for (const side of [-1, 1]) {
  const eye = new THREE.Group();
  eye.position.set(EYE39.x * side, EYE39.y,
    surfaceZ(EYE39.y, EYE39.x, SECTIONS39) - FACE39.eyeSink);
  eye.rotation.y = side * FACE39.eyeYaw;
  eye.userData.side = side;
  const rim39 = new THREE.Mesh(rim35Geometry(24, 64, FACE39_RIM), rim27Mat);
  rims39.push(rim39);
  const iris = ball(MAT.green, FACE39.eyeR, FACE39.eyeR, FACE39.irisDepth);
  const pupil = ball(MAT.black, FACE39.pupilR, FACE39.pupilR, FACE39.pupilDepth);
  pupil.position.z = FACE39.pupilZ;
  const spark = ball(MAT.white, FACE39.sparkR, FACE39.sparkR, 0.013);
  spark.position.set(FACE39.sparkX, FACE39.sparkY, FACE39.sparkZ);
  eye.add(rim39, iris, pupil, spark);
  frog.add(eye);
  eyes39.push(eye);
}
for (const e of eyes38) e.visible = false; // 默认显示第39课眼睛""")

# 大笑眯眼带上39组
rep("for (const eye of [...eyes, ...eyes35, ...eyes36, ...eyes37, ...eyes38, ...oldEyes, ...eyes23]) eye.scale.y",
    "for (const eye of [...eyes, ...eyes35, ...eyes36, ...eyes37, ...eyes38, ...eyes39, ...oldEyes, ...eyes23]) eye.scale.y")

# ---- 旧对比开关别把39组叠在一起 ----
s = s.replace("  for (const e of eyes38) e.visible = false;\n",
              "  for (const e of eyes38) e.visible = false;\n"
              "  for (const e of eyes39) e.visible = false;\n")
assert s.count("eyes39) e.visible = false") >= 6, s.count("eyes39) e.visible = false")

# applyHead37 切到第37课新头时用第39课眼睛（头是同一颗头），
# 切回第36课的头时仍是第36课眼睛
rep("  for (const e of eyes38) e.visible = isNew;\n"
    "  for (const e of eyes36) e.visible = !isNew;",
    "  for (const e of eyes38) e.visible = false;\n"
    "  for (const e of eyes39) e.visible = isNew;\n"
    "  for (const e of eyes36) e.visible = !isNew;")

# applyEye38 切37/38眼睛时藏39组
rep("""  for (const e of eyes38) e.visible = isNew;
  for (const e of eyes37) e.visible = !isNew;""",
    """  for (const e of eyes38) e.visible = isNew;
  for (const e of eyes39) e.visible = false;
  for (const e of eyes37) e.visible = !isNew;""")

# ---- 对比开关：第38课的眼睛（大一点、露约70%）/ 新眼睛（小一点、露100%）----
rep("""document.getElementById('btnEye37v').addEventListener('click', () => applyEye38(false));
document.getElementById('btnEye38').addEventListener('click', () => applyEye38(true));""",
"""document.getElementById('btnEye37v').addEventListener('click', () => applyEye38(false));
document.getElementById('btnEye38').addEventListener('click', () => applyEye38(true));

// 对比开关（第 39 课）：第38课的眼睛（大一点、绿眼露约70%）/
// 新眼睛（小一点、绿眼露出100%）。只换眼组，头形（第37课
// 截面）、嘴、身体、腹部、手臂、腿脚、材质、姿势全不动。
function applyEye39(isNew) {
  body37.visible = true;
  body.visible = false;
  body34.visible = false;
  body33.visible = false;
  body32.visible = false;
  body31.visible = false;
  body23.visible = false;
  body21.visible = false;
  for (const e of eyes39) e.visible = isNew;
  for (const e of eyes38) e.visible = !isNew;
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
document.getElementById('btnEye38v').addEventListener('click', () => applyEye39(false));
document.getElementById('btnEye39').addEventListener('click', () => applyEye39(true));""")

# applyBody28 重建眼眶几何时带上39眼眶（缩放参数）
rep("  for (const r of rims38) swap(r, rim35Geometry());",
    "  for (const r of rims38) swap(r, rim35Geometry());\n"
    "  for (const r of rims39) swap(r, rim35Geometry(24, 64, FACE39_RIM));")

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
(here / "naiwa-3d-39.html").write_text(single, encoding="utf-8")
print("single built", len(single))
