import pathlib, re
here = pathlib.Path(__file__).parent
prev = here.parent / "lesson-20261218-naiwa-lesson-34"
p = here / "naiwa-lesson-35.html"
# 每次从第34课源页面重建，保证可复现；只改头部几何/五官/法线
s = (prev / "naiwa-lesson-34.html").read_text(encoding="utf-8")

def rep(old, new, n=1):
    global s
    assert old in s, old[:200]
    s = s.replace(old, new, n)

# ---- 第35课截面（与下面 JS 里 SECTIONS35 同数）----
# y<=0.46 与第34课逐字相同（身体/腹部/手臂/腿脚全不变）；
# 0.58 以上重排成圆润饱满蛋形：顶高 1.380 回到 1.455，
# 头顶连续圆弧（不是第33-34课压出的平顶、也不是尖顶），
# 前额斜率一路渐变向嘴收窄，后脑长弧滑进颈背。
SECTIONS35 = [
    [-1.280, 0.030, 0.030, 0.030, -0.040],
    [-1.260, 0.240, 0.220, 0.250, -0.040],
    [-1.200, 0.440, 0.400, 0.460, -0.030],
    [-1.020, 0.740, 0.660, 0.740,  0.000],
    [-0.720, 0.940, 0.900, 0.820,  0.020],
    [-0.360, 0.980, 0.990, 0.800,  0.040],
    [ 0.000, 0.920, 0.940, 0.760,  0.040],
    [ 0.340, 0.800, 0.770, 0.700,  0.040],
    [ 0.460, 0.705, 0.645, 0.625,  0.055],
    [ 0.580, 0.575, 0.540, 0.560,  0.062],
    [ 0.660, 0.502, 0.500, 0.535,  0.078],
    [ 0.740, 0.468, 0.488, 0.525,  0.108],
    [ 0.820, 0.458, 0.495, 0.522,  0.148],
    [ 0.900, 0.442, 0.498, 0.512,  0.176],
    [ 0.980, 0.428, 0.488, 0.490,  0.192],
    [ 1.060, 0.408, 0.470, 0.464,  0.198],
    [ 1.140, 0.382, 0.446, 0.438,  0.198],
    [ 1.220, 0.346, 0.412, 0.406,  0.195],
    [ 1.300, 0.298, 0.366, 0.362,  0.190],
    [ 1.370, 0.238, 0.308, 0.306,  0.185],
    [ 1.415, 0.168, 0.238, 0.238,  0.181],
    [ 1.440, 0.095, 0.150, 0.152,  0.178],
    [ 1.455, 0.030, 0.045, 0.050,  0.177],
]

# ---- Blender 脚本同步：新截面 + 切线连续插值 + 眼睛减凸出 + 喙弱化 ----
blender = (prev / "naiwa_blender.py").read_text(encoding="utf-8")
blender = blender.replace(
    "# 奶蛙建模第 34 课：顶高再低约两指宽、头顶连接缓和（Blender 脚本同步）",
    "# 奶蛙建模第 35 课：头部几何修正——蛋形圆弧、眼睛嵌入、嘴细缝、消横向环带（Blender 脚本同步）", 1)
blender = blender.replace(
    "# （第34课身体截面、第28课黄色、腹部贴面、环抱手臂、眼位）",
    "# （第35课身体截面、第28课黄色、腹部贴面、环抱手臂、眼位）", 1)
blender = blender.replace(
    "# ---- 与网页版同一套参数（第34课截面 / 第28课颜色 / 眼位）----",
    "# ---- 与网页版同一套参数（第35课截面 / 第28课颜色 / 眼位）----", 1)
sec_py = "SECTIONS = [\n" + "".join(
    "    [%s],\n" % ", ".join(repr(v) for v in row)
    for row in SECTIONS35) + "]"
blender, n = re.subn(r"SECTIONS = \[.*?\n\]", sec_py, blender,
                     count=1, flags=re.S)
