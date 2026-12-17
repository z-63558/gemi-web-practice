import pathlib, re
here = pathlib.Path(__file__).parent
prev = here.parent / "lesson-20261218-naiwa-lesson-31"
p = here / "naiwa-lesson-32.html"
# 每次从第31课源页面重建，保证可复现；只改头和脖子粗细+头顶圆润
s = (prev / "naiwa-lesson-31.html").read_text(encoding="utf-8")

def rep(old, new, n=1):
    global s
    assert old in s, old[:200]
    s = s.replace(old, new, n)

# ---- 第32课截面（与下面 JS 里 SECTIONS32 同数）----
SECTIONS32 = [
    [-1.28, 0.03, 0.03, 0.03, -0.04],
    [-1.26, 0.24, 0.22, 0.25, -0.04],
    [-1.20, 0.44, 0.40, 0.46, -0.03],
    [-1.02, 0.74, 0.66, 0.74, 0.00],
    [-0.72, 0.94, 0.90, 0.82, 0.02],
    [-0.36, 0.98, 0.99, 0.80, 0.04],
    [0.00, 0.92, 0.94, 0.76, 0.04],
    [0.34, 0.80, 0.77, 0.70, 0.04],
    [0.46, 0.705, 0.645, 0.625, 0.055],
    [0.58, 0.575, 0.545, 0.545, 0.060],
    [0.66, 0.500, 0.505, 0.505, 0.075],
    [0.74, 0.465, 0.490, 0.490, 0.105],
    [0.82, 0.455, 0.495, 0.495, 0.145],
    [0.90, 0.438, 0.495, 0.495, 0.175],
    [0.98, 0.425, 0.482, 0.482, 0.190],
    [1.06, 0.393, 0.460, 0.460, 0.195],
    [1.14, 0.362, 0.420, 0.420, 0.190],
    [1.22, 0.322, 0.368, 0.368, 0.180],
    [1.30, 0.278, 0.312, 0.312, 0.165],
    [1.37, 0.225, 0.245, 0.245, 0.150],
    [1.415, 0.168, 0.178, 0.178, 0.143],
    [1.44, 0.118, 0.125, 0.125, 0.147],
    [1.455, 0.068, 0.072, 0.072, 0.149],
    [1.465, 0.03, 0.03, 0.03, 0.15],
]

# ---- Blender 脚本同步新截面（同一处改动传过去，脚本账和页面一致）----
blender = (prev / "naiwa_blender.py").read_text(encoding="utf-8")
blender = blender.replace(
    "# 奶蛙建模第 31 课：Blender Python 脚本",
    "# 奶蛙建模第 32 课：头和脖子再瘦一圈、头顶去尖（Blender 脚本同步）", 1)
blender = blender.replace(
    "# （第24课身体截面、第28课黄色、腹部贴面、环抱手臂、眼位）",
    "# （第32课身体截面、第28课黄色、腹部贴面、环抱手臂、眼位）", 1)
blender = blender.replace(
    "# ---- 与网页版同一套参数（第24课截面 / 第28课颜色 / 眼位）----",
    "# ---- 与网页版同一套参数（第32课截面 / 第28课颜色 / 眼位）----", 1)
sec_py = "SECTIONS = [\n" + "".join(
    "    [%s],\n" % ", ".join(repr(v) for v in row)
    for row in SECTIONS32) + "]"
blender, n = re.subn(r"SECTIONS = \[.*?\n\]", sec_py, blender,
                     count=1, flags=re.S)
assert n == 1
(here / "naiwa_blender.py").write_text(blender, encoding="utf-8")

# ---- 页面标题/说明/按钮 ----
rep("<title>奶蛙建模第 31 课：Blender Python 脚本</title>",
    "<title>奶蛙建模第 32 课：头和脖子再瘦一圈、头顶去尖</title>")
rep("<h1>奶蛙建模第 31 课：Blender Python 脚本</h1>",
    "<h1>奶蛙建模第 32 课：头和脖子再瘦一圈、头顶去尖</h1>")
