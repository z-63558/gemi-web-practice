import pathlib, re, shutil
here = pathlib.Path(__file__).parent
prev = here.parent / "lesson-20261221-naiwa-lesson-49"
# 第50版：子俊张 2026-12-22 15:06 添加音频《All I Want For
# Christmas Is You》（抖音链接，网页版登录墙拿不到音频），
# 右下角音乐开关。15:16 他选：用官方30秒试听片段循环。
# 音源：Apple 官方试听 previewUrl（iTunes lookup
# trackId 1480780254，Mariah Carey，约30秒 AAC），
# 页面点开关才联网加载播放、循环；默认不出声。
# 其他不动：第49版模型/上移/标题/计数封顶/表情/背景/滑杆。
s = (prev / "naiwa-lesson-49.html").read_text(encoding="utf-8")
shutil.copyfile(prev / "naiwa_blender.py", here / "naiwa_blender.py")

PREVIEW = ("https://audio-ssl.itunes.apple.com/itunes-assets/"
           "AudioPreview221/v4/e7/66/cb/"
           "e766cb32-d698-622b-578d-b6958226a113/"
           "mzaf_10070581768790620458.plus.aac.p.m4a")

# --- CSS：右下角音乐开关 ---
css = """
  /* 第50版右下角音乐开关：圆形按钮，关时灰、开时转起来 */
  #music50{position:fixed;z-index:4;cursor:pointer;
    right:calc(env(safe-area-inset-right,0px) + 18px);
    bottom:calc(env(safe-area-inset-bottom,0px) + 18px);
    width:58px;height:58px;border-radius:50%;border:2px solid #14532d;
    background:rgba(255,255,255,.92);font-size:27px;line-height:1;
    display:flex;align-items:center;justify-content:center;padding:0;
    box-shadow:0 4px 14px rgba(0,0,0,.32);
    filter:grayscale(1);opacity:.75;-webkit-tap-highlight-color:transparent}
  #music50.playing50{filter:none;opacity:1;background:#dcfce7;
    animation:spin50 3.2s linear infinite}
  @keyframes spin50{from{transform:rotate(0)}to{transform:rotate(360deg)}}
"""
assert s.count("</style>") == 1
s = s.replace("</style>", css + "</style>", 1)

# --- HTML：开关按钮 + audio（preload none，点了才加载）---
html = ('<button id="music50" type="button" aria-label="音乐开关" '
        'aria-pressed="false">🎵</button>\n'
        f'<audio id="audio50" src="{PREVIEW}" loop preload="none"></audio>\n')
anchor = '<div id="fallback"></div>\n'
assert s.count(anchor) == 1
s = s.replace(anchor, anchor + html, 1)

# --- JS：点开关播放/暂停，30秒试听循环 ---
js = """
<script>
// 第50版音乐开关：官方30秒试听片段循环，点一下播、再点停；
// 默认不出声（手机浏览器也不让自动放）。播放失败保持关状态。
(function () {
  var btn = document.getElementById('music50');
  var audio = document.getElementById('audio50');
  function setPlaying(on) {
    btn.classList.toggle('playing50', on);
    btn.setAttribute('aria-pressed', on ? 'true' : 'false');
  }
  btn.addEventListener('click', function (e) {
    e.stopPropagation();
    if (audio.paused) {
      var p = audio.play();
      if (p && p.catch) p.catch(function () { setPlaying(false); });
    } else {
      audio.pause();
    }
  });
  btn.addEventListener('pointerdown', function (e) {
    e.stopPropagation(); // 不触发拖拽/旋转
  });
  audio.addEventListener('play', function () { setPlaying(true); });
  audio.addEventListener('pause', function () { setPlaying(false); });
})();
</script>
"""
assert s.count("</body>") == 1
s = s.replace("</body>", js + "</body>", 1)

(here / "naiwa-lesson-50.html").write_text(s, encoding="utf-8")
print("source built", len(s))

three = (here.parent / "lesson-20261217-naiwa-lesson-12"
         / "three.module.js").read_text(encoding="utf-8")
three = three.replace("\nexport {", "\nconst THREE = {", 1)
assert "export {" not in three
single = s.replace(
    "import * as THREE from './three.module.js'; // 同仓库本地库，微信里不依赖外网CDN",
    "// three.js r160 内嵌（单文件版，零外网依赖，微信里能打开）\n" + three, 1)
assert "./three.module.js" not in single and "importmap" not in single
# 唯一外链是官方试听音频（点了开关才加载），脚本仍零外链
assert not re.search(r'<script[^>]+src="https?://', single)
assert PREVIEW in single
(here / "naiwa-3d-50.html").write_text(single, encoding="utf-8")
print("single built", len(single))