assert n == 1
# section_at 换成切线连续 Hermite（与网页版同公式，消横向环带）
old_sec = blender.split("def section_at")[1].split("\n\n\ndef section_point")[0]
new_sec = '''(y, sections=SECTIONS):
    """切线连续 Hermite 插值取任意高度截面（与网页版同公式）。

    第35课修正：旧 Catmull-Rom 写法在控制层间距变化处斜率
    跳变（头顶一带转角约12度），明暗在每层控制截面处断一圈，
    就是横向环状分界。新写法切线用相邻控制点差分除以高度差，
    斜率在控制层两侧连续，曲率一路渐变。
    """
    s = sections
    if y <= s[0][0]:
        return list(s[0])
    if y >= s[-1][0]:
        return list(s[-1])
    i = 0
    while y > s[i + 1][0]:
        i += 1
    p0, p1 = s[max(0, i - 1)], s[i]
    p2, p3 = s[min(len(s) - 1, i + 1)], s[min(len(s) - 1, i + 2)]
    h = p2[0] - p1[0]
    u = (y - p1[0]) / h
    out = [y]
    for k in range(1, 5):
        m1 = (p2[k] - p0[k]) / (p2[0] - p0[0])
        m2 = (p3[k] - p1[k]) / (p3[0] - p1[0])
        v = ((2 * u ** 3 - 3 * u ** 2 + 1) * p1[k]
             + (u ** 3 - 2 * u ** 2 + u) * h * m1
             + (-2 * u ** 3 + 3 * u ** 2) * p2[k]
             + (u ** 3 - u ** 2) * h * m2)
        out.append(max(0.02, v) if k < 4 else v)
    return out'''
blender = blender.replace("def section_at" + old_sec,
                          "def section_at" + new_sec, 1)
# 眼睛大小不变、减少凸出深度；喙再弱化
blender = blender.replace(
    '    iris = ellipsoid_mesh((x, y, z - 0.01),\n'
    '                          (EYE["iris_r"], EYE["iris_r"], 0.055))\n'
    '    pupil = ellipsoid_mesh((x, y, z + 0.028),\n'
    '                           (EYE["pupil_r"], EYE["pupil_r"], 0.03))',
    '    iris = ellipsoid_mesh((x, y, z - 0.014),\n'
    '                          (EYE["iris_r"], EYE["iris_r"], 0.038))\n'
    '    pupil = ellipsoid_mesh((x, y, z + 0.012),\n'
    '                           (EYE["pupil_r"], EYE["pupil_r"], 0.022))', 1)
blender = blender.replace(
    '    return ellipsoid_mesh((0.0, y, surface_z(y, 0) - 0.005),\n'
    '                          (0.064, 0.027, 0.032))',
    '    return ellipsoid_mesh((0.0, y, surface_z(y, 0) - 0.008),\n'
    '                          (0.052, 0.020, 0.020))', 1)
(here / "naiwa_blender.py").write_text(blender, encoding="utf-8")

# ---- 页面标题/说明/按钮 ----
rep("<title>奶蛙建模第 34 课：顶高再低约两指宽、头顶连接缓和</title>",
    "<title>奶蛙建模第 35 课：头部几何修正（蛋形圆弧、眼睛嵌入、嘴细缝、消横向环带）</title>")
rep("<h1>奶蛙建模第 34 课：顶高再低约两指宽、头顶连接缓和</h1>",
    "<h1>奶蛙建模第 35 课：头部几何修正（蛋形圆弧、眼睛嵌入、嘴细缝、消横向环带）</h1>")
lines = s.split("\n")
for i, l in enumerate(lines):
    if l.startswith("<p>子俊张 2026-12-18 08:18"):
        lines[i] = ("<p>子俊张 2026-12-18 08:32 头部几何修正详细要求"
          "（附参考图）：基于第34课只改头部，身体、腹部、手臂、腿脚、"
          "站姿、颜色、材质、相机、灯光全不动。先分析再改：旧头顶被"
          "第33-34课压成平顶（额头斜率从近竖直猛折到约-2.4）；眼睛"
          "瞳孔前面凸出脸面约0.011；喙伸出约0.032还是个小三角；"
          "横向环状明暗分界查到两个根源——截面插值在控制层间距变化处"
          "斜率跳变（转角约12度），加上法线按面平均、接缝处重复顶点"
          "法线不一致。这一课：头恢复圆润饱满蛋形、头顶连续圆弧、"
          "前额向嘴自然收窄、后脑长弧进颈背；眼睛大小不变、只压薄"
          "深度自然嵌入、绿眼圈变薄；喙大幅弱化成贴脸的水平细缝；"
          "插值换切线连续公式、法线改曲面偏导解析法线，明暗一路"
          "渐变没有环带。点下面按钮可切回第34课的头对比。"
          "点身体仰头大笑，拖身体单侧拉伸，拖空白旋转，滚轮缩放。</p>")
s = "\n".join(lines)
rep('<button id="btnHead33v"',
    '<button id="btnHead34v" type="button">第34课的头（平顶）</button> '
    '<button id="btnHead35" type="button">新头（蛋形圆弧、消环带）</button> '
    '<button id="btnHead33v"', 1)
