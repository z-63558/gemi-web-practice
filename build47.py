import pathlib, re, shutil
here = pathlib.Path(__file__).parent
prev = here.parent / "lesson-20261221-naiwa-lesson-46"
# 第47版：按子俊张 2026-12-21 22:07 纠正第46版，只做UI：
# 1) 删掉自作主张加的惊喜（彩带/圣诞快乐字），惊喜等他以后教；
# 2) 点一次奶蛙笑一次，动画没完成前再点不算，笑完次数才+1；
# 3) 次数去掉「下」，换有趣UI：🐸 ✖️N /24 + 金色进度条；
# 4) 标题改「点击奶蛙24下有惊喜哦🙄💅🏼」。
# 模型/背景/滑杆/拖拉伸/拖空白旋转全保留，其他不动。
s = (prev / "naiwa-lesson-46.html").read_text(encoding="utf-8")
shutil.copyfile(prev / "naiwa_blender.py", here / "naiwa_blender.py")

# --- 1) CSS：删惊喜/彩带样式，计数换新UI ---
css_old = re.search(r"  #clickCount46\{.*?\n</style>", s, re.S)
assert css_old, "css block not found"
css_new = """  /* 第47版次数UI：🐸 ✖️N /24 + 进度条，笑的时候变淡提示等一下 */
  #clickCount46{display:inline-block;margin-top:12px;min-width:min(250px,64vw);
    color:#ffffff;background:rgba(20,83,45,.62);border-radius:24px;
    padding:8px 22px 12px;box-shadow:0 3px 12px rgba(0,0,0,.28);
    text-shadow:0 1px 3px rgba(0,0,0,.45);transition:opacity .25s}
  #clickCount46.waiting47{opacity:.72}
  .countRow47{display:flex;align-items:baseline;justify-content:center;
    gap:8px;line-height:1.15}
  .countFrog47{font-size:clamp(22px,6vw,32px)}
  #clickCount46.waiting47 .countFrog47{display:inline-block;
    animation:bounce47 .5s ease infinite alternate}
  @keyframes bounce47{from{transform:translateY(0) rotate(-6deg)}
    to{transform:translateY(-5px) rotate(6deg)}}
  #countNum47{font-size:clamp(26px,7vw,38px);font-weight:800;
    letter-spacing:1px}
  .countTotal47{font-size:clamp(16px,4.4vw,22px);font-weight:700;
    opacity:.85}
  #countBar47{display:block;height:10px;margin-top:7px;border-radius:999px;
    background:rgba(255,255,255,.35);overflow:hidden}
  #countFill47{display:block;height:100%;width:0%;border-radius:999px;
    background:linear-gradient(90deg,#ffe066,#ffb703,#7bd88a);
    transition:width .45s ease}
  #clickCount46.pop46{animation:pop46 .28s ease}
  @keyframes pop46{0%{transform:scale(1)}45%{transform:scale(1.12)}
    100%{transform:scale(1)}}
</style>"""
s = s[:css_old.start()] + css_new + s[css_old.end():]

# --- 2) HTML：标题改字，计数新UI，删惊喜行和彩带层 ---
html_old = ('<div id="top46"><div id="topTitle46">点击奶蛙24下有惊喜</div>'
            '<div><span id="clickCount46">✖️0下</span></div>'
            '<div id="surprise46">🎉 惊喜！奶蛙祝你圣诞快乐 🎄</div></div>\n'
            '<div id="confetti46"></div>\n')
html_new = ('<div id="top46"><div id="topTitle46">点击奶蛙24下有惊喜哦🙄💅🏼</div>'
            '<div><span id="clickCount46">'
            '<span class="countRow47"><span class="countFrog47">🐸</span>'
            '<span id="countNum47">✖️0</span>'
            '<span class="countTotal47">/ 24</span></span>'
            '<span id="countBar47"><span id="countFill47"></span></span>'
            '</span></div></div>\n')
assert s.count(html_old) == 1
s = s.replace(html_old, html_new, 1)

