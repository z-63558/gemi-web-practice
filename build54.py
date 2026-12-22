import pathlib, re, shutil
here = pathlib.Path(__file__).parent
prev = here.parent / "lesson-20261222-naiwa-lesson-53"
# 第54版：子俊张 2026-12-22 16:21 选了「第一次点页面
# 任何地方就开始放音乐」（浏览器不许打开自动出声，
# 这是最接近自动的办法）。只触发一次；之后开关照常
# 暂停/继续，点别处不会再自动开。其他同第53版。
s = (prev / "naiwa-lesson-53.html").read_text(encoding="utf-8")
shutil.copyfile(prev / "naiwa_blender.py", here / "naiwa_blender.py")

old = """  btn.addEventListener('pointerdown', function (e) {
    e.stopPropagation(); // 不触发拖拽/旋转
  });"""
assert s.count(old) == 1
s = s.replace(old, old + """
  // 第54版：第一次点页面任何地方就开始放音乐（只一次）
  var firstTap54 = false;
  document.addEventListener('pointerdown', function () {
    if (firstTap54) return;
    firstTap54 = true;
    if (active.paused) {
      ensureGain51(active);
      var p = active.play();
      if (p && p.catch) p.catch(function () { setPlaying(false); });
    }
  });""", 1)

(here / "naiwa-lesson-54.html").write_text(s, encoding="utf-8")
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
(here / "naiwa-3d-54.html").write_text(single, encoding="utf-8")
print("single built", len(single))