rep('<button id="btnHead34" type="button">新头（顶低约两指、连接缓和）</button>',
    '<button id="btnHead34" type="button">第34课新头（顶低约两指、连接缓和）</button>')

# ---- 嵌入的 Blender 脚本换成同步后的版本 ----
old_embedded = s.split('id="blender31src">\n')[1].split("</script>")[0]
assert "</script>" not in blender
s = s.replace(old_embedded, blender, 1)

# ---- SECTIONS35 定义 + 当前截面切换 ----
sec_js = "\n".join(
    "  [%6.3f, %5.3f, %5.3f, %5.3f, %6.3f]," % tuple(row)
    for row in SECTIONS35)
rep("const SECTIONS = SECTIONS34;",
"""// ---- 第 35 课：头部几何修正（2026-12-18 08:32 详细要求）----
// 子俊张附参考图：基于第34课只改头部几何/五官/网格法线，
// 身体腹部手臂腿脚站姿颜色材质相机灯光全不动，保留第34课回退。
// 先分析第34课头部几何（截面放样整身 + 扁椭球眼组 + 小喙放样）：
// 1) 头顶被第33-34课压平：y=1.11~1.16 半宽几乎不变(0.388->0.380)
//    然后陡收，额头斜率从约-0.15 猛折到约-2.4，是平顶+方形感；
// 2) 眼睛瞳孔前面凸出脸面约0.011、虹膜深度0.034，绿圈偏厚；
// 3) 喙伸出脸面0.032、根宽0.104，还是独立小三角零件；
// 4) 横向环状明暗分界两个根源：sectionAt 旧 Catmull-Rom 写法
//    按段归一化，控制层间距一变斜率就跳（头顶转角约12度），
//    每层控制截面处明暗断一圈；loft 法线 computeVertexNormals
//    按面平均，phi 接缝重复顶点法线不一致。
// 做法（几何修改，不是缩放球）：
// 1) y<=0.46 逐字不动；0.58 以上重排蛋形截面，顶高1.380->1.455，
//    头顶连续圆弧，前额斜率-0.10->-0.80 一路渐变向嘴收窄，
//    后脑斜率0.33~0.64 长弧滑进颈背，面部保留略前伸，
//    头/下颌/颈/肩一整块放样无折痕无下巴凸起；
// 2) sectionAt 换切线连续 Hermite（切线=相邻控制点差分/高度差），
//    轮廓转角约12度->约1度；
// 3) loft 法线改曲面偏导解析法线（surfaceNormal35），接缝两侧
//    同一法线、Smooth Shading 明暗自然渐变；
// 4) 眼睛/嘴见 FACE35：大小不变压薄嵌入，喙弱化成水平细缝。
const SECTIONS35 = [
""" + sec_js + """
];
const SECTIONS = SECTIONS35;""")

# ---- sectionAt 换切线连续 Hermite + 解析法线（纯函数）----
old_fn = s.split("// Catmull-Rom 平滑插值")[1].split("// 一层截面绕一圈")[0]
new_fn = """切线连续 Hermite 插值取任意高度的截面（第35课修正）。
// 旧 Catmull-Rom 写法按每段归一化参数 u，控制层间距一变
// （头顶 0.08->0.045->0.025）斜率就在控制层处跳变，轮廓
// 转角约12度，明暗在每层控制截面处断一圈——横向环状分界
// 的根源之一。新写法切线取相邻控制点差分除以高度差
// （有限差分切线），斜率在控制层两侧严格连续，曲率一路
// 渐变；控制截面处的值与旧版逐字相同，身体形状不变。
function sectionAt(y, sections = SECTIONS) {
  const S = sections;
  if (y <= S[0][0]) return S[0].slice();
  if (y >= S[S.length - 1][0]) return S[S.length - 1].slice();
  let i = 0;
  while (y > S[i + 1][0]) i++;
  const p0 = S[Math.max(0, i - 1)], p1 = S[i], p2 = S[i + 1];
  const p3 = S[Math.min(S.length - 1, i + 2)];
  const h = p2[0] - p1[0], u = (y - p1[0]) / h;
  const out = [y];
  for (let k = 1; k < 5; k++) {
    const m1 = (p2[k] - p0[k]) / (p2[0] - p0[0]);
    const m2 = (p3[k] - p1[k]) / (p3[0] - p1[0]);
    const v = (2 * u ** 3 - 3 * u ** 2 + 1) * p1[k]
      + (u ** 3 - 2 * u ** 2 + u) * h * m1
      + (-2 * u ** 3 + 3 * u ** 2) * p2[k]
      + (u ** 3 - u ** 2) * h * m2;
    out.push(k < 4 ? Math.max(0.02, v) : v);
  }
  return out;
}
"""
s = s.replace("// Catmull-Rom 平滑插值" + old_fn,
              "// " + new_fn, 1)

