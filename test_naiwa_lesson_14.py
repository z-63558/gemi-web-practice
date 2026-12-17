"""第 14 课测试：短腿与宽厚三趾脚有机成型，抽纯函数用 node 真跑。

跑法：python3 test_naiwa_lesson_14.py（需 node）
"""
import json
import pathlib
import subprocess
import unittest

HTML = pathlib.Path(__file__).with_name("naiwa-lesson-14.html").read_text(encoding="utf-8")
PURE = HTML.split("<script>")[1].split("</script>")[0]


def run_js(expr):
    out = subprocess.run(
        ["node", "-e", PURE + f"\nconsole.log(JSON.stringify({expr}))"],
        capture_output=True, text=True, timeout=30)
    assert out.returncode == 0, out.stderr
    return json.loads(out.stdout)


class TestOrganicLegsFeet(unittest.TestCase):
    def test_leg_tapers_not_cylinder(self):
        # 腿渐细：脚踝不到大腿一半粗、一路单调变细、椭圆截面
        m = run_js("legFootMetrics()")
        self.assertLess(m["taperRatio"], 0.55)
        self.assertTrue(m["taperMono"])
        self.assertTrue(m["elliptical"])
        self.assertGreater(m["thighRx"], 0.22)  # 大腿短粗有体积

    def test_leg_merges_body_and_foot(self):
        # 大腿根埋进身体、脚踝埋进脚掌，连接处没有悬空接缝
        m = run_js("legFootMetrics()")
        self.assertTrue(m["rootInsideBody"])
        self.assertTrue(m["ankleBuriedInFoot"])

    def test_toes_fused_one_surface(self):
        # 三趾是整块脚掌前缘的圆凸：趾峰比趾沟明显靠前、两角
        # 收圆往后；新脚没有独立趾零件（旧对比组才有椭球趾）
        m = run_js("legFootMetrics()")
        self.assertGreater(m["grooveDepth"], 0.05)
        self.assertLess(m["grooveDepth"], 0.13)  # 浅沟，不是鸭蹼深叉
        self.assertLess(m["cornerZ"], m["grooveZ"])
        self.assertIn("footGeometry", HTML)
        self.assertEqual(HTML.count("toeOffsets()"), 2)  # 定义+旧版对比

    def test_foot_wide_thick_flat_stance(self):
        # 脚宽厚扁平：长宽比合理、脚踝处厚脚尖薄、双脚有间距、
        # 脚底贴近地面不悬空不陷地
        m = run_js("legFootMetrics()")
        self.assertGreater(m["footWidth"], 0.5)
        self.assertGreater(m["footLength"] / m["footWidth"], 1.5)
        self.assertLess(m["footLength"] / m["footWidth"], 2.1)
        self.assertGreater(m["footThickAnkle"], m["footThickToe"] * 1.8)
        self.assertGreater(m["stanceGap"], 0.15)
        self.assertAlmostEqual(m["bottomY"], -1.82, places=2)

    def test_color_gradient_gold_to_brown(self):
        # 颜色：腿上部金黄、脚踝变深棕、脚尖比脚跟更深，非浅米色
        m = run_js("legFootMetrics()")
        top, ankle = m["legColorTop"], m["legColorAnkle"]
        self.assertGreater(top[0], top[1])
        self.assertGreater(top[1], top[2])
        self.assertLess(ankle[0], top[0] * 0.6)
        self.assertLess(m["footColorToe"][0], m["footColorHeel"][0])
        self.assertLess(m["footColorToe"][0], 0.35)

    def test_regression_head_belly_arms_laugh_page(self):
        # 已好的不动：小头近眼距、腹部贴面、双臂环抱、大笑；
        # 页面新旧腿脚对比、单侧拉伸、拖空白旋转、三分之四朝左
        h = run_js("headMetrics()")
        self.assertLess(h["eyeSpacing"], 0.5)
        self.assertLess(h["turn"], 12)
        b = run_js("bellyMetrics()")
        self.assertLess(b["maxGap"], 0.04)
        arm = run_js("armMetrics()")
        self.assertGreater(arm["wrapInward"], 0.2)
        laugh = run_js("laughPose(0.4)")
        self.assertGreater(laugh["tilt"], 0.2)
        for token in ["btnOldLegs", "btnNewLegs", "legGeometry",
                      "footGeometry", "stretchGroup.position.x",
                      "yaw = -0.68", "btnClay",
                      "laughStart = performance.now()",
                      "from './three.module.js'"]:
            self.assertIn(token, HTML)
        self.assertNotIn("importmap", HTML)
        # loft/sweep/leg 绕序朝外（写反变空心，已犯过两次不许再犯）
        self.assertEqual(
            HTML.count("idx.push(a, a + 1, b, b, a + 1, b + 1)"), 3)


if __name__ == "__main__":
    unittest.main(verbosity=2)
