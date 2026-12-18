import pathlib, re
here = pathlib.Path(__file__).parent
prev = here.parent / "lesson-20261218-naiwa-lesson-32"
p = here / "naiwa-lesson-33.html"
# 每次从第32课源页面重建，保证可复现；只改头顶平一点+后脑连接自然
s = (prev / "naiwa-lesson-32.html").read_text(encoding="utf-8")

def rep(old, new, n=1):
    global s
    assert old in s, old[:200]
    s = s.replace(old, new, n)

# ---- 第33课截面（与下面 JS 里 SECTIONS33 同数）----
# y<=0.46 与第32课逐字相同；0.58~1.22 只改 back 一列（后脑背线），
# rx/front/cz 不动，所以脸、眼睛、嘴、头宽、喉下凹陷全不变；
# 1.30 起头顶压平：顶高 1.465->1.450、近顶更宽，平缓平弧不是平切。
SECTIONS33 = [
    [-1.28, 0.03, 0.03, 0.03, -0.04],
    [-1.26, 0.24, 0.22, 0.25, -0.04],
    [-1.20, 0.44, 0.40, 0.46, -0.03],
    [-1.02, 0.74, 0.66, 0.74, 0.00],
    [-0.72, 0.94, 0.90, 0.82, 0.02],
    [-0.36, 0.98, 0.99, 0.80, 0.04],
    [0.00, 0.92, 0.94, 0.76, 0.04],
    [0.34, 0.80, 0.77, 0.70, 0.04],
    [0.46, 0.705, 0.645, 0.625, 0.055],
    [0.58, 0.575, 0.545, 0.568, 0.060],
    [0.66, 0.500, 0.505, 0.541, 0.075],
    [0.74, 0.465, 0.490, 0.529, 0.105],
    [0.82, 0.455, 0.495, 0.527, 0.145],
    [0.90, 0.438, 0.495, 0.515, 0.175],
    [0.98, 0.425, 0.482, 0.488, 0.190],
    [1.06, 0.393, 0.460, 0.451, 0.195],
    [1.14, 0.362, 0.420, 0.404, 0.190],
    [1.22, 0.322, 0.368, 0.350, 0.180],
    [1.30, 0.285, 0.318, 0.289, 0.165],
    [1.36, 0.252, 0.278, 0.248, 0.155],
    [1.405, 0.200, 0.215, 0.190, 0.148],
    [1.43, 0.140, 0.148, 0.132, 0.145],
    [1.445, 0.075, 0.080, 0.075, 0.145],
    [1.45, 0.03, 0.03, 0.03, 0.145],
]

# ---- Blender 脚本同步新截面 ----
blender = (prev / "naiwa_blender.py").read_text(encoding="utf-8")
blender = blender.replace(
    "# 奶蛙建模第 32 课：头和脖子再瘦一圈、头顶去尖（Blender 脚本同步）",
    "# 奶蛙建模第 33 课：头顶平一点、后脑与身体连接自然（Blender 脚本同步）", 1)
blender = blender.replace(
    "# （第32课身体截面、第28课黄色、腹部贴面、环抱手臂、眼位）",
    "# （第33课身体截面、第28课黄色、腹部贴面、环抱手臂、眼位）", 1)
blender = blender.replace(
    "# ---- 与网页版同一套参数（第32课截面 / 第28课颜色 / 眼位）----",
    "# ---- 与网页版同一套参数（第33课截面 / 第28课颜色 / 眼位）----", 1)
sec_py = "SECTIONS = [\n" + "".join(
    "    [%s],\n" % ", ".join(repr(v) for v in row)
    for row in SECTIONS33) + "]"
blender, n = re.subn(r"SECTIONS = \[.*?\n\]", sec_py, blender,
                     count=1, flags=re.S)
assert n == 1
(here / "naiwa_blender.py").write_text(blender, encoding="utf-8")

# ---- 页面标题/说明/按钮 ----
rep("<title>奶蛙建模第 32 课：头和脖子再瘦一圈、头顶去尖</title>",
    "<title>奶蛙建模第 33 课：头顶平一点、后脑连接自然</title>")
rep("<h1>奶蛙建模第 32 课：头和脖子再瘦一圈、头顶去尖</h1>",
    "<h1>奶蛙建模第 33 课：头顶平一点、后脑连接自然</h1>")
