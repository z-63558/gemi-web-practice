"""第 47 版测试：删自加惊喜、笑完才计数、次数去「下」换UI、标题改字。

跑法：python3 test_naiwa_lesson_47.py（需 node）
子俊张 2026-12-21 22:07 纠正：没叫自加惊喜，只做UI，
惊喜后面他教；点一次笑一次，动画完成才能继续点，次数才变；
次数不要「下」，UI自己找有趣的；标题改
「点击奶蛙24下有惊喜哦🙄💅🏼」。其他不动。
"""
import base64
import hashlib
import json
import pathlib
import re
import subprocess
import unittest

HERE = pathlib.Path(__file__).parent
HTML = (HERE / "naiwa-lesson-47.html").read_text(encoding="utf-8")
SINGLE = (HERE / "naiwa-3d-47.html").read_text(encoding="utf-8")
GREEN = (HERE.parent / "naiwa-xmas-bg-green-chosen.jpg").read_bytes()
PURE = HTML.split("<script>")[1].split("</script>")[0]
B64 = re.compile(r"data:image/jpeg;base64,([A-Za-z0-9+/=]+)")


def run_js(expr):
    out = subprocess.run(
        ["node"], input=PURE + f"\nconsole.log(JSON.stringify({expr}))",
        capture_output=True, text=True, timeout=30)
    assert out.returncode == 0, out.stderr
    return json.loads(out.stdout)


class Test47(unittest.TestCase):
    def test_title_exact_and_no_surprise(self):
        self.assertIn(
            '<div id="topTitle46">点击奶蛙24下有惊喜哦🙄💅🏼</div>', HTML)
        # 自加的惊喜全删：没有彩带、没有圣诞快乐字、没有惊喜判定
        for bad in ("surprise46", "confetti46", "showSurprise",
                    "奶蛙祝你圣诞快乐", "🎉"):
            self.assertNotIn(bad, HTML)
            self.assertNotIn(bad, SINGLE)

    def test_count_ui_no_xia_with_progress(self):
        self.assertIn('<span id="countNum47">✖️0</span>', HTML)
        self.assertIn('<span class="countTotal47">/ 24</span>', HTML)
        self.assertIn('id="countFill47"', HTML)
        self.assertIn("🐸", HTML)
        # 计数标签不带「下」（标题里的24下是他定的，保留）
        self.assertNotIn("✖️0下", HTML)
        r = run_js("[click47Label(0), click47Label(1), click47Label(24),"
                   " click47Progress(0), click47Progress(12),"
                   " click47Progress(24), click47Progress(30),"
                   " click47Next(23)]")
        self.assertEqual(r, ["✖️0", "✖️1", "✖️24",
                             0, 50, 100, 100, 24])

    def test_laugh_must_finish_before_counting(self):
        # 点奶蛙才笑：空白不笑不计数；笑没完再点不算
        self.assertIn("moved < 6 && performance.now() - down.t < 400"
                      " && down.onBody", HTML)
        self.assertIn("if (laughStart < 0) {\n"
                      "      laughStart = performance.now();\n"
                      "      pendingClick47 = true;", HTML)
        # 次数在动画完成（t>=1）时才结算+1
        self.assertIn("if (pendingClick47) { pendingClick47 = false;",
                      HTML)
        self.assertIn("countClick47(); } }", HTML)
        # 点击当下不直接计数（旧版连点计数逻辑已删）
        self.assertNotIn("countClick46", HTML)

    def test_everything_else_kept(self):
        found = B64.findall(HTML)
        self.assertEqual(len(found), 1)
        self.assertEqual(
            hashlib.sha256(base64.b64decode(found[0])).hexdigest(),
            hashlib.sha256(GREEN).hexdigest())
        self.assertIn("background-size:460px 460px", HTML)
        m = run_js("frame44Metrics()")
        self.assertAlmostEqual(m["scale"], 0.715, delta=1e-9)
        self.assertAlmostEqual(m["portrait"]["centerXFrac"], 0.56,
                               delta=1e-9)
        self.assertIn('font-family:"Yuanti SC","PingFang SC"', HTML)
        self.assertIn(".lab{font-size:14px;font-weight:700;"
                      "color:#000000;", HTML)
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
        self.assertIn("点击奶蛙24下有惊喜哦🙄💅🏼", SINGLE)
        self.assertIn("✖️0", SINGLE)
        found = B64.findall(SINGLE)
        self.assertEqual(len(found), 1)
        self.assertEqual(base64.b64decode(found[0]), GREEN)


if __name__ == "__main__":
    unittest.main(verbosity=2)