lines = s.split("\n")
for i, l in enumerate(lines):
    if l.startswith("<p>这一课学剩余最后一项"):
        lines[i] = ("<p>子俊张 2026-12-18 07:44 看完全部课程后统一反馈第一条："
          "头和脖子整体可以再瘦一圈，头顶还是有点尖尖的、优化一下。"
          "这一课只改这两处，其他不用变——眼睛大小位置、嘴、身体、腹部贴面、"
          "双臂环抱、手指、脚、黄色、着色器、拖拽跟手、相机视角全部保留。"
          "做法：y=0.34 以下身体截面一字不动，脖子到头顶的截面半宽和前后深"
          "整体收细约百分之七到八（脖子宽约1.08收成约1.00、头宽约0.91收成约0.84），"
          "越靠近胸口收得越少、平滑过渡不出台阶；头顶原来最上面几层收得太直、"
          "像锥子尖，这次在头顶加密控制层、让弧线饱满地弯过去，"
          "头顶轮廓最大转角从约15度降到约11度，没有尖点了。"
          "眼睛和嘴只随新头表面贴合（往后挪一点），大小位置本身不动。"
          "点下面按钮可以切回第31课的头对比。"
          "点身体仰头大笑，拖身体单侧拉伸，拖空白旋转，滚轮缩放。</p>")
s = "\n".join(lines)
rep('<button id="btnHead23"',
    '<button id="btnHead31" type="button">第31课的头（胖一点、头顶尖）</button> '
    '<button id="btnHead32" type="button">新头（瘦一圈、头顶圆）</button> '
    '<button id="btnHead23"', 1)

# ---- 嵌入的 Blender 脚本换成同步后的版本 ----
old_embedded = s.split('id="blender31src">\n')[1].split("</script>")[0]
assert "</script>" not in blender
s = s.replace(old_embedded, blender, 1)

# ---- SECTIONS32 定义 + 当前截面切换 ----
sec_js = "\n".join(
    "  [%6.3f, %5.3f, %5.3f, %5.3f, %6.3f]," % tuple(row)
    for row in SECTIONS32)
rep("const SECTIONS = SECTIONS24;",
"""// ---- 第 32 课：头和脖子再瘦一圈、头顶去尖（2026-12-18 07:44 反馈）----
// 子俊张学完全部课程后统一反馈第一条：头和脖子整体再瘦一圈，
// 头顶有点尖、优化。只改这两处，其他不用变。
// 量旧版（SECTIONS24）：脖子(y=0.66)宽约1.08、头(y=0.99)宽约0.91、
// 头深约1.04；头顶 y=1.42 半宽0.155、y=1.46 只剩0.03，中间没有
// 控制层，轮廓在最上面一段近乎直线收成锥子，最大转角约15度，
// 这就是看起来尖尖的原因。
// 做法（几何修改）：
// 1) y<=0.34 身体截面逐字不动；y=0.46 起半宽/前后深渐进收细，
//    胸口只收约3%、脖子到头顶收约7~8%，中心 z 不动（头朝前伸
//    的位置不变），喉下凹陷和头身一体的过渡保留、无脖子接缝；
// 2) 头顶加密控制层（1.415/1.44/1.455）并让上部轮廓相对饱满：
//    y=1.44 半宽约0.088 -> 约0.118，弧线一路弯过去收尾，
//    最大转角约15度 -> 约11度，圆弧穹顶没有尖点；头顶高度
//    只多0.005，整体比例不变；
// 3) 眼睛/嘴大小位置不动，只随 surfaceZ 贴合瘦下来的新头表面。
const SECTIONS32 = [
""" + sec_js + """
];
const SECTIONS = SECTIONS32;""")

