import base64, pathlib, re, shutil
here = pathlib.Path(__file__).parent
prev = here.parent / "lesson-20261220-naiwa-lesson-44"
p = here / "naiwa-lesson-45.html"
# 从第44版源页面重建；子俊张 2026-12-20 23:51 选第10张
# 绿色圣诞背景（深绿底卡通圣诞图案），替换第6张浅蓝背景，
# 四面八方平铺，内嵌单文件。其他不动：模型大小/靠右、
# 黑字白杆蓝圆圈、滑杆、拖拽大笑旋转全保留。
s = (prev / "naiwa-lesson-44.html").read_text(encoding="utf-8")

shutil.copyfile(prev / "naiwa_blender.py", here / "naiwa_blender.py")

# --- 只换背景图：旧浅蓝贴图 -> 第10张深绿贴图 ---
green = (here.parent / "naiwa-xmas-bg-green-chosen.jpg").read_bytes()
green_b64 = base64.b64encode(green).decode("ascii")
old = re.findall(r"data:image/jpeg;base64,([A-Za-z0-9+/=]+)", s)
assert len(old) == 1, len(old)
assert old[0] != green_b64
s = s.replace("data:image/jpeg;base64," + old[0],
              "data:image/jpeg;base64," + green_b64, 1)
# 背景图没加载出来时露出的底色跟着换成深绿图的主色，
# 免得先闪一下浅蓝；平铺尺寸/方式不变（460px repeat）
assert s.count("background:#a8c3ec") == 1
s = s.replace("background:#a8c3ec", "background:#64963f", 1)
assert "background-size:460px 460px" in s
assert "background-repeat:repeat" in s

p.write_text(s, encoding="utf-8")
print("source built", len(s), "green jpg bytes", len(green))

three = (here.parent / "lesson-20261217-naiwa-lesson-12"
         / "three.module.js").read_text(encoding="utf-8")
three = three.replace("\nexport {", "\nconst THREE = {", 1)
assert "export {" not in three
single = s.replace(
    "import * as THREE from './three.module.js'; // 同仓库本地库，微信里不依赖外网CDN",
    "// three.js r160 内嵌（单文件版，零外网依赖，微信里能打开）\n" + three, 1)
assert "./three.module.js" not in single and "importmap" not in single
assert not re.search(r'src="https?://', single)
assert "data:image/jpeg;base64," + green_b64 in single
(here / "naiwa-3d-45.html").write_text(single, encoding="utf-8")
print("single built", len(single))
