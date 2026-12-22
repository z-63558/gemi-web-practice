import base64, pathlib, re, shutil
here = pathlib.Path(__file__).parent
prev = here.parent / "lesson-20261222-naiwa-lesson-51"
# 第52版：子俊张 2026-12-22 15:31 发来原视频（抖音
# 天冷冷. Last Christmas嘶吼版，17.8秒），去掉画面
# 保留音频嵌进页面，替换第50/51版的Apple 30秒试听。
# 音频：AAC立体声44.1kHz约63kbps，提取原样141KB，
# base64内嵌（约188KB），点开关直接响、不用联网、循环。
# 音乐区位置/音量杆同第51版，其他全不动。
s = (prev / "naiwa-lesson-51.html").read_text(encoding="utf-8")
shutil.copyfile(prev / "naiwa_blender.py", here / "naiwa_blender.py")

audio = (here / "shihou.m4a").read_bytes()
b64 = base64.b64encode(audio).decode()
old = re.search(r'<audio id="audio50" crossorigin="anonymous" '
                r'src="https://[^"]+" loop preload="none"></audio>', s)
assert old, "audio tag not found"
new = (f'<audio id="audio50" src="data:audio/mp4;base64,{b64}" '
       'loop preload="none"></audio>')
s = s[:old.start()] + new + s[old.end():]

(here / "naiwa-lesson-52.html").write_text(s, encoding="utf-8")
print("source built", len(s), "audio bytes", len(audio))

three = (here.parent / "lesson-20261217-naiwa-lesson-12"
         / "three.module.js").read_text(encoding="utf-8")
three = three.replace("\nexport {", "\nconst THREE = {", 1)
assert "export {" not in three
single = s.replace(
    "import * as THREE from './three.module.js'; // 同仓库本地库，微信里不依赖外网CDN",
    "// three.js r160 内嵌（单文件版，零外网依赖，微信里能打开）\n" + three, 1)
assert "./three.module.js" not in single and "importmap" not in single
assert not re.search(r'<script[^>]+src="https?://', single)
assert "audio-ssl.itunes.apple.com" not in single  # 不再联网加载试听
(here / "naiwa-3d-52.html").write_text(single, encoding="utf-8")
print("single built", len(single))
