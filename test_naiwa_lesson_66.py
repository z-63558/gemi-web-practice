"""第 66 版测试：对照视频继续优化建模。

跑法：python3 test_naiwa_lesson_66.py（需 node）
"""
import json
import pathlib
import re
import subprocess
import unittest

HERE = pathlib.Path(__file__).parent
HTML = (HERE / "naiwa-lesson-66.html").read_text(encoding="utf-8")
SINGLE = (HERE / "naiwa-3d-66.html").read_text(encoding="utf-8")
PURE = HTML.split("<script>")[1].split("</script>")[0]


def run_js(expr):
    out = subprocess.run(
        ["node"], input=PURE + f"\nconsole.log(JSON.stringify({expr}))",
        capture_output=True, text=True, timeout=30)
    assert out.returncode == 0, out.stderr
    return json.loads(out.stdout)


class Test66(unittest.TestCase):
    def test_video_refine(self):
        self.assertIn("a: 0.66, b: 0.72", HTML)
        self.assertIn("blendStart: 0.94", HTML)
        self.assertIn("0xf5c542", HTML)
        self.assertIn("eyeR: 0.096", HTML)
        self.assertIn("toeThick: 0.155", HTML)
        self.assertIn("fabricTex63('#e01118'", HTML)
        self.assertIn("dragTransform29(stretch.x", HTML)

    def test_everything_else_kept(self):
        self.assertIn("confetti57", HTML)
        self.assertIn("恭喜你仲佳怡", HTML)
        self.assertEqual(run_js("click49Next(24)"), 24)

    def test_single_file(self):
        self.assertNotIn("importmap", SINGLE)
        self.assertIsNone(re.search(r'<script[^>]+src="https?://', SINGLE))


if __name__ == "__main__":
    unittest.main(verbosity=2)