lines = s.split("\n")
for i, l in enumerate(lines):
    if l.startswith("<p>子俊张 2026-12-18 07:44"):
        lines[i] = ("<p>子俊张 2026-12-18 08:02 附参考图反馈：头顶可以平一点，"
          "后脑勺和身体连接自然一点。这一课只改这两处，其他不用变——"
          "第32课瘦下来的头和脖子、眼睛、嘴、身体、腹部贴面、双臂环抱、"
          "手指、脚、黄色、着色器、拖拽跟手、相机视角全部保留。"
          "先量第32课：后脑背线斜率从脖子约0.7一路掉到头后约0.33、"
          "到头顶又猛地收，背线先陡后平再陡，就是连接不自然的折感。"
          "做法：脸和头宽一字不动，只把后脑那一列截面往后补一点"
          "（约0.02~0.04），让后脑到背部变成一条斜率约0.52的连续长弧"
          "滑下去；头顶压低一点（顶高约1.465降到约1.450）、近顶更宽，"
          "是平缓的平弧、不是平切一刀。点下面按钮可以切回第32课的头对比。"
          "点身体仰头大笑，拖身体单侧拉伸，拖空白旋转，滚轮缩放。</p>")
s = "\n".join(lines)
rep('<button id="btnHead31"',
    '<button id="btnHead32v" type="button">第32课的头（头顶高、后脑有折）</button> '
    '<button id="btnHead33" type="button">新头（头顶平、后脑连背）</button> '
    '<button id="btnHead31"', 1)
rep('<button id="btnHead32" type="button">新头（瘦一圈、头顶圆）</button>',
    '<button id="btnHead32" type="button">第32课新头（瘦一圈、头顶圆）</button>')

# ---- 嵌入的 Blender 脚本换成同步后的版本 ----
old_embedded = s.split('id="blender31src">\n')[1].split("</script>")[0]
assert "</script>" not in blender
s = s.replace(old_embedded, blender, 1)

# ---- SECTIONS33 定义 + 当前截面切换 ----
sec_js = "\n".join(
    "  [%6.3f, %5.3f, %5.3f, %5.3f, %6.3f]," % tuple(row)
    for row in SECTIONS33)
rep("const SECTIONS = SECTIONS32;",
"""// ---- 第 33 课：头顶平一点、后脑与身体连接自然（2026-12-18 08:02 反馈）----
// 子俊张附参考图：头顶平一点（平缓平弧，不是尖也不是高圆顶），
// 后脑勺和身体连接自然一点（后脑到背一条连续长弧，不要折角/台阶）。
// 只改这两处，其他不用变。
// 量第32课背线（backZ=cz-back）：斜率 dz/dy 从脖子约0.70一路掉到
// 头后约0.33、头顶再猛收，背线先陡、后平、再陡，中间鼓出一截
// 近乎竖直的后脑，这就是连接不自然的折感；参考图后脑到背是
// 一条斜率大致均匀的长斜坡，头顶是平缓长弧。
// 做法（几何修改）：
// 1) y<=0.46 逐字不动；0.58~1.22 只改 back 一列、往后补约0.02~0.04，
//    rx/front/cz 不动——脸、眼睛、嘴、头宽、喉下凹陷全不变，
//    背线斜率收成约0.52 上下的一条连续长弧滑进背部；
// 2) 头顶压平：顶高 1.465->1.450，1.30 起截面更宽（y=1.43 半宽
//    约0.14），弧线平缓地弯过去收尾，是平弧不是平切、没有尖点。
const SECTIONS33 = [
""" + sec_js + """
];
const SECTIONS = SECTIONS33;""")

