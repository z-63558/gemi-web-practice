"""第 68 版测试：加大对照视频修正幅度。

跑法：python3 test_naiwa_lesson_68.py（需 node）
"""
import json
import pathlib
import re
import subprocess
import unittest

HERE = pathlib.Path(__file__).parent
HTML = (HERE / "naiwa-lesson-68.html").read_text(encoding="utf-8")
SINGLE = (HERE / "naiwa-3d-68.html").read_text(encoding="utf-8")
PURE = HTML.split("<script>")[1].split("</script>")[0]


def run_js(expr):
    out = subprocess.run(
        ["node"], input=PURE + f"\nconsole.log(JSON.stringify({expr}))",
        capture_output=True, text=True, timeout=30)
    assert out.returncode == 0, out.stderr
    return json.loads(out.stdout)


class Test68(unittest.TestCase):
    def test_fixes(self):
        self.assertIn("[ -0.360, 0.855, 0.905", HTML)
        self.assertIn("cy: -0.26, a: 0.60, b: 0.76", HTML)
        self.assertIn("HAND22 = { rx: 0.115", HTML)
        self.assertIn("bottomY: -2.03", HTML)
        self.assertIn("grooveY: 0.095", HTML)
        self.assertIn("hat55.position.set(-0.02, 1.205, 0.180);", HTML)

    def test_everything_else_kept(self):
        self.assertIn("confetti57", HTML)
        self.assertEqual(run_js("click49Next(24)"), 24)

    def test_single_file(self):
        self.assertNotIn("importmap", SINGLE)
        self.assertIsNone(re.search(r'<script[^>]+src="https?://', SINGLE))


if __name__ == "__main__":
    unittest.main(verbosity=2)
