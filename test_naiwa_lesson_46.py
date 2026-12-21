"""第 46 版测试：上方加字+点击计数+24下惊喜，其他不动。

跑法：python3 test_naiwa_lesson_46.py（需 node）
子俊张 2026-12-21 21:42：顶上写「点击奶蛙24下有惊喜」，
字体换一个，下面显示点击次数「✖️N下」。基于第45版，
模型/背景/滑杆/拖拽大笑旋转全保留。
"""
import base64
import hashlib
import json
import pathlib
import re
import subprocess
import unittest

HERE = pathlib.Path(__file__).parent
HTML = (HERE / "naiwa-lesson-46.html").read_text(encoding="utf-8")
SINGLE = (HERE / "naiwa-3d-46.html").read_text(encoding="utf-8")
PREV = (HERE.parent / "lesson-20261220-naiwa-lesson-45"
        / "naiwa-lesson-45.html").read_text(encoding="utf-8")
GREEN = (HERE.parent / "naiwa-xmas-bg-green-chosen.jpg").read_bytes()
PURE = HTML.split("<script>")[1].split("</script>")[0]
B64 = re.compile(r"data:image/jpeg;base64,([A-Za-z0-9+/=]+)")


def run_js(expr):
    out = subprocess.run(
        ["node"], input=PURE + f"\nconsole.log(JSON.stringify({expr}))",
        capture_output=True, text=True, timeout=30)
    assert out.returncode == 0, out.stderr
    return json.loads(out.stdout)


class Test46(unittest.TestCase):
    def test_top_text_and_count_label(self):
        self.assertIn('<div id="topTitle46">点击奶蛙24下有惊喜</div>', HTML)
        self.assertIn('<span id="clickCount46">✖️0下</span>', HTML)
        # 标题在计数上面，计数在模型舞台之前（顶上）
        self.assertLess(HTML.index("topTitle46"),
                        HTML.index("clickCount46"))
        self.assertLess(HTML.index("clickCount46"),
                        HTML.index('<div id="stage"'))
        # 换了字体：圆体字打头（iPhone/微信自带，无外网字体）
        self.assertIn('font-family:"Yuanti SC","PingFang SC"', HTML)
        self.assertNotIn("@font-face", HTML)
        # 文字层不挡点击/拖拽
        self.assertIn("pointer-events:none", HTML)

    def test_click_counting_and_surprise_at_24(self):
        seq = run_js(
            "(() => { let c = 0, hits = []; "
            "for (let i = 0; i < 50; i++) { const r = click46Next(c);"
            " c = r.count; if (r.surprise) hits.push(c); } "
            "return { c, hits, label0: click46Label(0),"
            " label24: click46Label(24) }; })()")
        self.assertEqual(seq["c"], 50)
        self.assertEqual(seq["hits"], [24, 48])  # 每满24下惊喜一次
        self.assertEqual(seq["label0"], "✖️0下")
        self.assertEqual(seq["label24"], "✖️24下")
        # 只数点在奶蛙身上的轻点；惊喜时彩带+大笑
        self.assertIn("if (down.onBody) countClick46();", HTML)
        self.assertIn("moved < 6 && performance.now() - down.t < 400",
                      HTML)
        self.assertIn("奶蛙祝你圣诞快乐", HTML)
        self.assertIn("confetti46", HTML)

    def test_everything_else_kept_from_45(self):
        # 背景仍是第10张深绿图平铺460px
        found = B64.findall(HTML)
        self.assertEqual(len(found), 1)
        self.assertEqual(
            hashlib.sha256(base64.b64decode(found[0])).hexdigest(),
            hashlib.sha256(GREEN).hexdigest())
        self.assertIn("background-size:460px 460px", HTML)
        self.assertIn("background:#64963f", HTML)
        # 模型大小/靠右、黑字白杆蓝圆圈、滑杆默认不变
        m = run_js("frame44Metrics()")
        self.assertAlmostEqual(m["scale"], 0.715, delta=1e-9)
        self.assertAlmostEqual(m["portrait"]["centerXFrac"], 0.56,
                               delta=1e-9)
        self.assertIn(".lab{font-size:14px;font-weight:700;"
                      "color:#000000;", HTML)
        self.assertEqual(HTML.count("background:#ffffff"), 2)
        self.assertIn('id="stiffness41" type="range" min="20" '
                      'max="300" step="1" value="150"', HTML)
        self.assertIn('id="damping41" type="range" min="1" '
                      'max="40" step="0.1" value="6.5"', HTML)
        # 模型几何/眼睛不变
        for key in ("const SECTIONS40", "const FACE40 =",
                    "eyeR: 0.104", "loftGeometry", "sweepGeometry"):
            self.assertIn(key, HTML)
        eye = run_js("eye40Metrics()")
        self.assertEqual(eye["exposedGreen40"], 1.0)

    def test_three_interactions_regression(self):
        drag = run_js("drag29Metrics()")
        self.assertLess(abs(drag["oppEdgeNew"]), 0.001)
        self.assertLess(drag["releaseNew"], -0.1)
        laugh = run_js("[laughPose(0), laughPose(0.5)]")
        self.assertEqual(laugh[0]["tilt"], 0)
        self.assertGreater(laugh[1]["tilt"], 0.3)
        self.assertIn("yaw = down.yaw + dx * 0.008", HTML)
        self.assertIn("laughStart = performance.now()", HTML)

    def test_single_file_no_external_deps(self):
        self.assertNotIn("importmap", SINGLE)
        self.assertNotIn("./three.module.js", SINGLE)
        self.assertIsNone(re.search(r'src="https?://', SINGLE))
        self.assertIn("点击奶蛙24下有惊喜", SINGLE)
        self.assertIn("✖️0下", SINGLE)
        found = B64.findall(SINGLE)
        self.assertEqual(len(found), 1)
        self.assertEqual(base64.b64decode(found[0]), GREEN)


if __name__ == "__main__":
    unittest.main(verbosity=2)
