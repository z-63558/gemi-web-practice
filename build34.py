import pathlib, re
here = pathlib.Path(__file__).parent
prev = here.parent / "lesson-20261218-naiwa-lesson-33"
p = here / "naiwa-lesson-34.html"
# 每次从第33课源页面重建，保证可复现；只改顶高再低约两指宽
# + 头顶与后脑勺/额头连接缓和
s = (prev / "naiwa-lesson-33.html").read_text(encoding="utf-8")

def rep(old, new, n=1):
    global s
    assert old in s, old[:200]
    s = s.replace(old, new, n)

# ---- 第34课截面（与下面 JS 里 SECTIONS34 同数）----
# y<=1.06 与第33课逐字相同（眼睛/嘴/脸/脖子/身体全不变）；
# 1.06 以上按平滑曲线 (1-u^2.5)^0.65 重新排截面：
# 顶高 1.450 -> 1.380（再低 0.07，约两指宽的可见量），
# 额头/后脑/侧面三条轮廓的最大转角都比第33课小，连接更缓和。
SECTIONS34 = [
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
    [1.11, 0.388, 0.454, 0.445, 0.193],
    [1.16, 0.380, 0.445, 0.436, 0.186],
    [1.21, 0.357, 0.417, 0.409, 0.178],
    [1.26, 0.316, 0.368, 0.361, 0.169],
    [1.30, 0.265, 0.309, 0.303, 0.163],
    [1.335, 0.201, 0.233, 0.229, 0.159],
    [1.36, 0.135, 0.155, 0.152, 0.157],
    [1.374, 0.079, 0.088, 0.087, 0.157],
    [1.38, 0.03, 0.03, 0.03, 0.157],
]

# ---- Blender 脚本同步新截面 ----
blender = (prev / "naiwa_blender.py").read_text(encoding="utf-8")
blender = blender.replace(
    "# 奶蛙建模第 33 课：头顶平一点、后脑与身体连接自然（Blender 脚本同步）",
    "# 奶蛙建模第 34 课：顶高再低约两指宽、头顶连接缓和（Blender 脚本同步）", 1)
blender = blender.replace(
    "# （第33课身体截面、第28课黄色、腹部贴面、环抱手臂、眼位）",
    "# （第34课身体截面、第28课黄色、腹部贴面、环抱手臂、眼位）", 1)
blender = blender.replace(
    "# ---- 与网页版同一套参数（第33课截面 / 第28课颜色 / 眼位）----",
    "# ---- 与网页版同一套参数（第34课截面 / 第28课颜色 / 眼位）----", 1)
sec_py = "SECTIONS = [\n" + "".join(
    "    [%s],\n" % ", ".join(repr(v) for v in row)
    for row in SECTIONS34) + "]"
blender, n = re.subn(r"SECTIONS = \[.*?\n\]", sec_py, blender,
                     count=1, flags=re.S)
assert n == 1
(here / "naiwa_blender.py").write_text(blender, encoding="utf-8")

# ---- 页面标题/说明/按钮 ----
rep("<title>奶蛙建模第 33 课：头顶平一点、后脑连接自然</title>",
    "<title>奶蛙建模第 34 课：顶高再低约两指宽、头顶连接缓和</title>")
rep("<h1>奶蛙建模第 33 课：头顶平一点、后脑连接自然</h1>",
    "<h1>奶蛙建模第 34 课：顶高再低约两指宽、头顶连接缓和</h1>")
lines = s.split("\n")
for i, l in enumerate(lines):
    if l.startswith("<p>子俊张 2026-12-18 08:02"):
        lines[i] = ("<p>子俊张 2026-12-18 08:18 反馈：顶高再低一点，"
          "约两指宽；头顶与后脑勺、额头的连接处再优化缓和一点。"
          "这一课基于第33课只改这两处，其他不用变——眼睛、嘴、脸、"
          "脖子、身体、腹部贴面、双臂环抱、手指、脚、黄色、着色器、"
          "拖拽跟手、相机视角全部保留。做法：眼睛以上（y=1.06）以下"
          "截面一字不动，只把头顶那段按一条平滑曲线重新排：顶高约"
          "1.450降到约1.380（低约0.07），额头、后脑、侧面三条轮廓"
          "转弯的最大角度都比第33课小，过渡更缓和、没有折角，"
          "也不是平切一刀。点下面按钮可以切回第33课的头对比。"
          "点身体仰头大笑，拖身体单侧拉伸，拖空白旋转，滚轮缩放。</p>")