# ---- 第33课纯函数体检（测试真跑）----
rep("""// ---- 第 32 课：头和脖子瘦一圈、头顶去尖（纯函数，测试真跑）----""",
"""// ---- 第 33 课：头顶平一点、后脑连接自然（纯函数，测试真跑）----
function head33Metrics() {
  const backZ = (S, y) => { const r = sectionAt(y, S); return r[4] - r[3]; };
  const frontZ = (S, y) => { const r = sectionAt(y, S); return r[4] + r[2]; };
  // 背线斜率范围（脖子到头后）：越窄越是一条均匀长弧、没有折
  const slopeRange = (S) => {
    let lo = Infinity, hi = -Infinity;
    for (let y = 0.62; y <= 1.18; y += 0.02) {
      const sl = (backZ(S, y + 0.02) - backZ(S, y)) / 0.02;
      lo = Math.min(lo, sl); hi = Math.max(hi, sl);
    }
    return [lo, hi];
  };
  let lowerSame = true;
  for (let i = 0; i < 9; i++) {  // y<=0.46 逐字相同
    if (JSON.stringify(SECTIONS33[i]) !== JSON.stringify(SECTIONS32[i]))
      lowerSame = false;
  }
  // 0.58~1.22 脸侧（rx/front/cz）逐字相同，只动 back
  let faceSame = true;
  for (let i = 9; i <= 17; i++) {
    for (const k of [0, 1, 2, 4])
      if (SECTIONS33[i][k] !== SECTIONS32[i][k]) faceSame = false;
  }
  let crownMono = true;
  for (let y = 0.82; y < 1.44; y += 0.01) {
    if (sectionAt(y + 0.01, SECTIONS33)[1]
        > sectionAt(y, SECTIONS33)[1] + 1e-9) crownMono = false;
  }
  const [lo32, hi32] = slopeRange(SECTIONS32);
  const [lo33, hi33] = slopeRange(SECTIONS33);
  return {
    lowerSame, faceSame, crownMono,
    top32: SECTIONS32[SECTIONS32.length - 1][0],
    top33: SECTIONS33[SECTIONS33.length - 1][0],
    crownRx32: sectionAt(1.445, SECTIONS32)[1],
    crownRx33: sectionAt(1.43, SECTIONS33)[1],
    slopeLo32: lo32, slopeHi32: hi32, slopeLo33: lo33, slopeHi33: hi33,
    backNeck32: backZ(SECTIONS32, 0.82), backNeck33: backZ(SECTIONS33, 0.82),
    backHead32: backZ(SECTIONS32, 1.06), backHead33: backZ(SECTIONS33, 1.06),
    frontEye32: frontZ(SECTIONS32, EYE.y),
    frontEye33: frontZ(SECTIONS33, EYE.y),
    eyeSurfaceZ32: surfaceZ(EYE.y, EYE.x, SECTIONS32),
    eyeSurfaceZ33: surfaceZ(EYE.y, EYE.x, SECTIONS33),
    headWidth33: 2 * sectionAt(EYE.y, SECTIONS33)[1],
    eyeX: EYE.x, eyeY: EYE.y, eyeR: FACE.eyeR,
  };
}
// ---- 第 32 课：头和脖子瘦一圈、头顶去尖（纯函数，测试真跑）----""")

# blender31Metrics 的身体高随新头顶更新（1.45-(-1.28)=2.73）
rep("bodyHeight: 1.465 - (-1.28), bodyWidth: 2 * maxRx,",
    "bodyHeight: 1.45 - (-1.28), bodyWidth: 2 * maxRx,")

# ---- 对比用旧头整身（第32课截面，默认隐藏）----
rep("""const body = new THREE.Mesh(loftGeometry(), MAT.body);
frog.add(body);""",
"""const body = new THREE.Mesh(loftGeometry(), MAT.body);
frog.add(body);
// 第 33 课对比：第 32 课截面的整身（只差头顶和后脑背线），默认隐藏
const body32 = new THREE.Mesh(loftGeometry(SECTIONS32), MAT.body);
body32.visible = false;
frog.add(body32);""")

# ---- 旧对比开关别把第33课整身和第32课整身叠在一起 ----
rep("""function applyHead24(isNew) {
  body.visible = false;
  body31.visible = isNew;""",
"""function applyHead24(isNew) {
  body.visible = false;
  body32.visible = false;
  body31.visible = isNew;""")
rep("""function applyHead32(isNew) {
  body.visible = isNew;
  body31.visible = !isNew;""",
"""function applyHead32(isNew) {
  body.visible = false;
  body32.visible = isNew;
  body31.visible = !isNew;""")

# ---- 对比开关：第33课新头 / 第32课的头（眼嘴表面不变，只换整身）----
rep("""document.getElementById('btnHead32').addEventListener('click', () => applyHead32(true));""",
"""document.getElementById('btnHead32').addEventListener('click', () => applyHead32(true));

// 对比开关（第 33 课）：第32课的头 / 新头（头顶平、后脑连背）之间换。
// 脸侧截面没动，眼睛/喙/嘴位置原样贴合，只换整身看头顶和后脑。
function applyHead33(isNew) {
  body.visible = isNew;
  body32.visible = !isNew;
  body31.visible = false;
  body23.visible = false;
  body21.visible = false;
  for (const e of eyes) e.visible = true;
  for (const e of eyes23) e.visible = false;
  beak.visible = true;
  beak23.visible = false;
  const S = isNew ? SECTIONS33 : SECTIONS32;
  for (const e of eyes)
    e.position.z = surfaceZ(EYE.y, EYE.x, S) - FACE.eyeSink;
  beak.position.z = surfaceZ(FACE.beakY, 0, S)
    - surfaceZ(FACE.beakY, 0, SECTIONS32);
  mouth.position.set(0, 0.765, surfaceZ(0.765, 0, S) - 0.04);
}
document.getElementById('btnHead32v').addEventListener('click', () => applyHead33(false));
document.getElementById('btnHead33').addEventListener('click', () => applyHead33(true));""")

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
(here / "naiwa-3d-33.html").write_text(single, encoding="utf-8")
print("single built", len(single))
