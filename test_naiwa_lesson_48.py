"""第 48 版测试：头顶和屁股底两个洞封口，其他不动。

跑法：python3 test_naiwa_lesson_48.py（需 node）
子俊张 2026-12-21 22:20：下一版改建模，头顶和屁股下面
都有一个洞，都优化掉。基于第47版，UI/计数规则全保留。
"""
import base64
import hashlib
import json
import pathlib
import re
import subprocess
import unittest

HERE = pathlib.Path(__file__).parent
HTML = (HERE / "naiwa-lesson-48.html").read_text(encoding="utf-8")
SINGLE = (HERE / "naiwa-3d-48.html").read_text(encoding="utf-8")
PREV = (HERE.parent / "lesson-20261221-naiwa-lesson-47"
        / "naiwa-lesson-47.html").read_text(encoding="utf-8")
GREEN = (HERE.parent / "naiwa-xmas-bg-green-chosen.jpg").read_bytes()
PURE = HTML.split("<script>")[1].split("</script>")[0]
B64 = re.compile(r"data:image/jpeg;base64,([A-Za-z0-9+/=]+)")


def run_js(expr):
    out = subprocess.run(
        ["node"], input=PURE + f"\nconsole.log(JSON.stringify({expr}))",
        capture_output=True, text=True, timeout=30)
    assert out.returncode == 0, out.stderr
    return json.loads(out.stdout)


class Test48(unittest.TestCase):
    def test_holes_exist_in_old_and_caps_close_them(self):
        # 旧版洞口确实存在：两端截面半径约0.03不是0
        m = run_js("cap48Metrics()")
        self.assertAlmostEqual(m["topHoleRx"], 0.0282, delta=1e-9)
        self.assertGreater(m["topHoleFront"], 0.04)
        self.assertAlmostEqual(m["botHoleRx"], 0.03, delta=1e-9)
        # 极点在端层外约0.02/0.018，形状几乎不变
        self.assertAlmostEqual(m["topPoleY"], 1.4097 + 0.02, delta=1e-9)
        self.assertAlmostEqual(m["botPoleY"], -1.28 - 0.018, delta=1e-9)
        # 扇面法线朝外：头顶朝上、屁股底朝下（写反会空心）
        self.assertGreater(m["topFanNormalY"], 0)
        self.assertLess(m["botFanNormalY"], 0)
        # loft 两端都封了：收拢环+极点，头顶/屁股底各一次
        self.assertIn("function cap48(endY, ringStart, dir, capH, cz)",
                      HTML)
        self.assertIn("cap48(y1, layers * (segments + 1), 1, 0.02,",
                      HTML)
        self.assertIn("cap48(y0, 0, -1, 0.018, sections[0][4]);", HTML)
        self.assertNotIn("cap48", PREV)  # 第47版确实没封口

    def test_ui47_kept(self):
        self.assertIn("点击奶蛙24下有惊喜哦🙄💅🏼", HTML)
        self.assertIn('<span id="countNum47">✖️0</span>', HTML)
        self.assertIn('<span class="countTotal47">/ 24</span>', HTML)
        self.assertNotIn("✖️0下", HTML)
        for bad in ("surprise46", "confetti46", "奶蛙祝你圣诞快乐"):
            self.assertNotIn(bad, HTML)
        self.assertIn("pendingClick47 = true;", HTML)
        self.assertIn("countClick47(); } }", HTML)
        r = run_js("[click47Label(24), click47Progress(12)]")
        self.assertEqual(r, ["✖️24", 50])

    def test_everything_else_kept(self):
        found = B64.findall(HTML)
        self.assertEqual(len(found), 1)
        self.assertEqual(
            hashlib.sha256(base64.b64decode(found[0])).hexdigest(),
            hashlib.sha256(GREEN).hexdigest())
        m = run_js("frame44Metrics()")
        self.assertAlmostEqual(m["scale"], 0.715, delta=1e-9)
        self.assertAlmostEqual(m["portrait"]["centerXFrac"], 0.56,
                               delta=1e-9)
        self.assertIn('id="stiffness41" type="range" min="20" '
                      'max="300" step="1" value="150"', HTML)
        self.assertIn('id="damping41" type="range" min="1" '
                      'max="40" step="0.1" value="6.5"', HTML)
        for key in ("const SECTIONS40", "eyeR: 0.104",
                    "loftGeometry", "sweepGeometry"):
            self.assertIn(key, HTML)
        eye = run_js("eye40Metrics()")
        self.assertEqual(eye["exposedGreen40"], 1.0)
        drag = run_js("drag29Metrics()")
        self.assertLess(abs(drag["oppEdgeNew"]), 0.001)
        self.assertLess(drag["releaseNew"], -0.1)
        laugh = run_js("[laughPose(0), laughPose(0.5)]")
        self.assertGreater(laugh[1]["tilt"], 0.3)
        self.assertIn("yaw = down.yaw + dx * 0.008", HTML)

    def test_single_file_no_external_deps(self):
        self.assertNotIn("importmap", SINGLE)
        self.assertNotIn("./three.module.js", SINGLE)
        self.assertIsNone(re.search(r'src="https?://', SINGLE))
        self.assertIn("cap48(y1,", SINGLE)
        self.assertIn("cap48(y0,", SINGLE)
        found = B64.findall(SINGLE)
        self.assertEqual(len(found), 1)
        self.assertEqual(base64.b64decode(found[0]), GREEN)


if __name__ == "__main__":
    unittest.main(verbosity=2)