# 解析法线：插在 surfaceZ 定义之后
rep("""// 非对称体检：胸腹前凸、喉部下凹、背长斜坡、头靠前""",
"""// 第35课解析法线：曲面点对 phi、y 的偏导叉乘归一化。
// 旧 loft 用 computeVertexNormals 按面平均：phi=0/2pi 接缝是
// 两列重复顶点，法线各算各的，明暗在接缝和控制层处出环带。
// 偏导法线只取决于曲面本身：接缝两侧同值、控制层两侧连续，
// Smooth Shading 自然渐变。n = dP/dphi x dP/dy 朝外。
function surfaceNormal35(y, phi, sections = SECTIONS) {
  const ey = 0.0015, ep = 0.0015;
  const yTop = sections[sections.length - 1][0];
  const yBot = sections[0][0];
  const ya = Math.max(yBot, y - ey), yb = Math.min(yTop, y + ey);
  const pa = sectionPoint(ya, phi, sections);
  const pb = sectionPoint(yb, phi, sections);
  const qa = sectionPoint(y, phi - ep, sections);
  const qb = sectionPoint(y, phi + ep, sections);
  const dy = [(pb[0] - pa[0]) / (yb - ya), 1, (pb[2] - pa[2]) / (yb - ya)];
  const dp = [(qb[0] - qa[0]) / (2 * ep), 0, (qb[2] - qa[2]) / (2 * ep)];
  let n = [dp[1] * dy[2] - dp[2] * dy[1],
           dp[2] * dy[0] - dp[0] * dy[2],
           dp[0] * dy[1] - dp[1] * dy[0]];
  const len = Math.hypot(...n) || 1;
  return n.map((v) => v / len);
}
// 非对称体检：胸腹前凸、喉部下凹、背长斜坡、头靠前""")

