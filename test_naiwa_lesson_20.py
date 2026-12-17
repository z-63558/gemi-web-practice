"""第 20 课测试：脚掌形状（短宽厚三趾），抽纯函数用 node 真跑。

跑法：python3 test_naiwa_lesson_20.py（需 node）
"""
import json
import pathlib
import subprocess
import unittest

HTML = pathlib.Path(__file__).with_name("naiwa-lesson-20.html").read_text(encoding="utf-8")
PURE = HTML.split("<script>")[1].split("</script>")[0]


def run_js(expr):
    out = subprocess.run(
        ["node", "-e", PURE + f"\nconsole.log(JSON.stringify({expr}))"],
        capture_output=True, text=True, timeout=30)
    assert out.returncode == 0, out.stderr
    return json.loads(out.stdout)


class TestFoot20(unittest.TestCase):
    def test_foot_shorter_and_wider(self):
        # 脚缩短约两成、加宽，长宽比从约1.71降到约1.27，不再像鸭蹼
        m = run_js("foot20Metrics()")
        self.assertLess(m["len20"], m["len19"] - 0.15)
        self.assertGreater(m["wid20"], m["wid19"] + 0.03)
        self.assertLess(m["ratio20"], 1.35)
        self.assertGreater(m["ratio19"], 1.6)

    def test_foot_thicker_not_knife_edge(self):
        # 脚尖/脚踝下都加厚，脚尖边缘厚度明显抬高
        m = run_js("foot20Metrics()")
        self.assertGreater(m["thickToe20"], m["thickToe19"] + 0.03)
        self.assertGreater(m["thickAnkle20"], m["thickAnkle19"] + 0.02)
        self.assertGreater(m["edge20"], m["edge19"] + 0.03)

    def test_toes_fused_with_clear_grooves(self):
        # 三趾仍是整块前缘圆凸：趾沟深度不减、脚背趾沟压得出来
        m = run_js("foot20Metrics()")
        self.assertGreater(m["grooveDepth20"], 0.07)
        self.assertGreater(m["grooveTop20"], 0.04)

    def test_stance_and_ankle_still_work(self):
        # 站距仍有间距、脚底高度不变、脚踝埋进脚掌、腿渐细不变
        m = run_js("foot20Metrics()")
        self.assertGreater(m["stanceGap20"], 0.15)
        self.assertAlmostEqual(m["bottomY20"], -1.82, delta=0.001)
        self.assertTrue(m["ankleBuried20"])
        self.assertLess(m["taperRatio"], 0.55)

    def test_regression_parts_untouched(self):
        # 身体回第17课比例/小头往外伸/腹部/手臂/材质/大笑/相机不动
        h = run_js("head19Metrics()")
        self.assertTrue(h["lowerBodySameAs17"])
        self.assertLess(h["height19"], 3.35)
        self.assertGreater(h["faceFront19"], h["faceFront17"] + 0.015)
        self.assertLess(run_js("bellyMetrics()")["maxGap"], 0.04)
        self.assertGreater(run_js("armMetrics()")["wrapInward"], 0.2)
        self.assertLess(run_js("materialMetrics()")["bumpScale"], 0.03)
        self.assertGreater(run_js("laughPose(0.4)")["tilt"], 0.2)
        v = run_js("viewMetrics()")
        self.assertGreater(v["yawDeg"], 48)
        self.assertLess(v["targetOff"], 0.06)

    def test_page_interactions_and_winding(self):
        for token in ["btnFoot19", "btnFoot20", "applyFoot20",
                      "btnHead17", "btnHead19", "applyHead19",
                      "btnOldView", "btnNewView", "applyView17",
                      "stretchGroup.position.x",
                      "laughStart = performance.now()",
                      "from './three.module.js'"]:
            self.assertIn(token, HTML)
        self.assertNotIn("importmap", HTML)
        # loft/sweep/leg/beak 绕序朝外（写反变空心，不许再犯）
        self.assertEqual(
            HTML.count("idx.push(a, a + 1, b, b, a + 1, b + 1)"), 4)


if __name__ == "__main__":
    unittest.main(verbosity=2)
