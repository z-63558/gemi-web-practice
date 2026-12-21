import pathlib, re, shutil
here = pathlib.Path(__file__).parent
prev = here.parent / "lesson-20261220-naiwa-lesson-45"
# 第46版：基于第45版，只在上方加字（子俊张 2026-12-21 21:42）
# 顶上写「点击奶蛙24下有惊喜」，换圆体字，下面显示点击次数
# 「✖️N下」；点满24下出惊喜（彩带+圣诞快乐+奶蛙大笑）。
# 模型/背景/滑杆/拖拽拉伸/拖空白旋转全保留，其他不动。
s = (prev / "naiwa-lesson-45.html").read_text(encoding="utf-8")
shutil.copyfile(prev / "naiwa_blender.py", here / "naiwa_blender.py")

# --- 1) 顶部文字样式：圆体字（iPhone/微信自带，不依赖外网字体）---
css = """
  /* 第46版顶部文字：圆体字，白字深绿描边，在深绿背景上看得清；
     pointer-events:none 不挡点奶蛙/拖拽/旋转 */
  #top46{position:fixed;z-index:3;left:0;right:0;text-align:center;
    top:calc(env(safe-area-inset-top,0px) + 16px);
    pointer-events:none;padding:0 12px;box-sizing:border-box;
    font-family:"Yuanti SC","PingFang SC","Hiragino Sans GB",
      "Microsoft YaHei",sans-serif}
  #topTitle46{font-size:clamp(27px,7.2vw,46px);font-weight:800;
    letter-spacing:2px;color:#ffffff;line-height:1.25;
    text-shadow:2px 0 0 #14532d,-2px 0 0 #14532d,0 2px 0 #14532d,
      0 -2px 0 #14532d,2px 2px 0 #14532d,-2px -2px 0 #14532d,
      2px -2px 0 #14532d,-2px 2px 0 #14532d,0 5px 14px rgba(0,0,0,.35)}
  #clickCount46{display:inline-block;margin-top:10px;
    font-size:clamp(21px,5.6vw,32px);font-weight:800;letter-spacing:1px;
    color:#ffffff;background:rgba(20,83,45,.62);border-radius:999px;
    padding:4px 20px 6px;box-shadow:0 3px 12px rgba(0,0,0,.28);
    text-shadow:0 1px 3px rgba(0,0,0,.45)}
  #clickCount46.pop46{animation:pop46 .28s ease}
  @keyframes pop46{0%{transform:scale(1)}45%{transform:scale(1.22)}
    100%{transform:scale(1)}}
  #surprise46{display:none;margin-top:12px;
    font-size:clamp(24px,6.4vw,40px);font-weight:800;letter-spacing:2px;
    color:#ffe066;line-height:1.3;
    text-shadow:2px 0 0 #14532d,-2px 0 0 #14532d,0 2px 0 #14532d,
      0 -2px 0 #14532d,2px 2px 0 #14532d,-2px -2px 0 #14532d,
      2px -2px 0 #14532d,-2px 2px 0 #14532d,0 5px 16px rgba(0,0,0,.4)}
  #surprise46.show46{display:block;animation:pop46 .45s ease}
  #confetti46{position:fixed;inset:0;z-index:4;overflow:hidden;
    pointer-events:none}
  #confetti46 i{position:absolute;top:-24px;display:block;border-radius:2px;
    animation:fall46 linear forwards}
  @keyframes fall46{to{transform:translate(var(--drift46),112dvh)
    rotate(var(--spin46))}}
"""
assert s.count("</style>") == 1
s = s.replace("</style>", css + "</style>", 1)

# --- 2) 顶部文字 HTML（标题 + 次数 + 惊喜行 + 彩带层）---
html = ('<div id="top46"><div id="topTitle46">点击奶蛙24下有惊喜</div>'
        '<div><span id="clickCount46">✖️0下</span></div>'
        '<div id="surprise46">🎉 惊喜！奶蛙祝你圣诞快乐 🎄</div></div>\n'
        '<div id="confetti46"></div>\n')
assert s.count('<div id="stage"') == 1
s = s.replace('<div id="stage"', html + '<div id="stage"', 1)

