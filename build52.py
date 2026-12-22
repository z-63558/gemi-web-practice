import base64, io, pathlib, re, shutil
from PIL import Image
here = pathlib.Path(__file__).parent
prev = here.parent / "lesson-20261222-naiwa-lesson-51"
# 第52版（惊喜版）：子俊张 2026-12-22 15:40 教的惊喜——
# 点击到24下之后，所有的东西全部消失，换成他发的背景图
# （雪夜窗户小熊小猫粉色角色），再加上嘶吼版音乐和
# 音量调节器（右侧🎵按钮+竖音量杆保留，控制嘶吼版）。
# 24下之前与第51版完全一样（试听开关照常）。
s = (prev / "naiwa-lesson-51.html").read_text(encoding="utf-8")
shutil.copyfile(prev / "naiwa_blender.py", here / "naiwa_blender.py")

# 惊喜背景图：他发的原图 1179x2074，缩到宽900压jpeg内嵌
src_img = pathlib.Path(
    "/home/hatch/workspace/user/files/"
    "4D066D20-3A46-44C4-9F9E-E792B11DBDCF-photo-"
    "6B524388-EA47-4F3F-B516-0EB8E9E28724.jpg")
im = Image.open(src_img).convert("RGB")
im = im.resize((900, round(im.height * 900 / im.width)))
buf = io.BytesIO(); im.save(buf, "JPEG", quality=82)
bg_bytes = buf.getvalue()
(here / "surprise-bg52.jpg").write_bytes(bg_bytes)
bg_b64 = base64.b64encode(bg_bytes).decode()
audio_b64 = base64.b64encode((here / "shihou.m4a").read_bytes()).decode()
print("bg bytes", len(bg_bytes), "audio b64", len(audio_b64))

# 1) CSS：惊喜层 + 全部消失（只留音乐区）
css = ("""
  /* 第52版惊喜：24下后全部消失，只剩惊喜背景+音乐区 */
  #surprise52{position:fixed;inset:0;z-index:3;display:none;
    background:url(data:image/jpeg;base64,""" + bg_b64 + """)
    center/cover no-repeat}
  body.surprise52{background:#c9ced6}
  body.surprise52 #surprise52{display:block}
  body.surprise52 #rail,body.surprise52 #top46,
  body.surprise52 #stage,body.surprise52 #fallback{display:none}
</style>""")
assert s.count("</style>") == 1
s = s.replace("</style>", css, 1)

# 2) 惊喜层 + 嘶吼音频元素
old = '<div id="musicBox51">'
assert s.count(old) == 1
s = s.replace(old, '<div id="surprise52"></div>\n' + old, 1)
old = 'loop preload="none"></audio>'
assert s.count(old) == 1
s = s.replace(old, old + '\n<audio id="audio52" '
               f'src="data:audio/mp4;base64,{audio_b64}" '
               'loop preload="none"></audio>', 1)

# 3) 主脚本钩子：第24下笑完计数时触发惊喜；
#    第24下按下时先静音预热嘶吼音频（手机自动播放限制）
old = """  const el = document.getElementById('clickCount46');
  el.classList.remove('waiting47');"""
assert s.count(old) == 1
s = s.replace(old, """  if (clickCount47 === 24 && window.__surprise52)
    window.__surprise52(); // 第52版：24下惊喜
""" + old, 1)
old = """    if (laughStart < 0) {
      laughStart = performance.now();
      pendingClick47 = true;"""
assert s.count(old) == 1
s = s.replace(old, """    if (laughStart < 0) {
      laughStart = performance.now();
      pendingClick47 = true;
      if (clickCount47 === 23 && window.__prime52)
        window.__prime52(); // 第24下：预热惊喜音频""", 1)

# 4) 音乐脚本：开关/音量杆在惊喜后改控制嘶吼版
start = s.index("<script>\n// 第50版音乐开关")
end = s.index("</script>", start)
music = """<script>
// 第50/51版音乐开关+音量杆；第52版：24下惊喜后全部消失，
// 换惊喜背景，开关和音量杆改控制嘶吼版（内嵌音频循环）。
(function () {
  var btn = document.getElementById('music50');
  var audio = document.getElementById('audio50');   // 30秒试听
  var shihou = document.getElementById('audio52');  // 嘶吼版
  var vol = document.getElementById('volume51');
  var active = audio;      // 开关当前控制哪首
  var primed52 = false;    // 嘶吼静音预热中
  var ctx51 = null, gains = {};
  function applyVolume51() {
    var v = Number(vol.value) / 100;
    audio.volume = v;
    if (gains.audio50) gains.audio50.gain.value = v;
    if (!primed52) {
      shihou.volume = v;
      if (gains.audio52) gains.audio52.gain.value = v;
    }
  }
  function ensureGain51(el) {
    // iPhone 上 audio.volume 改不了，用 GainNode 调音量
    if (gains[el.id] || !window.AudioContext) return;
    try {
      if (!ctx51) ctx51 = new AudioContext();
      var src = ctx51.createMediaElementSource(el);
      var g = ctx51.createGain();
      src.connect(g); g.connect(ctx51.destination);
      gains[el.id] = g;
      if (ctx51.state === 'suspended') ctx51.resume();
      applyVolume51();
    } catch (e) { /* 退回 audio.volume */ }
  }
  vol.addEventListener('input', applyVolume51);
  vol.addEventListener('pointerdown', function (e) {
    e.stopPropagation(); // 拖音量不触发拖拽/旋转
  });
  applyVolume51();
  function setPlaying(on) {
    btn.classList.toggle('playing50', on);
    btn.setAttribute('aria-pressed', on ? 'true' : 'false');
  }
  btn.addEventListener('click', function (e) {
    e.stopPropagation();
    if (active.paused) {
      ensureGain51(active);
      var p = active.play();
      if (p && p.catch) p.catch(function () { setPlaying(false); });
    } else {
      active.pause();
    }
  });
  btn.addEventListener('pointerdown', function (e) {
    e.stopPropagation(); // 不触发拖拽/旋转
  });
  [audio, shihou].forEach(function (el) {
    el.addEventListener('play', function () {
      if (el === active && !primed52) setPlaying(true);
    });
    el.addEventListener('pause', function () {
      if (el === active) setPlaying(false);
    });
  });
  // 第24下按下：借这次点击静音预热嘶吼，笑完揭晓时
  // 手机才允许直接出声；预热失败就等用户点开关。
  window.__prime52 = function () {
    if (primed52 || active === shihou) return;
    primed52 = true;
    ensureGain51(shihou);
    shihou.volume = 0;
    if (gains.audio52) gains.audio52.gain.value = 0;
    var p = shihou.play();
    if (p && p.catch) p.catch(function () { primed52 = false; });
  };
  // 24下笑完：全部消失，换惊喜背景，嘶吼版响起，
  // 右侧开关+音量杆保留并改控制嘶吼版。
  window.__surprise52 = function () {
    if (active === shihou) return;
    document.body.classList.add('surprise52');
    audio.pause();
    active = shihou;
    primed52 = false;
    ensureGain51(shihou);
    try { shihou.currentTime = 0; } catch (e) {}
    applyVolume51();
    var p = shihou.play();
    if (p && p.catch) p.catch(function () { setPlaying(false); });
    setPlaying(!shihou.paused);
  };
})();
"""
s = s[:start] + music + s[end:]

(here / "naiwa-lesson-52.html").write_text(s, encoding="utf-8")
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
(here / "naiwa-3d-52.html").write_text(single, encoding="utf-8")
print("single built", len(single))
