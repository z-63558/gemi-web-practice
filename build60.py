import pathlib, re, shutil
here = pathlib.Path(__file__).parent
prev = here.parent / "lesson-20261222-naiwa-lesson-59"
# 第60版：子俊张 2026-12-22 16:57：帽口太小了，要包裹
# 住头部，白色的毛边再做厚一点。
# 改：帽口半径加大（帽身底口/毛边整圈放大）、帽子压低
# 包住头顶、毛边带加高加厚。光滑毛边保留（无小球簇）。
s = (prev / "naiwa-lesson-59.html").read_text(encoding="utf-8")
shutil.copyfile(prev / "naiwa_blender.py", here / "naiwa_blender.py")

repls = [
    # 帽身底口加大，包裹头顶
    ("const radius59 = (t) => 0.365 * Math.pow(1 - t, 0.62) + 0.018;",
     "const radius59 = (t) => 0.435 * Math.pow(1 - t, 0.62) + 0.018;"),
    # 毛边带：半径加大、高度加厚
    ("new THREE.CylinderGeometry(\n    0.352, 0.372, 0.175, 72, 6, true)",
     "new THREE.CylinderGeometry(\n    0.415, 0.445, 0.250, 72, 6, true)"),
    ("cuff59.position.y = 0.045;",
     "cuff59.position.y = 0.020;"),
    # 毛边上下圆边同步加大加厚
    ("for (const [ry, rr] of [[0.132, 0.352], [-0.042, 0.372]]) {",
     "for (const [ry, rr] of [[0.145, 0.415], [-0.105, 0.445]]) {"),
    ("new THREE.TorusGeometry(rr, 0.030, 18, 72), fur59);",
     "new THREE.TorusGeometry(rr, 0.048, 20, 72), fur59);"),
    # 整体略放大回一点并压低包头
    ("hat55.scale.setScalar(0.78); // 第59版：整体缩小",
     "hat55.scale.setScalar(0.84); // 第60版：帽口放大包头"),
    ("hat55.position.set(0.02, 1.205, 0.180);",
     "hat55.position.set(0.02, 1.165, 0.180);"),
]
for old, new in repls:
    assert s.count(old) == 1, old
    s = s.replace(old, new, 1)

(here / "naiwa-lesson-60.html").write_text(s, encoding="utf-8")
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
(here / "naiwa-3d-60.html").write_text(single, encoding="utf-8")
print("single built", len(single))
