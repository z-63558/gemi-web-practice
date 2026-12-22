"""第 59 版测试：帽子缩小+光滑毛边（无小球簇）。

跑法：python3 test_naiwa_lesson_59.py（需 node）
子俊张 2026-12-22 16:54：太大了、毛边密集恐惧。
"""
import json
import pathlib
import re
import subprocess
import unittest

HERE = pathlib.Path(__file__).parent
HTML = (HERE / "naiwa-lesson-59.html").read_text(encoding="utf-8")
SINGLE = (HERE / "naiwa-3d-59.html").read_text(encoding="utf-8")
PURE = HTML.split("<script>")[1].split("</script>")[0]


def run_js(expr):
    out = subprocess.run(
        ["node"], input=PURE + f"\nconsole.log(JSON.stringify({expr}))",
        capture_output=True, text=True, timeout=30)
    assert out.returncode == 0, out.stderr
    return json.loads(out.stdout)


class Test59(unittest.TestCase):
    def test_smaller_smooth_hat(self):
        self.assertIn("hat55.scale.setScalar(0.78);", HTML)
        self.assertIn("cuffGeo59", HTML)
        self.assertIn("pomGeo59", HTML)
        # 小球簇已去掉
        self.assertNotIn("for (let ring = 0; ring < 3; ring++)", HTML)
        self.assertNotIn("pomCore58", HTML)
        self.assertIn("frog.add(hat55);", HTML)

    def test_everything_else_kept(self):
        self.assertIn("confetti57", HTML)
        self.assertIn("恭喜你仲佳怡", HTML)
        self.assertEqual(run_js("click49Next(24)"), 24)

    def test_single_file(self):
        self.assertNotIn("importmap", SINGLE)
        self.assertIsNone(re.search(r'<script[^>]+src="https?://', SINGLE))


if __name__ == "__main__":
    unittest.main(verbosity=2)
