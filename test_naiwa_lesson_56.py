"""第 56 版测试：帽子真实化+模型下移+音乐修复。

跑法：python3 test_naiwa_lesson_56.py（需 node）
子俊张 2026-12-22 16:29 反馈三处。
"""
import json
import pathlib
import re
import subprocess
import unittest

HERE = pathlib.Path(__file__).parent
HTML = (HERE / "naiwa-lesson-56.html").read_text(encoding="utf-8")
SINGLE = (HERE / "naiwa-3d-56.html").read_text(encoding="utf-8")
PURE = HTML.split("<script>")[1].split("</script>")[0]


def run_js(expr):
    out = subprocess.run(
        ["node"], input=PURE + f"\nconsole.log(JSON.stringify({expr}))",
        capture_output=True, text=True, timeout=30)
    assert out.returncode == 0, out.stderr
    return json.loads(out.stdout)


class Test56(unittest.TestCase):
    def test_hat_realistic(self):
        self.assertIn("纵向褶皱", HTML)
        self.assertIn("coneGeo55.computeVertexNormals()", HTML)
        self.assertIn("for (let i = 0; i < 42; i++)", HTML)  # 毛边簇
        self.assertIn("pomCore55", HTML)
        self.assertIn("frog.add(hat55);", HTML)

    def test_moved_down(self):
        r = run_js("frame49Metrics()")
        self.assertEqual(r["upFrac"], -0.01)  # 比第55版下移6%屏高

    def test_music_fix(self):
        self.assertIn('loop preload="auto"', HTML)
        self.assertIn("document.addEventListener('pointerup', "
                      "firstPlay56);", HTML)
        self.assertIn("document.addEventListener('click', "
                      "firstPlay56);", HTML)
        self.assertIn("ctx51.resume().then(go)", HTML)
        self.assertNotIn("autoplay", HTML)

    def test_everything_else_kept(self):
        self.assertIn("恭喜你仲佳怡，你完成了挑战，"
                      "你的圣诞礼物惊喜已放在：", HTML)
        self.assertEqual(run_js("click49Next(24)"), 24)

    def test_single_file(self):
        self.assertNotIn("importmap", SINGLE)
        self.assertIsNone(re.search(r'<script[^>]+src="https?://', SINGLE))


if __name__ == "__main__":
    unittest.main(verbosity=2)