# ---- FACE35 + 眼眶/嘴线35 + head35Metrics（纯函数，测试真跑）----
rep("""// ---- 第 34 课：顶高再低、头顶连接缓和（纯函数，测试真跑）----""",
"""// ---- 第 35 课五官几何（2026-12-18 08:32）----
// 眼睛大小不变（虹膜0.128/瞳孔0.076，不靠缩小解决凸出），
// 只压薄深度自然嵌入：虹膜深度0.034->0.024、瞳孔深度
// 0.028->0.022、瞳孔前移0.028->0.022，瞳孔前面从凸出脸面
// 约0.011 收到约-0.001（与脸面齐平、轻微立体）；眼眶峰值
// 隆起0.008->0.004、外圈0.166->0.158，绿眼圈不厚重凸起；
// 眼位/眼距/朝向不变，两眼朝向一致，远侧眼仍被轮廓遮挡。
// 嘴大幅弱化：喙伸出0.032->0.012、根宽0.104->0.084、
// 根高0.052->0.036、尖端钝圆，嘴缝半宽0.155->0.135、
// 线径0.0048->0.0042、中心抬升0.014->0.008，极简水平细缝
// 贴合面部，不是独立零件。
const FACE35 = {
  eyeR: 0.128, pupilR: 0.076, rimR: 0.130, eyeYaw: 0.60,
  beakY: 0.845, beakBaseW: 0.042, beakBaseH: 0.018,
  beakProtrude: 0.012, mouthHalfW: 0.135,
  eyeSink: 0.045, irisDepth: 0.024, pupilDepth: 0.022, pupilZ: 0.022,
  rimDepth: 0.018, rimZ: -0.008,
  sparkR: 0.018, sparkX: 0.040, sparkY: 0.050, sparkZ: 0.042,
  mouthLineR: 0.0042, beakTipRx: 0.010, beakTipRy: 0.006,
  beakTaperX: 0.90, beakTaperY: 0.95, beakRise: 0.008, beakDrop: 0.006,
  mouthDrop: 0.024, mouthBaseLift: 0.004, mouthLift: 0.008,
};
const FACE35_RIM = {
  rimInnerR: 0.114, rimPeakR: 0.134, rimOuterR: 0.158,
  rimInnerZ: 0.002, rimPeakZ: 0.004, rimOuterZ: -0.018,
};
function rim35Profile(r) {
  const F = FACE35_RIM;
  let z;
  if (r <= F.rimPeakR) {
    z = F.rimInnerZ + (F.rimPeakZ - F.rimInnerZ)
      * smooth01((r - F.rimInnerR) / (F.rimPeakR - F.rimInnerR));
  } else {
    const t = (r - F.rimPeakR) / (F.rimOuterR - F.rimPeakR);
    const f = (1 - Math.cos(Math.PI * t)) / 2;
    z = F.rimPeakZ + (F.rimOuterZ - F.rimPeakZ) * f;
  }
  const blend = r <= F.rimPeakR ? 1
    : 1 - smooth01((r - F.rimPeakR) / (F.rimOuterR - F.rimPeakR));
  return { z, blend };
}
function mouthLinePoint35(s, face = FACE35, sections = SECTIONS35) {
  const x = s * face.mouthHalfW;
  const y = face.beakY - face.mouthDrop + 0.005 * s * s;
  const fade = Math.pow(1 - s * s, 1.5);
  const z = surfaceZ(y, x, sections) + 0.0012
    + (face.mouthBaseLift - 0.0012 + face.mouthLift) * fade;
  return [x, y, z];
}
function mouthRadius35(s, face = FACE35) {
  return face.mouthLineR * (0.32 + 0.68 * Math.pow(1 - s * s, 0.7));
}
// 第 35 课体检：蛋形轮廓/斜率渐变/转角、眼睛凸出、喙弱化、
// 法线接缝与控制层连续性、身体以下逐字不变
function head35Metrics() {
  const maxTurn = (S, pick) => {
    const pts = [];
    for (let y = 0.55; y <= S[S.length - 1][0] - 0.04; y += 0.002)
      pts.push([pick(sectionAt(y, S)), y]);
    let worst = 0;
    for (let i = 1; i + 1 < pts.length; i++) {
      const a = Math.atan2(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]);
      const b = Math.atan2(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]);
      worst = Math.max(worst, Math.abs(b - a) * 180 / Math.PI);
    }
    return worst;
  };
  // 旧插值公式复刻：量控制层处斜率跳变（环带根源）
  const oldSectionAt = (y, S) => {
    if (y <= S[0][0]) return S[0].slice();
    if (y >= S[S.length - 1][0]) return S[S.length - 1].slice();
    let i = 0;
    while (y > S[i + 1][0]) i++;
    const p0 = S[Math.max(0, i - 1)], p1 = S[i], p2 = S[i + 1];
    const p3 = S[Math.min(S.length - 1, i + 2)];
    const u = (y - p1[0]) / (p2[0] - p1[0]);
    const out = [y];
    for (let k = 1; k < 5; k++) {
      const v = 0.5 * ((2 * p1[k]) + (-p0[k] + p2[k]) * u
        + (2 * p0[k] - 5 * p1[k] + 4 * p2[k] - p3[k]) * u * u
        + (-p0[k] + 3 * p1[k] - 3 * p2[k] + p3[k]) * u ** 3);
      out.push(k < 4 ? Math.max(0.02, v) : v);
    }
    return out;
  };
  const slopeJump = (fn, S) => {
    let worst = 0;
    for (const row of S) {
      const y = row[0];
      if (y < 0.58 || y > S[S.length - 1][0] - 0.03) continue;
      const e = 0.001;
      const sl = (fn(y, S)[1] - fn(y - e, S)[1]) / e;
      const sr = (fn(y + e, S)[1] - fn(y, S)[1]) / e;
      worst = Math.max(worst, Math.abs(sr - sl));
    }
    return worst;
  };
  let lowerSame = true;
  for (let i = 0; i < 9; i++) {  // y<=0.46 逐字相同
    if (JSON.stringify(SECTIONS35[i]) !== JSON.stringify(SECTIONS34[i]))
      lowerSame = false;
  }
  const frontSlope = (S, y) => {
    const a = sectionAt(y, S), b = sectionAt(y + 0.04, S);
    return ((b[4] + b[2]) - (a[4] + a[2])) / 0.04;
  };
  const backSlope = (S, y) => {
    const a = sectionAt(y, S), b = sectionAt(y + 0.04, S);
    return ((b[4] - b[3]) - (a[4] - a[3])) / 0.04;
  };
  const nSeamA = surfaceNormal35(1.0, 0, SECTIONS35);
  const nSeamB = surfaceNormal35(1.0, Math.PI * 2, SECTIONS35);
  const nBelow = surfaceNormal35(1.369, 0.6, SECTIONS35);
  const nAbove = surfaceNormal35(1.371, 0.6, SECTIONS35);
  const angle = (a, b) => Math.acos(Math.max(-1, Math.min(1,
    a[0] * b[0] + a[1] * b[1] + a[2] * b[2]))) * 180 / Math.PI;
  const nFront = surfaceNormal35(0.99, 0, SECTIONS35);
  const nSide = surfaceNormal35(0.99, Math.PI / 2, SECTIONS35);
  const nTop = surfaceNormal35(1.45, 0, SECTIONS35);
  return {
    lowerSame,
    top34: SECTIONS34[SECTIONS34.length - 1][0],
    top35: SECTIONS35[SECTIONS35.length - 1][0],
    turnRx34: maxTurn(SECTIONS34, (r) => r[1]),
    turnRx35: maxTurn(SECTIONS35, (r) => r[1]),
    turnFront34: maxTurn(SECTIONS34, (r) => r[4] + r[2]),
    turnFront35: maxTurn(SECTIONS35, (r) => r[4] + r[2]),
    turnBack35: maxTurn(SECTIONS35, (r) => r[4] - r[3]),
    slopeJumpOld: slopeJump(oldSectionAt, SECTIONS35),
    slopeJumpNew: slopeJump(sectionAt, SECTIONS35),
    foreheadSlope35: [0.98, 1.06, 1.14, 1.22, 1.30]
      .map((y) => frontSlope(SECTIONS35, y)),
    foreheadSlope34: [0.98, 1.06, 1.14, 1.22]
      .map((y) => frontSlope(SECTIONS34, y)),
    backSlope35: [0.58, 0.74, 0.90, 1.06, 1.22]
      .map((y) => backSlope(SECTIONS35, y)),
    crownRx35: sectionAt(1.37, SECTIONS35)[1],
    crownRx34: sectionAt(1.36, SECTIONS34)[1],
    headWidth35: 2 * sectionAt(EYE.y, SECTIONS35)[1],
    eyeR34: FACE.eyeR, eyeR35: FACE35.eyeR,
    pupilR35: FACE35.pupilR,
    pupilProtrude34: FACE.pupilZ + FACE.pupilDepth - FACE.eyeSink,
    pupilProtrude35: FACE35.pupilZ + FACE35.pupilDepth - FACE35.eyeSink,
    irisDepth34: FACE.irisDepth, irisDepth35: FACE35.irisDepth,
    rimPeak34: FACE27.rimPeakZ, rimPeak35: FACE35_RIM.rimPeakZ,
    rimOuter34: FACE27.rimOuterR, rimOuter35: FACE35_RIM.rimOuterR,
    beakProtrude34: FACE.beakProtrude, beakProtrude35: FACE35.beakProtrude,
    beakWidth35: 2 * FACE35.beakBaseW, beakHeight35: 2 * FACE35.beakBaseH,
    mouthHalfW34: FACE.mouthHalfW, mouthHalfW35: FACE35.mouthHalfW,
    mouthLineR35: FACE35.mouthLineR,
    seamNormalAngle: angle(nSeamA, nSeamB),
    knotNormalAngle: angle(nBelow, nAbove),
    normalFrontZ: nFront[2], normalSideX: nSide[0], normalTopY: nTop[1],
    eyeX: EYE.x, eyeY: EYE.y, eyeYaw35: FACE35.eyeYaw,
  };
}
// ---- 第 34 课：顶高再低、头顶连接缓和（纯函数，测试真跑）----""")

