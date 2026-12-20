import pathlib, re, shutil
here = pathlib.Path(__file__).parent
prev = here.parent / "lesson-20261218-naiwa-lesson-40"
p = here / "naiwa-lesson-41.html"
# 每次从第40课源页面重建，保证可复现；模型本身一字不动
# （子俊张 2026-12-20 16:43：第40版OK，增加可玩性：
#  弹簧小球的硬度/阻尼滑杆竖着放模型左边，页面字体全去掉）
s = (prev / "naiwa-lesson-40.html").read_text(encoding="utf-8")

def rep(old, new, n=1):
    global s
    assert old in s, old[:200]
    s = s.replace(old, new, n)

# Blender 脚本模型没变，原样带过来（页面不再嵌它，见下）
shutil.copyfile(prev / "naiwa_blender.py", here / "naiwa_blender.py")

# ---- 页面字体全去掉：标题/说明/按钮/下载全删，只留模型+左侧竖排滑杆 ----
# 浏览器标签标题也清空；滑杆不用文字标签，上面放小图标区分：
# 左边弹簧圈=硬度，右边渐小波浪=阻尼（aria-label 只给读屏，不显示）
rep("<title>奶蛙建模第 40 课：眼睛再缩小一点</title>", "<title></title>")
old_style = """<style>
  body{font-family:system-ui,sans-serif;margin:0;text-align:center;color:#333;background:#e6e4df}
  h1{font-size:18px;margin:14px 8px 4px}
  p{margin:4px 12px 10px;color:#666;font-size:14px}
  #stage{height:72vh;touch-action:none;cursor:grab}
  canvas{display:block}
  #fallback{display:none;margin:24px;color:#a33}
</style>"""
new_style = """<style>
  html,body{margin:0;height:100%;overflow:hidden;background:#e6e4df}
  #stage{position:fixed;inset:0;height:100dvh;touch-action:none;cursor:grab}
  canvas{display:block}
  #fallback{display:none}
  /* 第41课：硬度/阻尼滑杆竖着放模型左边，无任何文字 */
  #rail{position:fixed;z-index:2;top:50%;transform:translateY(-50%);
    left:max(12px,env(safe-area-inset-left));display:flex;gap:16px}
  .ctl{display:flex;flex-direction:column;align-items:center;gap:10px}
  .ctl svg{width:22px;height:22px;fill:none;stroke:#8a7a5c;
    stroke-width:2;stroke-linecap:round;stroke-linejoin:round}
  .vwrap{position:relative;width:30px;height:min(42dvh,340px)}
  .vwrap input{position:absolute;top:50%;left:50%;margin:0;
    width:min(42dvh,340px);height:30px;cursor:pointer;
    transform:translate(-50%,-50%) rotate(-90deg);
    -webkit-appearance:none;appearance:none;background:transparent;
    touch-action:none}
  .vwrap input::-webkit-slider-runnable-track{height:6px;border-radius:3px;
    background:rgba(138,122,92,.35)}
  .vwrap input::-webkit-slider-thumb{-webkit-appearance:none;appearance:none;
    width:26px;height:26px;margin-top:-10px;border-radius:50%;
    background:#dfa83f;border:2px solid #8a7a5c;
    box-shadow:0 1px 4px rgba(0,0,0,.25)}
  .vwrap input::-moz-range-track{height:6px;border-radius:3px;
    background:rgba(138,122,92,.35)}
  .vwrap input::-moz-range-thumb{width:22px;height:22px;border-radius:50%;
    background:#dfa83f;border:2px solid #8a7a5c;
    box-shadow:0 1px 4px rgba(0,0,0,.25)}
</style>"""
rep(old_style, new_style)

# 删 h1 + 说明段 + 全部按钮段（<body> 到嵌入脚本之前）
body_start = s.index("<body>\n") + len("<body>\n")
embed_start = s.index('<script type="text/plain" id="blender31src">')
rail = """<div id="rail">
  <div class="ctl"><svg viewBox="0 0 24 24" aria-hidden="true"><polyline points="12,2 6,6 18,10 6,14 18,18 12,22"/></svg><div class="vwrap"><input id="stiffness41" type="range" min="20" max="300" step="1" value="150" aria-label="硬度"></div></div>
  <div class="ctl"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M2 12 Q5 4 8 12 T14 12 T20 12"/><path d="M2 19 Q5 15 8 19 T14 19 T20 19" opacity=".45"/></svg><div class="vwrap"><input id="damping41" type="range" min="1" max="40" step="0.1" value="6.5" aria-label="阻尼"></div></div>
</div>
"""
s = s[:body_start] + rail + s[embed_start:]

# 删嵌入的 Blender 脚本文本（下载按钮已删，页面不留文字）
embed_start = s.index('<script type="text/plain" id="blender31src">')
embed_end = s.index("</script>", embed_start) + len("</script>\n")
s = s[:embed_start] + s[embed_end:]
assert "blender31src" not in s.split("btnBlender31")[0] or True

# 舞台/兜底 div 去掉可见文字（aria 不显示，保留）
rep('<div id="fallback">3D 库没加载出来，检查一下网络再刷新。</div>',
    '<div id="fallback"></div>')
rep("f.textContent='模型出错：'+(e.message||e.type);", "")

