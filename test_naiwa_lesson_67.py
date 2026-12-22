"""第 67 版测试：对照原视频全面修正。

跑法：python3 test_naiwa_lesson_67.py（需 node）
"""
import json
import pathlib
import re
import subprocess
import unittest

HERE = pathlib.Path(__file__).parent
HTML = (HERE / "naiwa-lesson-67.html").read_text(encoding="utf-8")
SINGLE = (HERE / "naiwa-3d-67.html").read_text(encoding="utf-8")
PURE = HTML.split("<script>")[1].split("</script>")[0]


def run_js(expr):
    out = subprocess.run(
        ["node"], input=PURE + f"\nconsole.log(JSON.stringify({expr}))",
        capture_output=True, text=True, timeout=30)
    assert out.returncode == 0, out.stderr
    return json.loads(out.stdout)


class Test67(unittest.TestCase):
    def test_video_fixes(self):
        self.assertIn("[ -0.360, 0.920, 0.950", HTML)
        self.assertIn("blendStart: 0.96", HTML)
        self.assertIn("HAND22 = { rx: 0.135", HTML)
        self.assertIn("bottomY: -1.94", HTML)
        self.assertIn("eyeYaw: 0.74", HTML)
        self.assertIn("mouthLineR: 0.0062", HTML)

    def test_everything_else_kept(self):
        self.assertIn("confetti57", HTML)
        self.assertEqual(run_js("click49Next(24)"), 24)

    def test_single_file(self):
        self.assertNotIn("importmap", SINGLE)
        self.assertIsNone(re.search(r'<script[^>]+src="https?://', SINGLE))


if __name__ == "__main__":
    unittest.main(verbosity=2)
