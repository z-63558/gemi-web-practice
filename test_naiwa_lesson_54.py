"""第 54 版测试：第一次点任何地方开始放音乐（只一次）。

跑法：python3 test_naiwa_lesson_54.py（需 node）
"""
import json
import pathlib
import re
import subprocess
import unittest

HERE = pathlib.Path(__file__).parent
HTML = (HERE / "naiwa-lesson-54.html").read_text(encoding="utf-8")
SINGLE = (HERE / "naiwa-3d-54.html").read_text(encoding="utf-8")
PURE = HTML.split("<script>")[1].split("</script>")[0]


def run_js(expr):
    out = subprocess.run(
        ["node"], input=PURE + f"\nconsole.log(JSON.stringify({expr}))",
        capture_output=True, text=True, timeout=30)
    assert out.returncode == 0, out.stderr
    return json.loads(out.stdout)


class Test54(unittest.TestCase):
    def test_first_tap_anywhere_plays_once(self):
        self.assertIn("document.addEventListener('pointerdown', "
                      "function () {", HTML)
        self.assertIn("if (firstTap54) return;", HTML)
        self.assertIn("firstTap54 = true;", HTML)
        self.assertNotIn("autoplay", HTML)

    def test_everything_else_kept(self):
        self.assertIn("恭喜你仲佳怡，你完成了挑战，"
                      "你的圣诞礼物惊喜已放在：", HTML)
        self.assertIn('id="snow53"', HTML)
        self.assertIn("clover53", HTML)
        self.assertIn("if (clickCount47 === 24 && window.__surprise52)",
                      HTML)
        r = run_js("click49Next(24)")
        self.assertEqual(r, 24)

    def test_single_file(self):
        self.assertNotIn("importmap", SINGLE)
        self.assertIsNone(re.search(r'<script[^>]+src="https?://', SINGLE))
        self.assertIn("firstTap54", SINGLE)


if __name__ == "__main__":
    unittest.main(verbosity=2)
