"""第 63 版测试：长细垂尖+shell绒毛+大毛球。

跑法：python3 test_naiwa_lesson_63.py（需 node）
"""
import json
import pathlib
import re
import subprocess
import unittest

HERE = pathlib.Path(__file__).parent
HTML = (HERE / "naiwa-lesson-63.html").read_text(encoding="utf-8")
SINGLE = (HERE / "naiwa-3d-63.html").read_text(encoding="utf-8")
PURE = HTML.split("<script>")[1].split("</script>")[0]


def run_js(expr):
    out = subprocess.run(
        ["node"], input=PURE + f"\nconsole.log(JSON.stringify({expr}))",
        capture_output=True, text=True, timeout=30)
    assert out.returncode == 0, out.stderr
    return json.loads(out.stdout)


class Test63(unittest.TestCase):
    def test_hat_v63(self):
        self.assertIn("furAlpha63", HTML)
        self.assertIn("0.460 * Math.pow(1 - t, 0.85)", HTML)
        self.assertIn("pom63.position.set(0.615, -0.235, 0);", HTML)
        self.assertIn("SphereGeometry(0.145", HTML)
        self.assertIn("hat55.position.set(-0.02, 1.175, 0.180);", HTML)

    def test_everything_else_kept(self):
        self.assertIn("confetti57", HTML)
        self.assertIn("恭喜你仲佳怡", HTML)
        self.assertEqual(run_js("click49Next(24)"), 24)

    def test_single_file(self):
        self.assertNotIn("importmap", SINGLE)
        self.assertIsNone(re.search(r'<script[^>]+src="https?://', SINGLE))


if __name__ == "__main__":
    unittest.main(verbosity=2)
