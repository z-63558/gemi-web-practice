"""第 55 版测试：奶蛙头上圣诞帽（含第54版首点放音乐）。

跑法：python3 test_naiwa_lesson_55.py（需 node）
"""
import json
import pathlib
import re
import subprocess
import unittest

HERE = pathlib.Path(__file__).parent
HTML = (HERE / "naiwa-lesson-55.html").read_text(encoding="utf-8")
SINGLE = (HERE / "naiwa-3d-55.html").read_text(encoding="utf-8")
PURE = HTML.split("<script>")[1].split("</script>")[0]


def run_js(expr):
    out = subprocess.run(
        ["node"], input=PURE + f"\nconsole.log(JSON.stringify({expr}))",
        capture_output=True, text=True, timeout=30)
    assert out.returncode == 0, out.stderr
    return json.loads(out.stdout)


class Test55(unittest.TestCase):
    def test_santa_hat_on_head(self):
        self.assertIn("const hat55 = new THREE.Group();", HTML)
        self.assertIn("color: 0xd7263d", HTML)       # 红帽身
        self.assertIn("TorusGeometry(0.345, 0.088", HTML)  # 白毛边
        self.assertIn("SphereGeometry(0.115", HTML)  # 白毛球
        self.assertIn("hat55.position.set(0.06, 1.235, 0.165);", HTML)
        self.assertIn("frog.add(hat55);", HTML)  # 跟着奶蛙动

    def test_everything_else_kept(self):
        self.assertIn("firstTap54", HTML)
        self.assertIn("恭喜你仲佳怡，你完成了挑战，"
                      "你的圣诞礼物惊喜已放在：", HTML)
        self.assertIn('id="snow53"', HTML)
        self.assertEqual(run_js("click49Next(24)"), 24)
        eye = run_js("eye40Metrics()")
        self.assertEqual(eye["exposedGreen40"], 1.0)

    def test_single_file(self):
        self.assertNotIn("importmap", SINGLE)
        self.assertIsNone(re.search(r'<script[^>]+src="https?://', SINGLE))
        self.assertIn("hat55", SINGLE)


if __name__ == "__main__":
    unittest.main(verbosity=2)
