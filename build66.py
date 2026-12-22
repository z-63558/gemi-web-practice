import pathlib, re, shutil
here = pathlib.Path(__file__).parent
prev = here.parent / "lesson-20261222-naiwa-lesson-65"
# 第66版：65自查对照视频差距：肚皮边缘模糊、两侧黄边宽、
# 身体色偏芥末、眼睛偏大正面、腿短粗、脚大厚。
# 针对改：肚皮更宽边缘更清楚、身体更亮金黄、眼睛收小、
# 腿再收细、脚变扁。拖拽/帽子不动。
s = (prev / "naiwa-lesson-65.html").read_text(encoding="utf-8")
shutil.copyfile(prev / "naiwa_blender.py", here / "naiwa_blender.py")

repls = [
    ("const BELLY = { cy: -0.30, a: 0.62, b: 0.72, maxLift: 0.028,\n                edgeLift: 0.003, blendStart: 0.86 };",
     "const BELLY = { cy: -0.30, a: 0.66, b: 0.72, maxLift: 0.028,\n                edgeLift: 0.003, blendStart: 0.94 };"),
    ("const BODY28 = 0xf0b93e; // 第65版按视频：饱和金黄",
     "const BODY28 = 0xf5c542; // 第66版按视频：明亮金黄"),
    ("const FACE40 = { ...FACE39, eyeR: 0.104, pupilR: 0.061, rimR: 0.106,",
     "const FACE40 = { ...FACE39, eyeR: 0.096, pupilR: 0.056, rimR: 0.098,"),
    ("  [-1.26, 0.38, 0.04, 0.205, 0.195],  // 大腿渐细",
     "  [-1.26, 0.38, 0.04, 0.188, 0.180],  // 大腿渐细"),
    ("  [-1.42, 0.405, 0.06, 0.148, 0.144],",
     "  [-1.42, 0.405, 0.06, 0.136, 0.132],"),
    ("  instep26: true, ankleV: 0.24, heelThick: 0.20, ankleThick: 0.305,\n  toeThick: 0.20, toeRoll: 0.048, toeRollStart: 0.76,",
     "  instep26: true, ankleV: 0.24, heelThick: 0.16, ankleThick: 0.25,\n  toeThick: 0.155, toeRoll: 0.048, toeRollStart: 0.76,"),
]
for old, new in repls:
    assert s.count(old) == 1, old
    s = s.replace(old, new, 1)

(here / "naiwa-lesson-66.html").write_text(s, encoding="utf-8")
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
(here / "naiwa-3d-66.html").write_text(single, encoding="utf-8")
print("single built", len(single))
