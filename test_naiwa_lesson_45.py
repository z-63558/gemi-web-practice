"""第 45 版测试：只换第10张深绿圣诞背景平铺，其他不动。

跑法：python3 test_naiwa_lesson_45.py（需 node）
子俊张 2026-12-20 23:51 选第10张绿色圣诞背景（深绿底
卡通圣诞图案），替换第6张浅蓝背景，四面八方平铺，
内嵌单文件；紧接着第44版做下一版，其他不动。
"""
import base64
import hashlib
import json
import pathlib
import re
import subprocess
import unittest

HERE = pathlib.Path(__file__).parent
HTML = (HERE / "naiwa-lesson-45.html").read_text(encoding="utf-8")
SINGLE = (HERE / "naiwa-3d-45.html").read_text(encoding="utf-8")
PREV = (HERE.parent / "lesson-20261220-naiwa-lesson-44"
        / "naiwa-lesson-44.html").read_text(encoding="utf-8")
GREEN = (HERE.parent / "naiwa-xmas-bg-green-chosen.jpg").read_bytes()
PURE = HTML.split("<script>")[1].split("</script>")[0]
B64 = re.compile(r"data:image/jpeg;base64,([A-Za-z0-9+/=]+)")


def run_js(expr):
    out = subprocess.run(
        ["node"], input=PURE + f"\nconsole.log(JSON.stringify({expr}))",
        capture_output=True, text=True, timeout=30)
    assert out.returncode == 0, out.stderr
    return json.loads(out.stdout)


def strip_bg(s):
    # 去掉背景图数据和底色，剩下的应与第44版逐字相同
    s = B64.sub("data:image/jpeg;base64,<BG>", s)
    return s.replace("background:#64963f", "background:<BG>")


class Test45(unittest.TestCase):
    def test_background_is_green_chosen_tiled(self):
        # 内嵌的正是他选的第10张深绿图（逐字节相同），
        # 旧浅蓝图不在了；平铺尺寸/方式和第44版一样
        found = B64.findall(HTML)
        self.assertEqual(len(found), 1)
        self.assertEqual(
            hashlib.sha256(base64.b64decode(found[0])).hexdigest(),
            hashlib.sha256(GREEN).hexdigest())
        self.assertNotEqual(found[0], B64.findall(PREV)[0])
        self.assertIn("background-size:460px 460px", HTML)
        self.assertIn("background-repeat:repeat", HTML)
        self.assertIn("background-position:center", HTML)
        # 底色换成深绿图主色，旧浅蓝底色没了
        self.assertIn("background:#64963f", HTML)
        self.assertNotIn("#a8c3ec", HTML)

    def test_everything_else_identical_to_44(self):
        # 除背景图和底色外，与第44版逐字相同：模型大小/
        # 靠右、黑字白杆蓝圆圈、滑杆、互动代码全没动
        self.assertEqual(strip_bg(HTML),
                         B64.sub("data:image/jpeg;base64,<BG>", PREV)
                         .replace("background:#a8c3ec",
                                  "background:<BG>"))

    def test_size_right_labels_sliders_kept(self):
        m = run_js("frame44Metrics()")
        self.assertAlmostEqual(m["scale"], 0.715, delta=1e-9)
        for view in (m["portrait"], m["desktop"]):
            self.assertAlmostEqual(view["centerXFrac"], 0.56,
                                   delta=1e-9)
            self.assertGreater(view["topMargin"], 0.30)
        self.assertIn(".lab{font-size:14px;font-weight:700;"
                      "color:#000000;", HTML)
        self.assertEqual(HTML.count("background:#ffffff"), 2)
        self.assertEqual(
            HTML.count("background:#2478e0;border:2px solid #155aab"),
            2)
        self.assertIn('id="stiffness41" type="range" min="20" '
                      'max="300" step="1" value="150"', HTML)
        self.assertIn('id="damping41" type="range" min="1" '
                      'max="40" step="0.1" value="6.5"', HTML)
        body = HTML.split("<body>")[1].split("<script>")[0]
        self.assertEqual(re.sub(r"\s+", "", re.sub(r"<[^>]+>", "", body)),
                         "硬度阻尼")

    def test_model_unchanged_green_eyes(self):
        for key in ("const SECTIONS40", "const FACE40 =",
                    "eyeR: 0.104", "const PALETTE",
                    "loftGeometry", "sweepGeometry",
                    "alpha: true", "scene.background = null"):
            self.assertIn(key, HTML)
        eye = run_js("eye40Metrics()")
        self.assertEqual(eye["exposedDisc40"], 1.0)
        self.assertEqual(eye["exposedGreen40"], 1.0)

    def test_three_interactions_regression(self):
        # 单侧拉伸反边不动、松手抖回、大笑、拖空白旋转都在
        drag = run_js("drag29Metrics()")
        self.assertLess(abs(drag["oppEdgeNew"]), 0.001)
        self.assertLess(drag["releaseNew"], -0.1)
        laugh = run_js("[laughPose(0), laughPose(0.5)]")
        self.assertEqual(laugh[0]["tilt"], 0)
        self.assertGreater(laugh[1]["tilt"], 0.3)
        self.assertGreater(laugh[1]["mouth"], 0.9)
        self.assertIn("yaw = down.yaw + dx * 0.008", HTML)
        self.assertIn("laughStart = performance.now()", HTML)

    def test_single_file_no_external_deps(self):
        self.assertNotIn("importmap", SINGLE)
        self.assertNotIn("./three.module.js", SINGLE)
        self.assertIsNone(re.search(r'src="https?://', SINGLE))
        found = B64.findall(SINGLE)
        self.assertEqual(len(found), 1)
        self.assertEqual(base64.b64decode(found[0]), GREEN)
        self.assertIn("background:#64963f", SINGLE)
        self.assertIn("color:#000000", SINGLE)
        body = SINGLE.split("<body>")[1].split("<script>")[0]
        self.assertEqual(re.sub(r"\s+", "", re.sub(r"<[^>]+>", "", body)),
                         "硬度阻尼")


if __name__ == "__main__":
    unittest.main(verbosity=2)
