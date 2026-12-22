"""第 57 版测试：帽子贴合无空隙 + 点奶蛙彩带飘落。

跑法：python3 test_naiwa_lesson_57.py（需 node）
子俊张 2026-12-22 16:43：帽子左边空隙大，认真做；
前面点一下彩带飘落。
"""
import json
import pathlib
import re
import subprocess
import unittest

HERE = pathlib.Path(__file__).parent
HTML = (HERE / "naiwa-lesson-57.html").read_text(encoding="utf-8")
SINGLE = (HERE / "naiwa-3d-57.html").read_text(encoding="utf-8")
PURE = HTML.split("<script>")[1].split("</script>")[0]


def run_js(expr):
    out = subprocess.run(
        ["node"], input=PURE + f"\nconsole.log(JSON.stringify({expr}))",
        capture_output=True, text=True, timeout=30)
    assert out.returncode == 0, out.stderr
    return json.loads(out.stdout)


class Test57(unittest.TestCase):
    def test_hat_fits_no_gap(self):
        self.assertIn("liner55", HTML)  # 内衬填缝
        self.assertIn("hat55.position.set(0.015, 1.185, 0.180);", HTML)
        self.assertIn("hat55.rotation.z = -0.055;", HTML)  # 不翘左边
        self.assertIn("TorusGeometry(0.345, 0.085", HTML)
        self.assertIn("for (let i = 0; i < 48; i++)", HTML)

    def test_confetti_on_tap(self):
        self.assertIn('<canvas id="confetti57"></canvas>', HTML)
        self.assertIn("if (window.__confetti57) window.__confetti57();",
                      HTML)
        self.assertIn("window.__confetti57 = function () {", HTML)
        self.assertIn("CONFETTI_COLORS", HTML)

    def test_everything_else_kept(self):
        self.assertEqual(run_js("frame49Metrics()")["upFrac"], -0.01)
        self.assertIn("firstPlay56", HTML)
        self.assertIn("恭喜你仲佳怡", HTML)
        self.assertEqual(run_js("click49Next(24)"), 24)

    def test_single_file(self):
        self.assertNotIn("importmap", SINGLE)
        self.assertIsNone(re.search(r'<script[^>]+src="https?://', SINGLE))
        self.assertIn("confetti57", SINGLE)


if __name__ == "__main__":
    unittest.main(verbosity=2)
