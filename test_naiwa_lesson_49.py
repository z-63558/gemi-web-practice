"""第 49 版测试：奶蛙上移、次数封顶24、表情依次换、封口去凸起。

跑法：python3 test_naiwa_lesson_49.py（需 node）
子俊张 2026-12-21 23:05：奶蛙再往上移动一点；次数到24
后不要增加数字；次数旁表情依次🤣😂😆😁😄😃😀😊☺️🙂😌🙃
🙁😞😣😖🥹🥲😢😡🥵🖕🏻🖕🏻🖕🏻；头顶/屁股洞没了但凸起，优化。
"""
import base64
import hashlib
import json
import pathlib
import re
import subprocess
import unittest

HERE = pathlib.Path(__file__).parent
HTML = (HERE / "naiwa-lesson-49.html").read_text(encoding="utf-8")
SINGLE = (HERE / "naiwa-3d-49.html").read_text(encoding="utf-8")
GREEN = (HERE.parent / "naiwa-xmas-bg-green-chosen.jpg").read_bytes()
PURE = HTML.split("<script>")[1].split("</script>")[0]
B64 = re.compile(r"data:image/jpeg;base64,([A-Za-z0-9+/=]+)")
EMOJI = "🤣😂😆😁😄😃😀😊☺️🙂😌🙃🙁😞😣😖🥹🥲😢😡🥵🖕🏻🖕🏻🖕🏻"


def run_js(expr):
    out = subprocess.run(
        ["node"], input=PURE + f"\nconsole.log(JSON.stringify({expr}))",
        capture_output=True, text=True, timeout=30)
    assert out.returncode == 0, out.stderr
    return json.loads(out.stdout)


class Test49(unittest.TestCase):
    def test_count_caps_at_24_and_emoji_sequence(self):
        r = run_js("(() => { let c = 0; const seq = [];"
                   " for (let i = 0; i < 30; i++) { c = click49Next(c);"
                   " seq.push(c); }"
                   " return { seq, joined: EMOJI49.join(''),"
                   " len: EMOJI49.length, e0: click49Emoji(0),"
                   " e1: click49Emoji(1), e24: click49Emoji(24),"
                   " e30: click49Emoji(30) }; })()")
        self.assertEqual(r["seq"][:24], list(range(1, 25)))
        self.assertEqual(r["seq"][24:], [24] * 6)  # 到24不再增加
        self.assertEqual(r["len"], 24)
        self.assertEqual(r["joined"], EMOJI)  # 他给的顺序逐字相同
        self.assertEqual(r["e0"], "🐸")
        self.assertEqual(r["e1"], "🤣")
        self.assertEqual(r["e24"], "🖕🏻")
        self.assertEqual(r["e30"], "🖕🏻")
        self.assertIn("clickCount47 = click49Next(clickCount47);", HTML)
        self.assertIn("click49Emoji(clickCount47)", HTML)

    def test_frog_moved_up_a_bit(self):
        m = run_js("frame49Metrics()")
        m44 = run_js("frame44Metrics()")
        self.assertAlmostEqual(m["upFrac"], 0.05, delta=1e-9)
        self.assertAlmostEqual(m["scale"], 0.715, delta=1e-9)
        for key in ("portrait", "desktop"):
            self.assertAlmostEqual(
                m[key]["bottomMargin"],
                m44[key]["bottomMargin44"] + 0.05, delta=1e-9)
            self.assertAlmostEqual(
                m[key]["topMargin"], m44[key]["topMargin"] - 0.05,
                delta=1e-9)
            self.assertAlmostEqual(m[key]["centerXFrac"], 0.56,
                                   delta=1e-9)
        self.assertIn("const frame44Now = frame49(aspect, yaw);", HTML)

    def test_caps_flush_no_bump(self):
        m = run_js("cap48Metrics()")
        # 极点几乎齐平：头顶只高0.0016、屁股底只低0.0004
        # （第48版是0.02/0.018，凸起就是这么来的）
        self.assertAlmostEqual(m["topPoleY"], 1.4097 + 0.0016, delta=1e-9)
        self.assertAlmostEqual(m["botPoleY"], -1.28 - 0.0004, delta=1e-9)
        self.assertGreater(m["topFanNormalY"], 0)
        self.assertLess(m["botFanNormalY"], 0)
        self.assertIn("cap48(y1, layers * (segments + 1), 1, 0.0016,",
                      HTML)
        self.assertIn("cap48(y0, 0, -1, 0.0004, sections[0][4]);", HTML)
        self.assertIn("const scale = Math.sqrt(1 - u)", HTML)
        self.assertNotIn("cap48(y1, layers * (segments + 1), 1, 0.02,",
                         HTML)

    def test_everything_else_kept(self):
        self.assertIn("点击奶蛙24下有惊喜哦🙄💅🏼", HTML)
        self.assertIn('<span id="countNum47">✖️0</span>', HTML)
        for bad in ("surprise46", "confetti46", "奶蛙祝你圣诞快乐"):
            self.assertNotIn(bad, HTML)
        self.assertIn("pendingClick47 = true;", HTML)
        found = B64.findall(HTML)
        self.assertEqual(len(found), 1)
        self.assertEqual(
            hashlib.sha256(base64.b64decode(found[0])).hexdigest(),
            hashlib.sha256(GREEN).hexdigest())
        self.assertIn('id="stiffness41" type="range" min="20" '
                      'max="300" step="1" value="150"', HTML)
        eye = run_js("eye40Metrics()")
        self.assertEqual(eye["exposedGreen40"], 1.0)
        drag = run_js("drag29Metrics()")
        self.assertLess(abs(drag["oppEdgeNew"]), 0.001)
        laugh = run_js("[laughPose(0), laughPose(0.5)]")
        self.assertGreater(laugh[1]["tilt"], 0.3)
        self.assertIn("yaw = down.yaw + dx * 0.008", HTML)

    def test_single_file_no_external_deps(self):
        self.assertNotIn("importmap", SINGLE)
        self.assertNotIn("./three.module.js", SINGLE)
        self.assertIsNone(re.search(r'src="https?://', SINGLE))
        self.assertIn("EMOJI49", SINGLE)
        found = B64.findall(SINGLE)
        self.assertEqual(len(found), 1)
        self.assertEqual(base64.b64decode(found[0]), GREEN)


if __name__ == "__main__":
    unittest.main(verbosity=2)
