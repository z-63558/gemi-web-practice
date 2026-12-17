"""第 16 课测试：材质精修（哑光黏土），抽纯函数用 node 真跑。

跑法：python3 test_naiwa_lesson_16.py（需 node）
"""
import json
import pathlib
import subprocess
import unittest

HTML = pathlib.Path(__file__).with_name("naiwa-lesson-16.html").read_text(encoding="utf-8")
PURE = HTML.split("<script>")[1].split("</script>")[0]


def run_js(expr):
    out = subprocess.run(
        ["node", "-e", PURE + f"\nconsole.log(JSON.stringify({expr}))"],
        capture_output=True, text=True, timeout=30)
    assert out.returncode == 0, out.stderr
    return json.loads(out.stdout)


class TestMaterial(unittest.TestCase):
    def test_skin_grain_much_finer(self):
        # 皮肤起伏减半、凹凸降到零头，不再像砂纸
        m = run_js("materialMetrics()")
        self.assertLess(m["toneRange"], 0.04)      # 旧约 0.057
        self.assertLess(m["bumpRange"], 0.13)      # 旧约 0.195
        self.assertLess(m["bumpScale"], m["bumpScaleOld"] * 0.25)

    def test_still_matte_but_soft_light(self):
        # 仍是哑光（粗糙度高）但压镜面、减绒面、灯光总量降下来
        m = run_js("materialMetrics()")
        self.assertGreater(m["roughMin"], 0.85)
        self.assertLess(m["roughMax"], 0.98)
        self.assertGreater(m["roughness"], 0.85)
        self.assertLess(m["specular"], 0.5)
        self.assertLess(m["sheen"], 0.45)
        self.assertLess(m["lightTotal"], m["lightTotalOld"] * 0.85)

    def test_palette_closer_to_reference(self):
        # 身体降饱和不那么橙、腹部对比降低、手脚更橄榄、虹膜更灰
        m = run_js("materialMetrics()")
        self.assertLess(m["bodySat"], m["bodySatOld"] - 0.05)
        self.assertLess(m["bellyContrast"], m["bellyContrastOld"] * 0.92)
        self.assertGreater(m["brownOlive"], m["brownOliveOld"] + 0.08)
        self.assertLess(m["irisSat"], m["irisSatOld"])

    def test_hex_to_linear(self):
        # sRGB 转线性正确（渐变/自查渲染靠它）
        self.assertEqual(run_js("hexToLinear(0x000000)"), [0, 0, 0])
        white = run_js("hexToLinear(0xffffff)")
        for c in white:
            self.assertAlmostEqual(c, 1.0, places=6)
        mid = run_js("hexToLinear(0x808080)")[0]
        self.assertGreater(mid, 0.20)
        self.assertLess(mid, 0.23)

    def test_regression_geometry_untouched(self):
        # 只改材质：头/眼距、腹部、双臂、腿脚、面部、大笑全不动
        h = run_js("headMetrics()")
        self.assertLess(h["eyeSpacing"], 0.5)
        b = run_js("bellyMetrics()")
        self.assertLess(b["maxGap"], 0.04)
        arm = run_js("armMetrics()")
        self.assertGreater(arm["wrapInward"], 0.2)
        leg = run_js("legFootMetrics()")
        self.assertLess(leg["taperRatio"], 0.55)
        face = run_js("faceMetrics()")
        self.assertGreater(face["eyeR"], 0.12)
        self.assertGreater(face["beakProtrude"], 0.08)
        laugh = run_js("laughPose(0.4)")
        self.assertGreater(laugh["tilt"], 0.2)

    def test_page_interactions_and_winding(self):
        # 页面：新旧材质对比、ACES、单侧拉伸、拖空白旋转、三分之四朝左
        for token in ["btnOldMat", "btnNewMat", "applyMaterial16",
                      "ACESFilmicToneMapping", "specularIntensity",
                      "stretchGroup.position.x", "yaw = -0.68",
                      "laughStart = performance.now()",
                      "from './three.module.js'"]:
            self.assertIn(token, HTML)
        self.assertNotIn("importmap", HTML)
        self.assertNotIn("btnOldFace", HTML)  # 第 15 课对比开关已退役
        # loft/sweep/leg/beak 绕序朝外（写反变空心，不许再犯）
        self.assertEqual(
            HTML.count("idx.push(a, a + 1, b, b, a + 1, b + 1)"), 4)


if __name__ == "__main__":
    unittest.main(verbosity=2)
