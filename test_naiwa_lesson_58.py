"""第 58 版测试：照3D参考图重做圣诞帽。

跑法：python3 test_naiwa_lesson_58.py（需 node）
子俊张 2026-12-22 16:49：推倒重做，照网上3D圣诞帽图。
"""
import json
import pathlib
import re
import subprocess
import unittest

HERE = pathlib.Path(__file__).parent
HTML = (HERE / "naiwa-lesson-58.html").read_text(encoding="utf-8")
SINGLE = (HERE / "naiwa-3d-58.html").read_text(encoding="utf-8")
PURE = HTML.split("<script>")[1].split("</script>")[0]


def run_js(expr):
    out = subprocess.run(
        ["node"], input=PURE + f"\nconsole.log(JSON.stringify({expr}))",
        capture_output=True, text=True, timeout=30)
    assert out.returncode == 0, out.stderr
    return json.loads(out.stdout)


class Test58(unittest.TestCase):
    def test_hat_like_reference(self):
        self.assertIn("CatmullRomCurve3", HTML)      # 弯垂中心线
        self.assertIn("new THREE.Vector3(0.50, -0.06, 0)", HTML)
        self.assertIn("pomC58 = new THREE.Vector3(0.50, -0.16, 0)",
                      HTML)  # 毛球垂到毛边下方
        self.assertIn("CylinderGeometry(0.355, 0.375, 0.185", HTML)
        self.assertIn("hat55.position.set(-0.02, 1.175, 0.180);", HTML)
        self.assertIn("frog.add(hat55);", HTML)
        self.assertNotIn("liner55", HTML)  # 旧帽已推倒

    def test_everything_else_kept(self):
        self.assertIn("confetti57", HTML)
        self.assertIn("firstPlay56", HTML)
        self.assertIn("恭喜你仲佳怡", HTML)
        self.assertEqual(run_js("click49Next(24)"), 24)

    def test_single_file(self):
        self.assertNotIn("importmap", SINGLE)
        self.assertIsNone(re.search(r'<script[^>]+src="https?://', SINGLE))


if __name__ == "__main__":
    unittest.main(verbosity=2)
