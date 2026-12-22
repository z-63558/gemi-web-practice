"""第 70 版测试：用户逐项指出的问题修正。

跑法：python3 test_naiwa_lesson_70.py（需 node）
"""
import json
import pathlib
import re
import subprocess
import unittest

HERE = pathlib.Path(__file__).parent
HTML = (HERE / "naiwa-lesson-70.html").read_text(encoding="utf-8")
SINGLE = (HERE / "naiwa-3d-70.html").read_text(encoding="utf-8")
PURE = HTML.split("<script>")[1].split("</script>")[0]


def run_js(expr):
    out = subprocess.run(
        ["node"], input=PURE + f"\nconsole.log(JSON.stringify({expr}))",
        capture_output=True, text=True, timeout=30)
    assert out.returncode == 0, out.stderr
    return json.loads(out.stdout)


class Test70(unittest.TestCase):
    def test_fixes(self):
        self.assertIn("0.245, 0.228", HTML)          # 腿加粗
        self.assertIn("[0.64 * side,  0.22, 0.24]", HTML)  # 胳肢窝内收
        self.assertIn("[[0, 0.19], [0.25, 0.165]", HTML)   # 手肘过渡
        self.assertIn("[ -0.720, 0.775, 0.790, 0.800", HTML)  # 背圆润
        self.assertIn("beakProtrude: 0.032", HTML)   # 嘴噘起
        self.assertIn("maxLift: 0.052", HTML)        # 肚皮不穿模

    def test_everything_else_kept(self):
        self.assertIn("confetti57", HTML)
        self.assertEqual(run_js("click49Next(24)"), 24)

    def test_single_file(self):
        self.assertNotIn("importmap", SINGLE)
        self.assertIsNone(re.search(r'<script[^>]+src="https?://', SINGLE))


if __name__ == "__main__":
    unittest.main(verbosity=2)
