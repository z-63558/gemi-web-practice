import base64, io, pathlib, re, shutil
from PIL import Image
here = pathlib.Path(__file__).parent
prev = here.parent / "lesson-20261220-naiwa-lesson-41"
p = here / "naiwa-lesson-42.html"
# 从第41版源页面重建；只换背景（子俊张 2026-12-20 16:47
# 选第6张圣诞背景：浅蓝底圣诞老人/小鹿/雪人贴图），
# 模型、左侧竖排滑杆、无字体全保留。背景图内嵌单文件。
s = (prev / "naiwa-lesson-41.html").read_text(encoding="utf-8")

def rep(old, new, n=1):
    global s
    assert old in s, old[:200]
    s = s.replace(old, new, n)

shutil.copyfile(prev / "naiwa_blender.py", here / "naiwa_blender.py")

# 背景图：原图1920px/760KB，压到1024px/q85约180KB再内嵌，
# 手机上看不出差别，微信打开不用等外网加载
img = Image.open(here.parent / "naiwa-xmas-bg-chosen.jpg")
buf = io.BytesIO()
img.resize((1024, 1024), Image.LANCZOS).save(
    buf, "JPEG", quality=85, optimize=True)
b64 = base64.b64encode(buf.getvalue()).decode()
print("bg jpeg bytes", len(buf.getvalue()), "b64", len(b64))

# CSS 背景：浅蓝底色兜底 + 贴图平铺（原图本身就是可平铺图案，
# 每块约460px，圣诞老人/小鹿/雪人大小适中不抢模型）
rep("html,body{margin:0;height:100%;overflow:hidden;background:#e6e4df}",
    "html,body{margin:0;height:100%;overflow:hidden;background:#a8c3ec}\n"
    "  body{background-image:url(data:image/jpeg;base64," + b64 + ");\n"
    "    background-size:460px 460px;background-repeat:repeat;\n"
    "    background-position:center}")

# 渲染器透明，CSS 圣诞背景透出来；地面阴影保留
rep("renderer = new THREE.WebGLRenderer({ antialias: true });",
    "renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true });")
rep("scene.background = new THREE.Color(0xe6e4df);",
    "scene.background = null; // 第42版：透明，露出页面圣诞背景\n"
    "renderer.setClearColor(0x000000, 0);")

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
assert "data:image/jpeg;base64," in single
(here / "naiwa-3d-42.html").write_text(single, encoding="utf-8")
print("single built", len(single))