# blender31Metrics 身体高随新头顶更新（1.455-(-1.28)=2.735）
rep("bodyHeight: 1.38 - (-1.28), bodyWidth: 2 * maxRx,",
    "bodyHeight: 1.455 - (-1.28), bodyWidth: 2 * maxRx,")

# ---- loft 法线改解析法线（消接缝/环带）----
rep("""// 新身体：截面放样。沿高度 140 层 x 绕圈 160 段逐点 sectionPoint，
// 法线用数值偏导叉乘（截面形状前后不同，解析法线公式不再适用，
// 但网格够密、偏导步长小，法线连续无折面）""",
"""// 新身体：截面放样。沿高度 140 层 x 绕圈 160 段逐点 sectionPoint。
// 第35课：法线改曲面偏导解析法线 surfaceNormal35，不再
// computeVertexNormals 按面平均——接缝重复顶点法线一致、
// 控制层两侧连续，消横向环状明暗分界。""")
rep("""  const pos = [], uv = [], idx = [];
  for (let i = 0; i <= layers; i++) {
    const y = y0 + (y1 - y0) * i / layers;
    for (let j = 0; j <= segments; j++) {
      const phi = j / segments * Math.PI * 2;
      pos.push(...sectionPoint(y, phi, sections));
      uv.push(j / segments, i / layers);
    }
  }""",
"""  const pos = [], uv = [], idx = [], nor = [];
  for (let i = 0; i <= layers; i++) {
    const y = y0 + (y1 - y0) * i / layers;
    for (let j = 0; j <= segments; j++) {
      const phi = j / segments * Math.PI * 2;
      pos.push(...sectionPoint(y, phi, sections));
      nor.push(...surfaceNormal35(y, phi, sections));
      uv.push(j / segments, i / layers);
    }
  }""")
