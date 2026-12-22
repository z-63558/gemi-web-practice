import pathlib, re, shutil
here = pathlib.Path(__file__).parent
prev = here.parent / "lesson-20261222-naiwa-lesson-52"
# 第53版：子俊张 2026-12-22 16:17，惊喜场景再加：
# 雪花从最上面飘到最底下不停；上方写「恭喜你仲佳怡，
# 你完成了挑战，你的圣诞礼物惊喜已放在：」（逐字）；
# 字体颜色按背景主题挑（深绿圆润粗体+白描边，配雪夜
# 窗户的圣诞绿）；背景再加一点四叶草元素。
# 24下之前与第52版完全一样。
s = (prev / "naiwa-lesson-52.html").read_text(encoding="utf-8")
shutil.copyfile(prev / "naiwa_blender.py", here / "naiwa_blender.py")

# 1) CSS：惊喜文字、雪花画布、四叶草
css = """
  /* 第53版惊喜场景：雪花+恭喜文字+四叶草 */
  #snow53{position:fixed;inset:0;z-index:4;display:none;
    pointer-events:none}
  body.surprise52 #snow53{display:block}
  #gift53{position:fixed;z-index:5;display:none;left:0;right:0;
    top:calc(env(safe-area-inset-top,0px) + 7dvh);
    padding:0 28px;text-align:center;pointer-events:none;
    font-family:"PingFang SC","Hiragino Sans GB","Microsoft YaHei",
      sans-serif;
    font-size:clamp(22px,6.2vw,34px);font-weight:800;
    line-height:1.55;letter-spacing:.04em;color:#1e6b3a;
    text-shadow:0 2px 0 #ffffff,2px 0 0 #ffffff,
      -2px 0 0 #ffffff,0 -2px 0 #ffffff,
      0 4px 14px rgba(255,255,255,.85)}
  body.surprise52 #gift53{display:block}
  .clover53{position:fixed;z-index:4;display:none;
    pointer-events:none;opacity:.9;
    filter:drop-shadow(0 1px 2px rgba(255,255,255,.7))}
  body.surprise52 .clover53{display:block}
</style>"""
assert s.count("</style>") == 1
s = s.replace("</style>", css, 1)

# 2) 元素：雪花画布 + 文字（逐字，不添字）
old = '<div id="surprise52"></div>'
assert s.count(old) == 1
s = s.replace(old, old + '\n<canvas id="snow53"></canvas>'
               '\n<div id="gift53">恭喜你仲佳怡，你完成了挑战，'
               '你的圣诞礼物惊喜已放在：</div>', 1)

# 3) JS：惊喜触发时启动雪花（顶到底循环不停）+ 撒四叶草
old = """    document.body.classList.add('surprise52');"""
assert s.count(old) == 1
s = s.replace(old, old + """
    startSnow53();""", 1)

snow_js = """
  // 第53版：雪花从最上面飘到最底下，循环不停；
  // 背景撒一点四叶草（固定位置，不挡窗户主体）。
  var snowStarted53 = false;
  function startSnow53() {
    if (snowStarted53) return;
    snowStarted53 = true;
    var cv = document.getElementById('snow53');
    var cx = cv.getContext('2d');
    var W = 0, H = 0, flakes = [];
    function resize() {
      W = cv.width = window.innerWidth;
      H = cv.height = window.innerHeight;
    }
    resize();
    window.addEventListener('resize', resize);
    for (var i = 0; i < 130; i++) flakes.push({
      x: Math.random(), y: Math.random(),
      r: 1.2 + Math.random() * 3.2,
      v: 0.35 + Math.random() * 0.85,
      sway: Math.random() * Math.PI * 2,
      swayV: 0.008 + Math.random() * 0.02,
      o: 0.45 + Math.random() * 0.55
    });
    (function tick() {
      cx.clearRect(0, 0, W, H);
      cx.fillStyle = '#ffffff';
      for (var j = 0; j < flakes.length; j++) {
        var f = flakes[j];
        f.y += f.v / H * 1.6;
        f.sway += f.swayV;
        if (f.y > 1.02) { f.y = -0.02; f.x = Math.random(); }
        var px = f.x * W + Math.sin(f.sway) * 14;
        cx.globalAlpha = f.o;
        cx.beginPath();
        cx.arc(px, f.y * H, f.r, 0, Math.PI * 2);
        cx.fill();
      }
      cx.globalAlpha = 1;
      requestAnimationFrame(tick);
    })();
    var spots = [
      [6,10,30,-18],[88,8,26,24],[14,26,22,40],[80,24,32,-30],
      [4,42,24,12],[93,40,22,-42],[10,86,30,20],[86,88,28,-14],
      [22,94,22,36],[70,95,24,-26],[46,6,20,10],[60,16,18,-38]
    ];
    spots.forEach(function (sp) {
      var d = document.createElement('div');
      d.className = 'clover53';
      d.style.left = sp[0] + 'vw';
      d.style.top = sp[1] + 'dvh';
      d.style.width = sp[2] + 'px';
      d.style.height = sp[2] + 'px';
      d.style.transform = 'rotate(' + sp[3] + 'deg)';
      d.innerHTML =
        '<svg viewBox="0 0 100 100" width="100%" height="100%">' +
        '<g fill="#2e9e4f">' +
        '<circle cx="35" cy="35" r="24"/><circle cx="65" cy="35" r="24"/>' +
        '<circle cx="35" cy="65" r="24"/><circle cx="65" cy="65" r="24"/>' +
        '</g><path d="M50 55 Q54 80 44 96" stroke="#1e6b3a" ' +
        'stroke-width="6" fill="none" stroke-linecap="round"/></svg>';
      document.body.appendChild(d);
    });
  }
})();
"""
# 插到音乐 IIFE 结尾前（最后一个 })(); 之前）
idx = s.rindex("})();")
s = s[:idx] + snow_js.strip()[:-len("})();")] + "\n" + s[idx:]

(here / "naiwa-lesson-53.html").write_text(s, encoding="utf-8")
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
(here / "naiwa-3d-53.html").write_text(single, encoding="utf-8")
print("single built", len(single))