# ---- 第32课纯函数体检（测试真跑）----
rep("""// ---- 第 31 课：Blender Python 脚本（纯函数，测试真跑）----""",
"""// ---- 第 32 课：头和脖子瘦一圈、头顶去尖（纯函数，测试真跑）----
function head32Metrics() {
  const widthAt = (S, y) => 2 * sectionAt(y, S)[1];
  const depthAt = (S, y) => sectionAt(y, S)[2] + sectionAt(y, S)[3];
  let lowerSame = true;
  for (let i = 0; i < 8; i++) {  // y<=0.34 身体逐字相同
    if (JSON.stringify(SECTIONS32[i]) !== JSON.stringify(SECTIONS24[i]))
      lowerSame = false;
  }
  // 头顶轮廓最大转角（每0.02一采样，锥子尖就来自这一折）
  const crownTurn = (S) => {
    const pts = [];
    for (let i = 0; i <= 16; i++) {
      const y = 1.14 + i * 0.02;
      pts.push([sectionAt(y, S)[1], y]);
    }
    let worst = 0;
    for (let i = 1; i < pts.length - 1; i++) {
      const a = [pts[i][0] - pts[i-1][0], pts[i][1] - pts[i-1][1]];
      const b = [pts[i+1][0] - pts[i][0], pts[i+1][1] - pts[i][1]];
      const cos = (a[0]*b[0] + a[1]*b[1])
        / (Math.hypot(...a) * Math.hypot(...b));
      worst = Math.max(worst,
        Math.acos(Math.max(-1, Math.min(1, cos))) * 180 / Math.PI);
    }
    return worst;
  };
  // 头顶以上半宽一路单调收细（不许鼓包/折角）
  let crownMono = true;
  for (let y = 0.82; y < 1.46; y += 0.01) {
    if (sectionAt(y + 0.01, SECTIONS32)[1]
        > sectionAt(y, SECTIONS32)[1] + 1e-9) crownMono = false;
  }
  return {
    lowerBodySame: lowerSame, crownMono,
    neckWidth31: widthAt(SECTIONS24, 0.66),
    neckWidth32: widthAt(SECTIONS32, 0.66),
    headWidth31: widthAt(SECTIONS24, EYE.y),
    headWidth32: widthAt(SECTIONS32, EYE.y),
    headDepth31: depthAt(SECTIONS24, EYE.y),
    headDepth32: depthAt(SECTIONS32, EYE.y),
    chestWidth31: widthAt(SECTIONS24, 0.46),
    chestWidth32: widthAt(SECTIONS32, 0.46),
    crownRx31: sectionAt(1.44, SECTIONS24)[1],
    crownRx32: sectionAt(1.44, SECTIONS32)[1],
    crownTurn31: crownTurn(SECTIONS24),
    crownTurn32: crownTurn(SECTIONS32),
    top31: SECTIONS24[SECTIONS24.length - 1][0],
    top32: SECTIONS32[SECTIONS32.length - 1][0],
    eyeX: EYE.x, eyeY: EYE.y, eyeR: FACE.eyeR,
    eyeSurfaceZ31: surfaceZ(EYE.y, EYE.x, SECTIONS24),
    eyeSurfaceZ32: surfaceZ(EYE.y, EYE.x, SECTIONS32),
    throat32: Math.min(...Array.from({length: 21}, (_, i) =>
      sideProfile(0.58 + i * 0.01, SECTIONS32).frontZ)),
    chestFront32: sideProfile(0.46, SECTIONS32).frontZ,
    faceFront32: sideProfile(0.90, SECTIONS32).frontZ,
  };
}
// ---- 第 31 课：Blender Python 脚本（纯函数，测试真跑）----""")

# blender31Metrics 的身体高随新头顶更新（1.465-(-1.28)=2.745）
rep("bodyHeight: 1.46 - (-1.28), bodyWidth: 2 * maxRx,",
    "bodyHeight: 1.465 - (-1.28), bodyWidth: 2 * maxRx,")

# ---- 对比用旧头整身（第31课截面，默认隐藏）----
rep("""const body = new THREE.Mesh(loftGeometry(), MAT.body);
frog.add(body);""",
"""const body = new THREE.Mesh(loftGeometry(), MAT.body);
frog.add(body);
// 第 32 课对比：第 31 课截面的整身（y<=0.34 相同，只差头和脖子），默认隐藏
const body31 = new THREE.Mesh(loftGeometry(SECTIONS24), MAT.body);
body31.visible = false;
frog.add(body31);""")

# ---- 对比开关：新头 / 第31课的头（眼嘴随表面贴合一起挪）----
rep("""function applyHead24(isNew) {
  body.visible = isNew;""",
"""function applyHead24(isNew) {
  body.visible = false;
  body31.visible = isNew;""")
rep("""document.getElementById('btnHead24').addEventListener('click', () => applyHead24(true));""",
"""document.getElementById('btnHead24').addEventListener('click', () => applyHead24(true));

// 对比开关（第 32 课）：第31课的头 / 新头（瘦一圈、头顶圆）之间换。
// 只换头和脖子截面；眼睛/喙大小位置不动，只按新旧头表面差挪 z 贴合；
// 腹部、手臂、腿脚、材质、姿势不动，同角度看修改前后。
function applyHead32(isNew) {
  body.visible = isNew;
  body31.visible = !isNew;
  body23.visible = false;
  body21.visible = false;
  for (const e of eyes) e.visible = true;
  for (const e of eyes23) e.visible = false;
  beak.visible = true;
  beak23.visible = false;
  const S = isNew ? SECTIONS32 : SECTIONS24;
  for (const e of eyes)
    e.position.z = surfaceZ(EYE.y, EYE.x, S) - FACE.eyeSink;
  beak.position.z = surfaceZ(FACE.beakY, 0, S)
    - surfaceZ(FACE.beakY, 0, SECTIONS32);
  mouth.position.set(0, 0.765, surfaceZ(0.765, 0, S) - 0.04);
}
document.getElementById('btnHead31').addEventListener('click', () => applyHead32(false));
document.getElementById('btnHead32').addEventListener('click', () => applyHead32(true));""")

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
(here / "naiwa-3d-32.html").write_text(single, encoding="utf-8")
print("single built", len(single))
