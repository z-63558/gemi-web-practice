"""第 61 版测试：学习后重做圣诞帽。

跑法：python3 test_naiwa_lesson_61.py（需 node）
"""
import json
import pathlib
import re
import subprocess
import unittest

HERE = pathlib.Path(__file__).parent
HTML = (HERE / "naiwa-lesson-61.html").read_text(encoding="utf-8")
SINGLE = (HERE / "naiwa-3d-61.html").read_text(encoding="utf-8")
PURE = HTML.split("<script>")[1].split("</script>")[0]


def run_js(expr):
    out = subprocess.run(
        ["node"], input=PURE + f"\nconsole.log(JSON.stringify({expr}))",
        capture_output=True, text=True, timeout=30)
    assert out.returncode == 0, out.stderr
    return json.loads(out.stdout)


class Test61(unittest.TestCase):
    def test_hat_rebuilt(self):
        self.assertIn("MeshPhysicalMaterial", HTML)
        self.assertIn("sheen: 1.0", HTML)
        self.assertIn("cuffPts61", HTML)
        self.assertIn("pom61.position.set(0.545, 0.005, 0);", HTML)
        self.assertIn("hat55.scale.setScalar(0.90);", HTML)
        self.assertNotIn("cuffGeo59", HTML)

    def test_everything_else_kept(self):
        self.assertIn("confetti57", HTML)
        self.assertIn("恭喜你仲佳怡", HTML)
        self.assertEqual(run_js("click49Next(24)"), 24)

    def test_single_file(self):
        self.assertNotIn("importmap", SINGLE)
        self.assertIsNone(re.search(r'<script[^>]+src="https?://', SINGLE))


if __name__ == "__main__":
    unittest.main(verbosity=2)