s = "\n".join(lines)
rep('<button id="btnHead32v"',
    '<button id="btnHead33v" type="button">第33课的头（顶高一点）</button> '
    '<button id="btnHead34" type="button">新头（顶低约两指、连接缓和）</button> '
    '<button id="btnHead32v"', 1)
rep('<button id="btnHead33" type="button">新头（头顶平、后脑连背）</button>',
    '<button id="btnHead33" type="button">第33课新头（头顶平、后脑连背）</button>')

# ---- 嵌入的 Blender 脚本换成同步后的版本 ----
old_embedded = s.split('id="blender31src">\n')[1].split("</script>")[0]
assert "</script>" not in blender
s = s.replace(old_embedded, blender, 1)

# ---- SECTIONS34 定义 + 当前截面切换 ----
sec_js = "\n".join(
    "  [%6.3f, %5.3f, %5.3f, %5.3f, %6.3f]," % tuple(row)
    for row in SECTIONS34)
rep("const SECTIONS = SECTIONS33;",
"""// ---- 第 34 课：顶高再低约两指宽、头顶连接缓和（2026-12-18 08:18 反馈）----
// 子俊张：顶高再低一点约两指宽；头顶与后脑勺、额头的连接处
// 再优化缓和一点。只改这两处，其他不用变，基于第33课。
// 做法（几何修改）：y<=1.06 截面逐字不动（眼睛/嘴/脸/脖子/身体
// 全不变）；1.06 以上按平滑曲线 f=(1-u^2.5)^0.65 重新排截面
// （u 为从 1.06 到顶高的归一化高度），顶高 1.450->1.380，
// 低 0.07 约两指宽的可见量。曲线在下端斜率接近现有额头/后脑
// 走向、上端平缓收尾，额头/后脑/侧面三条轮廓的最大转角
// 都比第33课小（约 8~9 度 -> 约 7.6~8.9 度），连接更缓和，
// 不是把顶平切一刀、也没有尖点。
const SECTIONS34 = [
""" + sec_js + """
];
const SECTIONS = SECTIONS34;""")

# ---- 第34课纯函数体检（测试真跑）----
rep("""// ---- 第 33 课：头顶平一点、后脑连接自然（纯函数，测试真跑）----""",
"""// ---- 第 34 课：顶高再低、头顶连接缓和（纯函数，测试真跑）----
function head34Metrics() {
  // 轮廓最大转角（度）：每 0.002 取一点，越小过渡越缓和
  const maxTurn = (S, pick) => {
    const pts = [];
    for (let y = 0.90; y <= S[S.length - 1][0] - 0.001; y += 0.002)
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
  for (let i = 0; i < 16; i++) {  // y<=1.06 逐字相同
    if (JSON.stringify(SECTIONS34[i]) !== JSON.stringify(SECTIONS33[i]))
      lowerSame = false;
  }
  let crownMono = true;
  for (let y = 0.82; y < 1.37; y += 0.01) {
    if (sectionAt(y + 0.01, SECTIONS34)[1]
        > sectionAt(y, SECTIONS34)[1] + 1e-9) crownMono = false;
  }
  return {
    lowerSame, crownMono,
    top33: SECTIONS33[SECTIONS33.length - 1][0],
    top34: SECTIONS34[SECTIONS34.length - 1][0],
    turnRx33: maxTurn(SECTIONS33, (r) => r[1]),
    turnRx34: maxTurn(SECTIONS34, (r) => r[1]),
    turnFront33: maxTurn(SECTIONS33, (r) => r[4] + r[2]),
    turnFront34: maxTurn(SECTIONS34, (r) => r[4] + r[2]),
    turnBack33: maxTurn(SECTIONS33, (r) => r[4] - r[3]),
    turnBack34: maxTurn(SECTIONS34, (r) => r[4] - r[3]),
    crownRx34: sectionAt(1.36, SECTIONS34)[1],
    eyeSurfaceZ33: surfaceZ(EYE.y, EYE.x, SECTIONS33),
    eyeSurfaceZ34: surfaceZ(EYE.y, EYE.x, SECTIONS34),
    headWidth34: 2 * sectionAt(EYE.y, SECTIONS34)[1],
    eyeX: EYE.x, eyeY: EYE.y, eyeR: FACE.eyeR,
  };
}
// ---- 第 33 课：头顶平一点、后脑连接自然（纯函数，测试真跑）----""")

