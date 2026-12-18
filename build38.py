import pathlib, re
here = pathlib.Path(__file__).parent
prev = here.parent / "lesson-20261218-naiwa-lesson-37"
p = here / "naiwa-lesson-38.html"
# 每次从第37课源页面重建，保证可复现；只调眼睛嵌入深度到
# 绿色眼球露出约70%，其他全不动（子俊张 2026-12-18 14:34）
s = (prev / "naiwa-lesson-37.html").read_text(encoding="utf-8")

def rep(old, new, n=1):
    global s
    assert old in s, old[:200]
    s = s.replace(old, new, n)

# ---- Blender 脚本同步：眼组整体外移 0.012（大小/眼位不变）----
blender = (prev / "naiwa_blender.py").read_text(encoding="utf-8")
blender = blender.replace(
    "# 奶蛙建模第 37 课：整个头部等比例缩小一点（Blender 脚本同步）",
    "# 奶蛙建模第 38 课：眼睛嵌入回调、绿色眼球露出约70%（Blender 脚本同步）", 1)
blender = blender.replace(
    '    iris = ellipsoid_mesh((x, y, z - 0.007),\n'
    '                          (EYE["iris_r"], EYE["iris_r"], 0.038))\n'
    '    pupil = ellipsoid_mesh((x, y, z + 0.019),\n'
    '                           (EYE["pupil_r"], EYE["pupil_r"], 0.022))',
    '    iris = ellipsoid_mesh((x, y, z + 0.005),\n'
    '                          (EYE["iris_r"], EYE["iris_r"], 0.038))\n'
    '    pupil = ellipsoid_mesh((x, y, z + 0.031),\n'
    '                           (EYE["pupil_r"], EYE["pupil_r"], 0.022))', 1)
assert "z + 0.005" in blender and "z + 0.031" in blender
(here / "naiwa_blender.py").write_text(blender, encoding="utf-8")

# ---- 页面标题/说明/按钮 ----
rep("<title>奶蛙建模第 37 课：整个头部等比例缩小一点</title>",
    "<title>奶蛙建模第 38 课：眼睛嵌入回调、绿色眼球露出约70%</title>")
rep("<h1>奶蛙建模第 37 课：整个头部等比例缩小一点</h1>",
    "<h1>奶蛙建模第 38 课：眼睛嵌入回调、绿色眼球露出约70%</h1>")
lines = s.split("\n")
for i, l in enumerate(lines):
    if l.startswith("<p>子俊张 2026-12-18 14:18"):
        lines[i] = ("<p>子俊张 2026-12-18 14:34 补充反馈：眼睛嵌入还是太深，"
          "绿色眼球露出70%左右。基于第37课只改这一处：眼组整体外移"
          "0.012（eyeSink 0.038降到0.026），绿色虹膜圆面露出头外的"
          "比例从约28%升到约72%、绿色环带露出约68%，合起来约七成；"
          "眼距、眼睛大小、眼高、朝向、头形、嘴、身体、腹部、手臂、"
          "腿脚、颜色、材质、相机全不动。点下面按钮可切回第37课的"
          "眼睛（埋深）对比。点身体仰头大笑，拖身体单侧拉伸，"
          "拖空白旋转，滚轮缩放。</p>")
s = "\n".join(lines)
rep('<button id="btnHead36"',
    '<button id="btnEye37v" type="button">第37课的眼睛（埋深、绿眼露约三成）</button> '
    '<button id="btnEye38" type="button">新眼睛（绿眼露出约70%）</button> '
    '<button id="btnHead36"', 1)
rep('<button id="btnHead37" type="button">新头（等比例小一点）</button>',
    '<button id="btnHead37" type="button">第37课新头（等比例小一点）</button>')

# ---- 嵌入的 Blender 脚本换成同步后的版本 ----
old_embedded = s.split('id="blender31src">\n')[1].split("</script>")[0]
assert "</script>" not in blender
s = s.replace(old_embedded, blender, 1)

