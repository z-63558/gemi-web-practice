import pathlib, re, shutil
here = pathlib.Path(__file__).parent
prev = here.parent / "lesson-20261222-naiwa-lesson-50"
# 第51版：子俊张 2026-12-22 15:26：音乐按钮移到奶蛙右边
# 小猫头像那里，并加上音乐声音大小调节器竖着的。
# 位置：右侧、垂直约57%高（实开截图里奶蛙正右边小猫
# 头像同高处），按钮下加竖音量杆（样式同硬度/阻尼：
# 黑字「音量」白杆蓝圆圈，上大下小，默认80）。
# 音量实现：audio.volume + WebAudio GainNode 双保险
# （iPhone Safari 不让网页改 audio.volume，GainNode 可以；
# 试听音源带 CORS *，跨源接 GainNode 不会静音）。
# 其他不动：第50版模型/标题/计数/表情/背景/滑杆/试听循环。
s = (prev / "naiwa-lesson-50.html").read_text(encoding="utf-8")
shutil.copyfile(prev / "naiwa_blender.py", here / "naiwa_blender.py")

# --- CSS：按钮改到右侧小猫处 + 竖音量杆 ---
old_css = """  /* 第50版右下角音乐开关：圆形按钮，关时灰、开时转起来 */
  #music50{position:fixed;z-index:4;cursor:pointer;
    right:calc(env(safe-area-inset-right,0px) + 18px);
    bottom:calc(env(safe-area-inset-bottom,0px) + 18px);
    width:58px;height:58px;border-radius:50%;border:2px solid #14532d;"""
new_css = """  /* 第51版音乐区：奶蛙右边小猫头像处（右侧、约57%高），
     圆形开关下加竖音量杆；关时灰、开时转起来 */
  #musicBox51{position:fixed;z-index:4;top:57%;
    transform:translateY(-50%);
    right:calc(env(safe-area-inset-right,0px) + 10px);
    display:flex;flex-direction:column;align-items:center;gap:10px}
  #music50{cursor:pointer;
    width:58px;height:58px;border-radius:50%;border:2px solid #14532d;"""
assert s.count(old_css) == 1
s = s.replace(old_css, new_css, 1)

vol_css = """
  .vwrap51{position:relative;width:30px;height:min(18dvh,140px)}
  .vwrap51 input{position:absolute;top:50%;left:50%;margin:0;
    width:min(18dvh,140px);height:30px;cursor:pointer;
    transform:translate(-50%,-50%) rotate(-90deg);
    -webkit-appearance:none;appearance:none;background:transparent;
    touch-action:none}
  .vwrap51 input::-webkit-slider-runnable-track{height:6px;
    border-radius:3px;background:#ffffff}
  .vwrap51 input::-webkit-slider-thumb{-webkit-appearance:none;
    appearance:none;width:26px;height:26px;margin-top:-10px;
    border-radius:50%;background:#2478e0;border:2px solid #155aab;
    box-shadow:0 1px 4px rgba(0,0,0,.25)}
  .vwrap51 input::-moz-range-track{height:6px;border-radius:3px;
    background:#ffffff}
  .vwrap51 input::-moz-range-thumb{width:22px;height:22px;
    border-radius:50%;background:#2478e0;border:2px solid #155aab;
    box-shadow:0 1px 4px rgba(0,0,0,.25)}
"""
assert s.count("</style>") == 1
s = s.replace("</style>", vol_css + "</style>", 1)

# --- HTML：按钮+音量杆装进右侧容器，audio 加 crossorigin ---
old_html = ('<button id="music50" type="button" aria-label="音乐开关" '
            'aria-pressed="false">🎵</button>\n')
new_html = ('<div id="musicBox51">' + old_html.strip() +
            '<div class="lab">音量</div>'
            '<div class="vwrap51"><input id="volume51" type="range" '
            'min="0" max="100" step="1" value="80" '
            'aria-label="音乐音量"></div></div>\n')
assert s.count(old_html) == 1
s = s.replace(old_html, new_html, 1)
s = s.replace('<audio id="audio50" src=', 
              '<audio id="audio50" crossorigin="anonymous" src=', 1)

# --- JS：音量杆接 GainNode + audio.volume ---
old_js = """  var btn = document.getElementById('music50');
  var audio = document.getElementById('audio50');"""
new_js = """  var btn = document.getElementById('music50');
  var audio = document.getElementById('audio50');
  var vol = document.getElementById('volume51');
  var gain51 = null;
  function applyVolume51() {
    var v = Number(vol.value) / 100;
    audio.volume = v;
    if (gain51) gain51.gain.value = v;
  }
  function ensureGain51() {
    // iPhone 上 audio.volume 改不了，用 GainNode 调音量
    if (gain51 || !window.AudioContext) return;
    try {
      var ctx = new AudioContext();
      var src = ctx.createMediaElementSource(audio);
      gain51 = ctx.createGain();
      src.connect(gain51); gain51.connect(ctx.destination);
      if (ctx.state === 'suspended') ctx.resume();
      applyVolume51();
    } catch (e) { gain51 = null; }
  }
  vol.addEventListener('input', applyVolume51);
  vol.addEventListener('pointerdown', function (e) {
    e.stopPropagation(); // 拖音量不触发拖拽/旋转
  });
  applyVolume51();"""
assert s.count(old_js) == 1
s = s.replace(old_js, new_js, 1)
s = s.replace("    if (audio.paused) {\n      var p = audio.play();",
              "    if (audio.paused) {\n      ensureGain51();\n"
              "      var p = audio.play();", 1)

(here / "naiwa-lesson-51.html").write_text(s, encoding="utf-8")
print("source built", len(s))

three = (here.parent / "lesson-20261217-naiwa-lesson-12"
         / "three.module.js").read_text(encoding="utf-8")
three = three.replace("\nexport {", "\nconst THREE = {", 1)
assert "export {" not in three
single = s.replace(
    "import * as THREE from './three.module.js'; // 同仓库本地库，微信里不依赖外网CDN",
    "// three.js r160 内嵌（单文件版，零外网依赖，微信里能打开）\n" + three, 1)
assert "./three.module.js" not in single and "importmap" not in single
assert not re.search(r'<script[^>]+src="https?://', single)
(here / "naiwa-3d-51.html").write_text(single, encoding="utf-8")
print("single built", len(single))
