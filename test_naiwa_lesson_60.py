"""第 60 版测试：帽口放大包头+毛边加厚。

跑法：python3 test_naiwa_lesson_60.py（需 node）
子俊张 2026-12-22 16:57。
"""
import json
import pathlib
import re
import subprocess
import unittest

HERE = pathlib.Path(__file__).parent
HTML = (HERE / "naiwa-lesson-60.html").read_text(encoding="utf-8")
SINGLE = (HERE / "naiwa-3d-60.html").read_text(encoding="utf-8")
PURE = HTML.split("<script>")[1].split("</script>")[0]


def run_js(expr):
    out = subprocess.run(
        ["node"], input=PURE + f"\nconsole.log(JSON.stringify({expr}))",
        capture_output=True, text=True, timeout=30)
    assert out.returncode == 0, out.stderr
    return json.loads(out.stdout)


class Test60(unittest.TestCase):
    def test_wider_opening_thicker_fur(self):
        self.assertIn("0.435 * Math.pow(1 - t, 0.62)", HTML)
        self.assertIn("0.415, 0.445, 0.250", HTML)
        self.assertIn("TorusGeometry(rr, 0.048", HTML)
        self.assertIn("hat55.scale.setScalar(0.84);", HTML)
        self.assertIn("hat55.position.set(0.02, 1.165, 0.180);", HTML)
        self.assertNotIn("for (let ring = 0; ring < 3; ring++)", HTML)

    def test_everything_else_kept(self):
        self.assertIn("confetti57", HTML)
        self.assertIn("恭喜你仲佳怡", HTML)
        self.assertEqual(run_js("click49Next(24)"), 24)

    def test_single_file(self):
        self.assertNotIn("importmap", SINGLE)
        self.assertIsNone(re.search(r'<script[^>]+src="https?://', SINGLE))


if __name__ == "__main__":
    unittest.main(verbosity=2)