# --- 3) 纯函数：计数不带「下」，加进度；删惊喜判定 ---
pure_old = re.search(
    r"// ---- 第46版：点击计数（纯函数，测试真跑）----.*?"
    r"function click46Label\(count\) \{ return '✖️' \+ count \+ '下'; \}\n",
    s, re.S)
assert pure_old, "pure block not found"
pure_new = """// ---- 第47版：点击计数（纯函数，测试真跑）----
// 只做UI，惊喜等子俊张以后教；次数不带「下」
function click47Next(count) { return count + 1; }
function click47Label(count) { return '✖️' + count; }
function click47Progress(count) {
  return Math.min(100, Math.max(0, count / 24 * 100));
}
"""
s = s[:pure_old.start()] + pure_new + s[pure_old.end():]

# --- 4) 大笑完成才计数：pending 标记 + 动画结束钩子 ---
assert s.count("let laughStart = -1;") == 1
s = s.replace("let laughStart = -1;",
              "let laughStart = -1;\nlet pendingClick47 = false; // 第47版：笑完才计数", 1)
old_finish = "    if (t >= 1) { laughStart = -1; }"
new_finish = ("    if (t >= 1) { laughStart = -1;\n"
              "      if (pendingClick47) { pendingClick47 = false;\n"
              "        countClick47(); } }")
assert s.count(old_finish) == 1
s = s.replace(old_finish, new_finish, 1)

# --- 5) 点击逻辑：删惊喜函数；笑没完再点不算；点空白不笑不计数 ---
logic_old = re.search(r"let clickCount46 = 0;.*?function endDrag\(e\) \{.*?\n\}\n",
                      s, re.S)
assert logic_old, "logic block not found"
logic_new = """let clickCount47 = 0;
function countClick47() {
  clickCount47 = click47Next(clickCount47);
  document.getElementById('countNum47').textContent =
    click47Label(clickCount47);
  document.getElementById('countFill47').style.width =
    click47Progress(clickCount47) + '%';
  const el = document.getElementById('clickCount46');
  el.classList.remove('waiting47');
  el.classList.remove('pop46'); void el.offsetWidth;
  el.classList.add('pop46');
}
function endDrag(e) {
  if (!down) return;
  const moved = Math.hypot(e.clientX - down.x, e.clientY - down.y);
  if (moved < 6 && performance.now() - down.t < 400 && down.onBody) {
    // 第47版：点一次奶蛙笑一次；动画没完成前再点不算，
    // 笑完次数才+1（pendingClick47 在 applyPose 结束时结算）
    if (laughStart < 0) {
      laughStart = performance.now();
      pendingClick47 = true;
      document.getElementById('clickCount46')
        .classList.add('waiting47');
    }
  }
  stretch.active = false; stretch.tx = 0; stretch.ty = 0;
  down = null;
}
"""
s = s[:logic_old.start()] + logic_new + s[logic_old.end():]

# 惊喜相关痕迹清干净（注释里提一句删掉的不算，代码/文字全删）
for bad in ("surprise46", "confetti46", "showSurprise46",
            "奶蛙祝你圣诞快乐", "✖️0下", "click46Next", "click46Label"):
    assert bad not in s, bad
assert "点击奶蛙24下有惊喜哦🙄💅🏼" in s

(here / "naiwa-lesson-47.html").write_text(s, encoding="utf-8")
print("source built", len(s))

# --- 6) 单文件版：three.js 内嵌，零外网依赖 ---
three = (here.parent / "lesson-20261217-naiwa-lesson-12"
         / "three.module.js").read_text(encoding="utf-8")
three = three.replace("\nexport {", "\nconst THREE = {", 1)
assert "export {" not in three
single = s.replace(
    "import * as THREE from './three.module.js'; // 同仓库本地库，微信里不依赖外网CDN",
    "// three.js r160 内嵌（单文件版，零外网依赖，微信里能打开）\n" + three, 1)
assert "./three.module.js" not in single and "importmap" not in single
assert not re.search(r'src="https?://', single)
assert "点击奶蛙24下有惊喜哦🙄💅🏼" in single
(here / "naiwa-3d-47.html").write_text(single, encoding="utf-8")
print("single built", len(single))