# blender31Metrics 的身体高随新头顶更新（1.38-(-1.28)=2.66）
rep("bodyHeight: 1.45 - (-1.28), bodyWidth: 2 * maxRx,",
    "bodyHeight: 1.38 - (-1.28), bodyWidth: 2 * maxRx,")

# ---- 对比用旧头整身（第33课截面，默认隐藏）----
rep("""const body = new THREE.Mesh(loftGeometry(), MAT.body);
frog.add(body);""",
"""const body = new THREE.Mesh(loftGeometry(), MAT.body);
frog.add(body);
// 第 34 课对比：第 33 课截面的整身（只差头顶高度和连接），默认隐藏
const body33 = new THREE.Mesh(loftGeometry(SECTIONS33), MAT.body);
body33.visible = false;
frog.add(body33);""")

# ---- 旧对比开关别把整身叠在一起 ----
rep("""function applyHead24(isNew) {
  body.visible = false;
  body32.visible = false;""",
"""function applyHead24(isNew) {
  body.visible = false;
  body33.visible = false;
  body32.visible = false;""")
rep("""function applyHead32(isNew) {
  body.visible = false;
  body32.visible = isNew;""",
"""function applyHead32(isNew) {
  body.visible = false;
  body33.visible = false;
  body32.visible = isNew;""")
rep("""function applyHead33(isNew) {
  body.visible = isNew;
  body32.visible = !isNew;""",
"""function applyHead33(isNew) {
  body.visible = false;
  body33.visible = isNew;
  body32.visible = !isNew;""")

# ---- 对比开关：第34课新头 / 第33课的头（眼嘴表面不变，只换整身）----
rep("""document.getElementById('btnHead33').addEventListener('click', () => applyHead33(true));""",
"""document.getElementById('btnHead33').addEventListener('click', () => applyHead33(true));

// 对比开关（第 34 课）：第33课的头 / 新头（顶低约两指、连接缓和）。
// 眼睛以下截面没动，眼睛/喙/嘴位置原样贴合，只换整身看头顶。
function applyHead34(isNew) {
  body.visible = isNew;
  body33.visible = !isNew;
  body32.visible = false;
  body31.visible = false;
  body23.visible = false;
  body21.visible = false;
  for (const e of eyes) e.visible = true;
  for (const e of eyes23) e.visible = false;
  beak.visible = true;
  beak23.visible = false;
  const S = isNew ? SECTIONS34 : SECTIONS33;
  for (const e of eyes)
    e.position.z = surfaceZ(EYE.y, EYE.x, S) - FACE.eyeSink;
  beak.position.z = surfaceZ(FACE.beakY, 0, S)
    - surfaceZ(FACE.beakY, 0, SECTIONS33);
  mouth.position.set(0, 0.765, surfaceZ(0.765, 0, S) - 0.04);
}
document.getElementById('btnHead33v').addEventListener('click', () => applyHead34(false));
document.getElementById('btnHead34').addEventListener('click', () => applyHead34(true));""")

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
(here / "naiwa-3d-34.html").write_text(single, encoding="utf-8")
print("single built", len(single))