# ---- EYE38/FACE38/SECTIONS38 + eye38Metrics（纯函数，测试真跑）----
rep("""// ---- 第 34 课：顶高再低、头顶连接缓和（纯函数，测试真跑）----""",
"""// ---- 第 38 课眼睛（2026-12-18 14:34 补充反馈）----
// 子俊张：眼睛嵌入还是太深，绿色眼球露出70%左右。基于
// 第37课只改嵌入深度：eyeSink 0.038 -> 0.026，眼组整体
// 外移0.012。量法：把绿色虹膜圆面（半径0.128）密采样，
// 数落在头部截面（SECTIONS37）外面的比例——第37课只有
// 约28%（绿色环带约36%），外移到 eyeSink0.026 后虹膜
// 圆面约72%、绿色环带约68%，合起来约七成。眼距/大小/
// 眼高/朝向/虹膜瞳孔深度/眼眶与第37课逐字相同，头形、
// 嘴、身体、腹部、手臂、腿脚、颜色、材质、相机全不动。
const EYE38 = EYE37;
const SECTIONS38 = SECTIONS37;
const FACE38 = { ...FACE37, eyeSink: 0.026 };
// 虹膜圆面露出比例：采样虹膜前表面点，落在头外算露出；
// greenOnly 时只数瞳孔外的绿色环带。
function irisExposed38(face) {
  const pz = surfaceZ(EYE38.y, EYE38.x, SECTIONS38) - face.eyeSink;
  const cy = Math.cos(face.eyeYaw), sy = Math.sin(face.eyeYaw);
  let tot = 0, out = 0, totG = 0, outG = 0;
  const N = 160;
  for (let i = 0; i < N; i++) for (let j = 0; j < N; j++) {
    const lx = -face.eyeR + 2 * face.eyeR * (i + 0.5) / N;
    const ly = -face.eyeR + 2 * face.eyeR * (j + 0.5) / N;
    const r = Math.hypot(lx, ly);
    if (r > face.eyeR) continue;
    const lz = face.irisDepth * Math.sqrt(1 - (r / face.eyeR) ** 2);
    const x = EYE38.x + lx * cy + lz * sy;
    const y = EYE38.y + ly;
    const z = pz - lx * sy + lz * cy;
    const [, rx, front, back, cz] = sectionAt(y, SECTIONS38);
    const rz = z >= cz ? front : back;
    const inside = (x / rx) ** 2 + ((z - cz) / rz) ** 2 <= 1;
    tot++; if (!inside) out++;
    if (r > face.pupilR) { totG++; if (!inside) outG++; }
  }
  return { disc: out / tot, green: outG / totG };
}
// 第 38 课体检：露出比例约七成、只动嵌入、其余逐字不变
function eye38Metrics() {
  const e37 = irisExposed38(FACE37), e38 = irisExposed38(FACE38);
  return {
    eyeSink37: FACE37.eyeSink, eyeSink38: FACE38.eyeSink,
    movedOut: FACE37.eyeSink - FACE38.eyeSink,
    exposedDisc37: e37.disc, exposedDisc38: e38.disc,
    exposedGreen37: e37.green, exposedGreen38: e38.green,
    pupilProtrude37: FACE37.pupilZ + FACE37.pupilDepth - FACE37.eyeSink,
    pupilProtrude38: FACE38.pupilZ + FACE38.pupilDepth - FACE38.eyeSink,
    eyeX38: EYE38.x, eyeY38: EYE38.y, spacing38: 2 * EYE38.x,
    eyeR38: FACE38.eyeR, pupilR38: FACE38.pupilR,
    eyeYaw38: FACE38.eyeYaw, irisDepth38: FACE38.irisDepth,
    pupilDepth38: FACE38.pupilDepth,
    headTop38: SECTIONS38[SECTIONS38.length - 1][0],
    sectionsSameAs37: SECTIONS38 === SECTIONS37,
    faceOnlySinkDiffers: Object.keys(FACE37).every(
      (k) => k === 'eyeSink' || FACE38[k] === FACE37[k]),
  };
}
// ---- 第 34 课：顶高再低、头顶连接缓和（纯函数，测试真跑）----""")

