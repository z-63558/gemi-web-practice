"""第 64 版测试：局部拖拽变形+帽子继续优化。

跑法：python3 test_naiwa_lesson_64.py（需 node）
"""
import json
import pathlib
import re
import subprocess
import unittest

HERE = pathlib.Path(__file__).parent
HTML = (HERE / "naiwa-lesson-64.html").read_text(encoding="utf-8")
SINGLE = (HERE / "naiwa-3d-64.html").read_text(encoding="utf-8")
PURE = HTML.split("<script>")[1].split("</script>")[0]


def run_js(expr):
    out = subprocess.run(
        ["node"], input=PURE + f"\nconsole.log(JSON.stringify({expr}))",
        capture_output=True, text=True, timeout=30)
    assert out.returncode == 0, out.stderr
    return json.loads(out.stdout)


class Test64(unittest.TestCase):
    def test_local_deform(self):
        self.assertIn("deform64", HTML)
        self.assertIn("applyDeform64", HTML)
        self.assertIn("stretchGroup.scale.set(1, 1, 1);", HTML)
        self.assertIn("const u = 1 - (d / R) * (d / R); w = u * u;", HTML)
        self.assertNotIn("dragTransform29(stretch.x", HTML)

    def test_hat_more(self):
        self.assertIn("pom63.position.set(0.645, -0.285, 0);", HTML)
        self.assertIn("bumpScale: 1.8", HTML)

    def test_everything_else_kept(self):
        self.assertIn("confetti57", HTML)
        self.assertIn("恭喜你仲佳怡", HTML)
        self.assertEqual(run_js("click49Next(24)"), 24)

    def test_single_file(self):
        self.assertNotIn("importmap", SINGLE)
        self.assertIsNone(re.search(r'<script[^>]+src="https?://', SINGLE))


if __name__ == "__main__":
    unittest.main(verbosity=2)