rep("""  geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  geo.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  geo.setIndex(idx);
  geo.computeVertexNormals();
  return geo;
}
const body = new THREE.Mesh(loftGeometry(), MAT.body);""",
"""  geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  geo.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3));
  geo.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  geo.setIndex(idx);
  return geo;
}
const body = new THREE.Mesh(loftGeometry(), MAT.body);
// 第 35 课对比：第 34 课截面的整身（平顶头），默认隐藏
const body34 = new THREE.Mesh(loftGeometry(SECTIONS34), MAT.body);
body34.visible = false;
frog.add(body34);""")

# ---- 眼睛35/喙35 组（默认显示，旧组默认隐藏作对比）----
rep("""// 旧喙：横在脸上的橙色扁椭球，留作对比""",
"""// 第35课眼睛：大小不变、压薄嵌入、绿圈变薄（FACE35）。
// 旧 eyes 组保留作第34课对比，默认隐藏。
const eyes35 = [], rims35 = [];
function rim35Geometry(rings = 24, sectors = 64) {
  const dark = new THREE.Color(PALETTE.rim);
  const gold = new THREE.Color(PALETTE.body);
  const pos = [], col = [], uv = [], idx = [];
  for (let i = 0; i <= rings; i++) {
    const r = FACE35_RIM.rimInnerR
      + (FACE35_RIM.rimOuterR - FACE35_RIM.rimInnerR) * i / rings;
    const prof = rim35Profile(r);
    for (let j = 0; j <= sectors; j++) {
      const th = j / sectors * Math.PI * 2;
      pos.push(r * Math.cos(th), r * Math.sin(th), prof.z);
      const c = gold.clone().lerp(dark, prof.blend);
      col.push(c.r, c.g, c.b);
      uv.push(j / sectors, i / rings);
    }
  }
  for (let i = 0; i < rings; i++) for (let j = 0; j < sectors; j++) {
    const a = i * (sectors + 1) + j, b = a + sectors + 1;
    idx.push(a, b, a + 1, b, b + 1, a + 1);
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  geo.setAttribute('color', new THREE.Float32BufferAttribute(col, 3));
  geo.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  geo.setIndex(idx);
  geo.computeVertexNormals();
  return geo;
}
for (const side of [-1, 1]) {
  const eye = new THREE.Group();
  eye.position.set(EYE.x * side, EYE.y,
    surfaceZ(EYE.y, EYE.x, SECTIONS35) - FACE35.eyeSink);
  eye.rotation.y = side * FACE35.eyeYaw;
  eye.userData.side = side;
  const rim35 = new THREE.Mesh(rim35Geometry(), rim27Mat);
  rims35.push(rim35);
  const iris = ball(MAT.green, FACE35.eyeR, FACE35.eyeR, FACE35.irisDepth);
  const pupil = ball(MAT.black, FACE35.pupilR, FACE35.pupilR, FACE35.pupilDepth);
  pupil.position.z = FACE35.pupilZ;
  const spark = ball(MAT.white, FACE35.sparkR, FACE35.sparkR, 0.013);
  spark.position.set(FACE35.sparkX, FACE35.sparkY, FACE35.sparkZ);
  eye.add(rim35, iris, pupil, spark);
  frog.add(eye);
  eyes35.push(eye);
}
for (const e of eyes) e.visible = false; // 默认显示第35课眼睛
// 第35课嘴：弱化小喙（伸出0.012）+ 贴脸水平细缝
const beak35 = new THREE.Group();
beak35.position.set(0, FACE35.beakY, 0);
beak35.add(new THREE.Mesh(beakGeometry(FACE35, SECTIONS35), MAT.beak));
beak35.add(new THREE.Mesh(
  sweepGeometry((t) => {
    const [x, y, z] = mouthLinePoint35(t * 2 - 1);
    return [x, y - FACE35.beakY, z];
  }, (t) => mouthRadius35(t * 2 - 1), 64, 10), MAT.mouthLine));
frog.add(beak35);
beak.visible = false; // 默认显示第35课嘴，旧的留作对比
// 旧喙：横在脸上的橙色扁椭球，留作对比""")