# ---- 第38课眼睛（默认显示，37组隐藏作对比）----
rep("""for (const e of eyes36) e.visible = false; // 默认显示第37课眼睛""",
"""for (const e of eyes36) e.visible = false; // 默认显示第37课眼睛
// 第38课眼睛：只把嵌入深度回调（eyeSink0.038->0.026、
// 眼组外移0.012），大小/眼距/朝向/眼眶与第37课相同。
const eyes38 = [], rims38 = [];
for (const side of [-1, 1]) {
  const eye = new THREE.Group();
  eye.position.set(EYE38.x * side, EYE38.y,
    surfaceZ(EYE38.y, EYE38.x, SECTIONS38) - FACE38.eyeSink);
  eye.rotation.y = side * FACE38.eyeYaw;
  eye.userData.side = side;
  const rim38 = new THREE.Mesh(rim35Geometry(), rim27Mat);
  rims38.push(rim38);
  const iris = ball(MAT.green, FACE38.eyeR, FACE38.eyeR, FACE38.irisDepth);
  const pupil = ball(MAT.black, FACE38.pupilR, FACE38.pupilR, FACE38.pupilDepth);
  pupil.position.z = FACE38.pupilZ;
  const spark = ball(MAT.white, FACE38.sparkR, FACE38.sparkR, 0.013);
  spark.position.set(FACE38.sparkX, FACE38.sparkY, FACE38.sparkZ);
  eye.add(rim38, iris, pupil, spark);
  frog.add(eye);
  eyes38.push(eye);
}
for (const e of eyes37) e.visible = false; // 默认显示第38课眼睛""")

# 大笑眯眼带上38组
rep("for (const eye of [...eyes, ...eyes35, ...eyes36, ...eyes37, ...oldEyes, ...eyes23]) eye.scale.y",
    "for (const eye of [...eyes, ...eyes35, ...eyes36, ...eyes37, ...eyes38, ...oldEyes, ...eyes23]) eye.scale.y")

# ---- 旧对比开关别把38组叠在一起 ----
# applyHead24/32/33/34/35 与 applyEye36 都已有隐藏 eyes37 的一行
s = s.replace("  for (const e of eyes37) e.visible = false;\n",
              "  for (const e of eyes37) e.visible = false;\n"
              "  for (const e of eyes38) e.visible = false;\n")
assert s.count("eyes38) e.visible = false") >= 6, s.count("eyes38) e.visible = false")

# applyHead37 切到第37课新头时用第38课眼睛（头是同一颗头），
# 切回第36课的头时仍是第36课眼睛
rep("  for (const e of eyes37) e.visible = isNew;",
    "  for (const e of eyes37) e.visible = false;\n"
    "  for (const e of eyes38) e.visible = isNew;")

# ---- 对比开关：第37课的眼睛（埋深）/ 新眼睛（绿眼露约70%）----
rep("""document.getElementById('btnHead36').addEventListener('click', () => applyHead37(false));
document.getElementById('btnHead37').addEventListener('click', () => applyHead37(true));""",
"""document.getElementById('btnHead36').addEventListener('click', () => applyHead37(false));
document.getElementById('btnHead37').addEventListener('click', () => applyHead37(true));

// 对比开关（第 38 课）：第37课的眼睛（埋深、绿眼露约三成）/
// 新眼睛（绿眼露出约70%）。只换眼组，头形（第37课截面）、
// 嘴、身体、腹部、手臂、腿脚、材质、姿势全不动。
function applyEye38(isNew) {
  body37.visible = true;
  body.visible = false;
  body34.visible = false;
  body33.visible = false;
  body32.visible = false;
  body31.visible = false;
  body23.visible = false;
  body21.visible = false;
  for (const e of eyes38) e.visible = isNew;
  for (const e of eyes37) e.visible = !isNew;
  for (const e of eyes36) e.visible = false;
  for (const e of eyes35) e.visible = false;
  for (const e of eyes) e.visible = false;
  for (const e of eyes23) e.visible = false;
  beak37.visible = true;
  beak35.visible = false;
  beak.visible = false;
  beak23.visible = false;
}
document.getElementById('btnEye37v').addEventListener('click', () => applyEye38(false));
document.getElementById('btnEye38').addEventListener('click', () => applyEye38(true));""")

# applyBody28 重建眼眶几何时带上38眼眶
rep("  for (const r of rims37) swap(r, rim35Geometry());",
    "  for (const r of rims37) swap(r, rim35Geometry());\n"
    "  for (const r of rims38) swap(r, rim35Geometry());")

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
(here / "naiwa-3d-38.html").write_text(single, encoding="utf-8")
print("single built", len(single))