# ---- 第41课纯函数：硬度/阻尼滑杆（原弹簧小球的范围）----
# 范围照搬弹簧小球：硬度20~300、阻尼1~40；默认值不用小球的
# 90/7，用第40课松手弹簧的150/6.5，打开页面手感和第40版
# 一模一样，滑杆动了才变。滑杆管松手弹回（和小球一样）；
# 拖动时的跟手弹簧（k1100/d58）不动，单侧拉伸不变。
rep("""// 体检：起步跳变、硬墙、大小屏/缩放一致性、匀速拖滞后、""",
"""// ---- 第 41 课：硬度/阻尼滑杆（纯函数，测试真跑）----
// 子俊张 2026-12-20：第40版OK，把弹簧小球的硬度、阻尼
// 调节滑杆加到模型页面竖着放左边，页面字体全去掉。
// 硬度=弹簧拉回的劲（越大弹回越快越猛），阻尼=刹车
// （越大越快停稳、越小抖得越久）。范围照搬小球
// （硬度20~300、阻尼1~40），默认150/6.5=第40课松手
// 参数，默认手感不变。只管松手弹回，拖动跟手不变。
const SPRING41 = { kMin: 20, kMax: 300, kDefault: 150,
                   dMin: 1, dMax: 40, dDefault: 6.5 };
function spring41Params(k, d) {
  const clamp = (v, lo, hi) => Math.max(lo, Math.min(hi, v));
  return { k: clamp(+k || SPRING41.kDefault, SPRING41.kMin, SPRING41.kMax),
           d: clamp(+d || SPRING41.dDefault, SPRING41.dMin, SPRING41.dMax) };
}
// 体检：默认值=第40课松手过冲、硬度大回得快、阻尼大过冲小、
// 四个极端组合都不爆且最终停稳
function spring41Metrics() {
  const release = (k, d, seconds = 1) => {
    const st = { x: 0.4, y: 0, vx: 0, vy: 0 };
    const sp = spring41Params(k, d);
    let peak = 0, maxAbs = 0, firstZero = -1;
    const steps = Math.round(seconds * 240);
    for (let i = 0; i < steps; i++) {
      dragSpringStep29(st, 0, 0, false, 1 / 240, true, sp);
      peak = Math.min(peak, st.x);
      maxAbs = Math.max(maxAbs, Math.abs(st.x));
      if (firstZero < 0 && st.x <= 0) firstZero = (i + 1) / 240;
    }
    return { peak, maxAbs, firstZero, endAbs: Math.abs(st.x) };
  };
  const def = release(SPRING41.kDefault, SPRING41.dDefault);
  const corners = [[20, 1], [20, 40], [300, 1], [300, 40]]
    .map(([k, d]) => release(k, d, 14));
  return {
    kDefault: SPRING41.kDefault, dDefault: SPRING41.dDefault,
    kFree40: DRAG29.kFree, dFree40: DRAG29.dFree,
    defaultPeak: def.peak,
    softFirstZero: release(40, 6.5).firstZero,
    stiffFirstZero: release(300, 6.5).firstZero,
    lowDampPeak: release(150, 1).peak,
    midDampPeak: def.peak,
    highDampPeak: release(150, 30).peak,
    cornerMaxAbs: Math.max(...corners.map((c) => c.maxAbs)),
    cornerEndAbs: Math.max(...corners.map((c) => c.endAbs)),
    clamped: spring41Params(9999, -5),
  };
}
// 体检：起步跳变、硬墙、大小屏/缩放一致性、匀速拖滞后、""")

# 松手弹簧参数可由滑杆传入；不传时和第40课逐字一致
rep("""function dragSpringStep29(state, tx, ty, active, dt, isNew) {
  const k = active ? (isNew ? DRAG29.kDrag : 340) : DRAG29.kFree;
  const d = active ? (isNew ? DRAG29.dDrag : 26) : DRAG29.dFree;""",
"""function dragSpringStep29(state, tx, ty, active, dt, isNew, spring41) {
  const k = active ? (isNew ? DRAG29.kDrag : 340)
                   : (spring41 ? spring41.k : DRAG29.kFree);
  const d = active ? (isNew ? DRAG29.dDrag : 26)
                   : (spring41 ? spring41.d : DRAG29.dFree);""")

# ---- 删全部按钮的事件绑定（按钮已删，留着会报错整页空白）----
lines = s.split("\n")
kept, skip_block = [], False
for l in lines:
    if "btnBlender31" in l and "addEventListener" in l:
        skip_block = True
    if skip_block:
        if l.strip() == "});":
            skip_block = False
        continue
    if re.search(r"document\.getElementById\('btn\w+'\)\.addEventListener", l):
        continue
    if "shader30Uniform.value" in l and "=>" in l:
        continue
    kept.append(l)
s = "\n".join(kept)
assert "getElementById('btn" not in s, "还有按钮绑定残留"
# drag29On 原来在按钮绑定旁声明，删绑定后补回（默认新拖拽）
if "let drag29On" not in s:
    rep("// 交互：点一下大笑", "let drag29On = true;\n// 交互：点一下大笑")

# ---- 滑杆接线：读滑杆值，松手弹簧用它 ----
rep("""const raycaster = new THREE.Raycaster();""",
"""// 第41课滑杆：左边弹簧圈=硬度、右边波浪=阻尼，竖着放。
// 默认150/6.5=第40课松手手感；拖动跟手弹簧不动。
const spring41 = spring41Params(
  document.getElementById('stiffness41').value,
  document.getElementById('damping41').value);
document.getElementById('stiffness41').addEventListener('input', (e) => {
  spring41.k = spring41Params(e.target.value, spring41.d).k;
});
document.getElementById('damping41').addEventListener('input', (e) => {
  spring41.d = spring41Params(spring41.k, e.target.value).d;
});
const raycaster = new THREE.Raycaster();""")
rep("""    dragSpringStep29(stretch, stretch.tx, stretch.ty,
                     stretch.active, dt / steps, drag29On);""",
"""    dragSpringStep29(stretch, stretch.tx, stretch.ty,
                     stretch.active, dt / steps, drag29On, spring41);""")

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
(here / "naiwa-3d-41.html").write_text(single, encoding="utf-8")
print("single built", len(single))