# 大笑眯眼/收喙带上35组
rep("for (const eye of [...eyes, ...oldEyes, ...eyes23]) eye.scale.y",
    "for (const eye of [...eyes, ...eyes35, ...oldEyes, ...eyes23]) eye.scale.y")
rep("  beak.scale.y = Math.max(0.02, 1 - pose.mouth); // 张嘴时喙+嘴线收起",
    "  beak.scale.y = Math.max(0.02, 1 - pose.mouth); // 张嘴时喙+嘴线收起\n"
    "  beak35.scale.y = Math.max(0.02, 1 - pose.mouth);")

# ---- 旧对比开关别把整身/五官叠在一起 ----
rep("""function applyHead24(isNew) {
  body.visible = false;
  body33.visible = false;""",
"""function applyHead24(isNew) {
  body.visible = false;
  body34.visible = false;
  for (const e of eyes35) e.visible = false;
  beak35.visible = false;
  body33.visible = false;""")
rep("""function applyHead32(isNew) {
  body.visible = false;
  body33.visible = false;""",
"""function applyHead32(isNew) {
  body.visible = false;
  body34.visible = false;
  for (const e of eyes35) e.visible = false;
  beak35.visible = false;
  body33.visible = false;""")
rep("""function applyHead33(isNew) {
  body.visible = false;
  body33.visible = isNew;""",
"""function applyHead33(isNew) {
  body.visible = false;
  body34.visible = false;
  for (const e of eyes35) e.visible = false;
  beak35.visible = false;
  body33.visible = isNew;""")
rep("""function applyHead34(isNew) {
  body.visible = isNew;
  body33.visible = !isNew;""",
"""function applyHead34(isNew) {
  body.visible = false;
  body34.visible = isNew;
  for (const e of eyes35) e.visible = false;
  beak35.visible = false;
  body33.visible = !isNew;""")

# ---- 对比开关：第35课新头 / 第34课的头 ----
rep("""document.getElementById('btnHead33v').addEventListener('click', () => applyHead34(false));
document.getElementById('btnHead34').addEventListener('click', () => applyHead34(true));""",
"""document.getElementById('btnHead33v').addEventListener('click', () => applyHead34(false));
document.getElementById('btnHead34').addEventListener('click', () => applyHead34(true));

// 对比开关（第 35 课）：第34课的头（平顶、眼睛凸、喙三角）/
// 新头（蛋形圆弧、眼睛嵌入、嘴细缝、消环带）。整头一起换：
// 身体截面（y<=0.46 相同）+ 眼组 + 喙/嘴线；腹部、手臂、
// 腿脚、材质、姿势不动，同角度看修改前后。
function applyHead35(isNew) {
  body.visible = isNew;
  body34.visible = !isNew;
  body33.visible = false;
  body32.visible = false;
  body31.visible = false;
  body23.visible = false;
  body21.visible = false;
  for (const e of eyes35) e.visible = isNew;
  for (const e of eyes) e.visible = !isNew;
  for (const e of eyes23) e.visible = false;
  beak35.visible = isNew;
  beak.visible = !isNew;
  beak23.visible = false;
  const S = isNew ? SECTIONS35 : SECTIONS34;
  for (const e of eyes)
    e.position.z = surfaceZ(EYE.y, EYE.x, S) - FACE.eyeSink;
  beak.position.z = surfaceZ(FACE.beakY, 0, S)
    - surfaceZ(FACE.beakY, 0, SECTIONS35);
  mouth.position.set(0, 0.765, surfaceZ(0.765, 0, S) - 0.04);
}
document.getElementById('btnHead34v').addEventListener('click', () => applyHead35(false));
document.getElementById('btnHead35').addEventListener('click', () => applyHead35(true));""")

# applyBody28 重建眼眶几何时带上35眼眶（顶点颜色渐变端同色）
rep("  for (const r of rims27) swap(r, rim27Geometry());",
    "  for (const r of rims27) swap(r, rim27Geometry());\n"
    "  for (const r of rims35) swap(r, rim35Geometry());")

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
(here / "naiwa-3d-35.html").write_text(single, encoding="utf-8")
print("single built", len(single))
