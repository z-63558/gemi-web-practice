import pathlib, re
here = pathlib.Path(__file__).parent
p = here / "naiwa-lesson-31.html"
# 每次从第30课源页面重建，保证可复现；模型外观一字不改
s = (here.parent / "lesson-20261218-naiwa-lesson-30" / "naiwa-lesson-30.html").read_text(encoding="utf-8")
def rep(old, new, n=1):
    global s
    assert old in s, old[:200]
    s = s.replace(old, new, n)

rep("<title>奶蛙建模第 30 课：着色器边缘透光</title>",
    "<title>奶蛙建模第 31 课：Blender Python 脚本</title>")
rep("<h1>奶蛙建模第 30 课：着色器边缘透光</h1>",
    "<h1>奶蛙建模第 31 课：Blender Python 脚本</h1>")
lines = s.split("\n")
for i, l in enumerate(lines):
    if l.startswith("<p>这一课只加一层着色器"):
        lines[i] = ("<p>这一课学剩余最后一项：Blender Python 脚本，模型外观其他不用变——"
          "头形（第24课）、眼眶嘴线（第27课）、身体黄色（第28课）、拖拽跟手（第29课）、"
          "着色器边缘透光（第30课）、腹部贴面、双臂环抱、手指、脚、相机视角全部保留。"
          "Blender 是免费的专业 3D 软件，自带 Python，可以用代码建模：写一段脚本，"
          "在 Blender 里运行，模型就按参数长出来，不用鼠标一点点捏。这一课把网页版同一套参数"
          "（身体截面、黄色、腹部、环抱手臂、眼位）搬进脚本 naiwa_blender.py，"
          "生成 27 个部件、哑光黏土材质、平滑着色加细分、侧前方三分之四相机和太阳光；"
          "以后想在 Blender 里继续雕刻、渲染或导出，就从它开始。"
          "点下面按钮能下载脚本；没装 Blender 也不影响看这个页面。"
          "点身体仰头大笑，拖身体单侧拉伸，拖空白旋转，滚轮缩放。</p>")
    if l.startswith('<p><button id="btnShader29"'):
        lines[i] = l.replace('<p><button id="btnShader29"',
          '<p><button id="btnBlender31" type="button">下载 Blender 脚本 naiwa_blender.py</button> '
          '<button id="btnShader29"', 1)
s = "\n".join(lines)

# ---- 第31课纯函数：Blender 脚本的部件账（与 naiwa_blender.py 同数）----
rep("""// ---- 第 30 课：着色器边缘透光（纯函数，测试真跑）----""",
"""// ---- 第 31 课：Blender Python 脚本（纯函数，测试真跑）----
// 模型外观不动，只把同一套参数搬进 Blender 脚本 naiwa_blender.py
// （脚本全文嵌在本页面里，点按钮下载）。这里记脚本生成的账：
// 身体截面放样 57 环 x 48 段，全部 27 个部件，面绕序朝外
// （Python 侧用有向体积为正验证，不空心）。坐标映射
// (x,y,z)->(x,-z,y)：网页 y 朝上 z 朝前，Blender z 朝上 -y 朝前。
const BLENDER31 = { parts: 27, bodyLayers: 56, bodySegments: 48,
                    roughness: 0.92, subdivLevels: 2 };
function blender31Metrics() {
  let maxRx = 0;
  for (let y = -1.28; y <= 1.46; y += 0.01)
    maxRx = Math.max(maxRx, sectionAt(y)[1]);
  return {
    parts: BLENDER31.parts,
    bodyVerts: (BLENDER31.bodyLayers + 1) * BLENDER31.bodySegments,
    bodyFaces: BLENDER31.bodyLayers * BLENDER31.bodySegments * 2,
    bodyHeight: 1.46 - (-1.28), bodyWidth: 2 * maxRx,
    roughness: BLENDER31.roughness,
    subdivLevels: BLENDER31.subdivLevels,
    body: PALETTE.body,
  };
}
// ---- 第 30 课：着色器边缘透光（纯函数，测试真跑）----""")

# ---- 下载按钮：脚本全文嵌在 text/plain 块里，Blob 下载 ----
blender_src = (here / "naiwa_blender.py").read_text(encoding="utf-8")
assert "</script>" not in blender_src
rep("""<div id="stage\"""",
    '<script type="text/plain" id="blender31src">\n' + blender_src
    + '</script>\n<div id="stage"', 1)

rep("""// 对比开关（第 30 课）：第29课无着色器 / 新着色器（边缘透光），""",
"""// 第 31 课：下载 Blender 脚本（全文嵌在页面里，零外网依赖）
document.getElementById('btnBlender31').addEventListener('click', () => {
  const src = document.getElementById('blender31src').textContent;
  const url = URL.createObjectURL(new Blob([src], { type: 'text/x-python' }));
  const a = document.createElement('a');
  a.href = url; a.download = 'naiwa_blender.py'; a.click();
  setTimeout(() => URL.revokeObjectURL(url), 4000);
});

// 对比开关（第 30 课）：第29课无着色器 / 新着色器（边缘透光），""")

p.write_text(s, encoding="utf-8")
print("source built", len(s))

three = (here.parent / "lesson-20261217-naiwa-lesson-12" / "three.module.js").read_text(encoding="utf-8")
three = three.replace("\nexport {", "\nconst THREE = {", 1)
assert "export {" not in three
single = s.replace(
    "import * as THREE from './three.module.js'; // 同仓库本地库，微信里不依赖外网CDN",
    "// three.js r160 内嵌（单文件版，零外网依赖，微信里能打开）\n" + three, 1)
assert "./three.module.js" not in single and "importmap" not in single
assert not re.search(r'src="https?://', single)
(here / "naiwa-3d-31.html").write_text(single, encoding="utf-8")
print("single built", len(single))
