"""第 65 版测试：拖拽改回原样+帽更红+按视频优化建模。

跑法：python3 test_naiwa_lesson_65.py（需 node）
"""
import json
import pathlib
import re
import subprocess
import unittest

HERE = pathlib.Path(__file__).parent
HTML = (HERE / "naiwa-lesson-65.html").read_text(encoding="utf-8")
SINGLE = (HERE / "naiwa-3d-65.html").read_text(encoding="utf-8")
PURE = HTML.split("<script>")[1].split("</script>")[0]


def run_js(expr):
    out = subprocess.run(
        ["node"], input=PURE + f"\nconsole.log(JSON.stringify({expr}))",
        capture_output=True, text=True, timeout=30)
    assert out.returncode == 0, out.stderr
    return json.loads(out.stdout)


class Test65(unittest.TestCase):
    def test_drag_reverted(self):
        self.assertIn("dragTransform29(stretch.x", HTML)
        self.assertNotIn("deform64", HTML)

    def test_hat_redder_and_video_model(self):
        self.assertIn("fabricTex63('#e01118'", HTML)
        self.assertIn("a: 0.62, b: 0.72", HTML)
        self.assertIn("belly: 0xf6e7c3", HTML)
        self.assertIn("iris: 0x7fae6d", HTML)

    def test_everything_else_kept(self):
        self.assertIn("confetti57", HTML)
        self.assertIn("恭喜你仲佳怡", HTML)
        self.assertEqual(run_js("click49Next(24)"), 24)

    def test_single_file(self):
        self.assertNotIn("importmap", SINGLE)
        self.assertIsNone(re.search(r'<script[^>]+src="https?://', SINGLE))


if __name__ == "__main__":
    unittest.main(verbosity=2)