# --- 3) 纯函数：计数与惊喜判定（测试真跑）---
pure = """
// ---- 第46版：点击计数（纯函数，测试真跑）----
// 点一下奶蛙记1下；每满24下出一次惊喜（24、48、72…）
function click46Next(count) {
  const next = count + 1;
  return { count: next, surprise: next % 24 === 0 };
}
function click46Label(count) { return '✖️' + count + '下'; }
"""
anchor = "// ---- 纯函数（测试会把这一段抽出来真跑）----"
assert s.count(anchor) == 1
s = s.replace(anchor, anchor + pure, 1)

# --- 4) 点击逻辑：只数点在奶蛙身上的轻点 ---
old_end = """function endDrag(e) {
  if (!down) return;
  const moved = Math.hypot(e.clientX - down.x, e.clientY - down.y);
  if (moved < 6 && performance.now() - down.t < 400 && laughStart < 0) {
    laughStart = performance.now();
  }"""
new_end = """let clickCount46 = 0;
let surpriseTimer46 = 0;
function showSurprise46() {
  const box = document.getElementById('surprise46');
  box.classList.remove('show46'); void box.offsetWidth;
  box.classList.add('show46');
  clearTimeout(surpriseTimer46);
  surpriseTimer46 = setTimeout(
    () => box.classList.remove('show46'), 4200);
  const layer = document.getElementById('confetti46');
  const colors = ['#e63946', '#ffe066', '#ffffff', '#7bd88a',
                  '#ffb703', '#90e0a8'];
  for (let i = 0; i < 90; i++) {
    const p = document.createElement('i');
    const size = 6 + Math.random() * 8;
    p.style.left = (Math.random() * 100) + '%';
    p.style.width = size + 'px';
    p.style.height = (size * (0.5 + Math.random())) + 'px';
    p.style.background = colors[i % colors.length];
    p.style.setProperty('--drift46',
      ((Math.random() - 0.5) * 180) + 'px');
    p.style.setProperty('--spin46',
      ((Math.random() - 0.5) * 1080) + 'deg');
    p.style.animationDuration = (2.2 + Math.random() * 1.8) + 's';
    p.style.animationDelay = (Math.random() * 0.5) + 's';
    layer.appendChild(p);
    setTimeout(() => p.remove(), 5000);
  }
  laughStart = performance.now(); // 惊喜时奶蛙仰头大笑
}
function countClick46() {
  const r = click46Next(clickCount46);
  clickCount46 = r.count;
  const el = document.getElementById('clickCount46');
  el.textContent = click46Label(clickCount46);
  el.classList.remove('pop46'); void el.offsetWidth;
  el.classList.add('pop46');
  if (r.surprise) showSurprise46();
}
function endDrag(e) {
  if (!down) return;
  const moved = Math.hypot(e.clientX - down.x, e.clientY - down.y);
  if (moved < 6 && performance.now() - down.t < 400) {
    // 第46版：点在奶蛙身上才计数（点空白不算、拖动不算）；
    // 正在大笑时也照样计数，连点24下不用等笑完
    if (down.onBody) countClick46();
    if (laughStart < 0) laughStart = performance.now();
  }"""
assert s.count(old_end) == 1
s = s.replace(old_end, new_end, 1)

(here / "naiwa-lesson-46.html").write_text(s, encoding="utf-8")
print("source built", len(s))

# --- 5) 单文件版：three.js 内嵌，零外网依赖（同第45版做法）---
three = (here.parent / "lesson-20261217-naiwa-lesson-12"
         / "three.module.js").read_text(encoding="utf-8")
three = three.replace("\nexport {", "\nconst THREE = {", 1)
assert "export {" not in three
single = s.replace(
    "import * as THREE from './three.module.js'; // 同仓库本地库，微信里不依赖外网CDN",
    "// three.js r160 内嵌（单文件版，零外网依赖，微信里能打开）\n" + three, 1)
assert "./three.module.js" not in single and "importmap" not in single
assert not re.search(r'src="https?://', single)
assert "点击奶蛙24下有惊喜" in single
(here / "naiwa-3d-46.html").write_text(single, encoding="utf-8")
print("single built", len(single))
