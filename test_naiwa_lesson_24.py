"""第 24 课测试：头部精细重构（只做头部），抽纯函数用 node 真跑。

跑法：python3 test_naiwa_lesson_24.py（需 node）
"""
import json
import pathlib
import subprocess
import unittest

HTML = pathlib.Path(__file__).with_name("naiwa-lesson-24.html").read_text(encoding="utf-8")
PURE = HTML.split("<script>")[1].split("</script>")[0]


def run_js(expr):
    out = subprocess.run(
        ["node", "-e", PURE + f"\nconsole.log(JSON.stringify({expr}))"],
        capture_output=True, text=True, timeout=30)
    assert out.returncode == 0, out.stderr
    return json.loads(out.stdout)


class TestHead24(unittest.TestCase):
    def test_head_outline_egg_and_smooth_neck(self):
        # 子俊张 23:15：有机蛋形、头顶柔和圆弧非宽穹顶、前额向
        # 嘴部收窄、后脑颈背连续；消除头下横向折痕/下巴凸起，
        # 头下颌颈肩连续过渡。身体以下截面逐字不动。
        m = run_js("head24Metrics()")
        self.assertTrue(m["lowerBodySame"])  # y<=0.46 与第23课相同
        self.assertGreater(m["depthWidth24"], 1.08)  # 略纵向延伸
        self.assertLess(m["depthWidth24"], 1.22)  # 不是拉长尖头
        self.assertLess(m["topFull24"], m["topFull23"] - 0.04)  # 头顶收窄
        self.assertLess(m["topFull24"], 0.80)
        self.assertGreater(m["foreheadRecede24"], 0.10)  # 前额向嘴收窄
        # 前面轮廓斜率/曲率突变大幅下降 = 无折痕台阶、无下巴凸起
        self.assertLess(m["frontSlope24"], m["frontSlope23"] * 0.55)
        self.assertLess(m["frontSlope24"], 0.75)
        self.assertLess(m["frontCurv24"], m["frontCurv23"] * 0.65)
        # 喉下仍浅浅凹（头胸过渡），但不深挖
        self.assertLess(m["throat24"], m["chestFront24"])
        self.assertGreater(m["throat24"], m["chestFront24"] - 0.13)
        self.assertLess(m["connRatio24"], 1.25)  # 连接段不比头胖太多

    def test_mouth_weakened_to_thin_slit(self):
        # 大幅弱化三角形鸟喙：伸出/宽/高都大降，尖端变钝，
        # 只剩小巧接近水平的细窄嘴缝贴在脸面上
        m = run_js("head24Metrics()")
        self.assertLess(m["beakProtrude24"], 0.045)
        self.assertLess(m["beakProtrude24"], m["beakProtrude23"] * 0.35)
        self.assertLess(m["beakWidth24"], m["beakWidth23"] * 0.75)
        self.assertLess(m["beakHeight24"], m["beakHeight23"] * 0.75)
        self.assertGreater(m["beakTipRx24"], m["beakTipRx23"] * 2)  # 钝圆不尖
        self.assertLess(m["mouthWidth24"], m["mouthWidth23"])
        self.assertLess(m["mouthFlat24"], 0.01)  # 接近水平
        self.assertLess(m["mouthLineR24"], 0.006)  # 细窄
        # 嘴线中间不再被喙顶起悬空
        self.assertLess(m["mouthCenterLift24"], 0.03)
        self.assertLess(m["mouthCenterLift24"], m["mouthCenterLift23"] * 0.3)

    def test_eyes_large_embedded_side(self):
        # 保留原图大尺寸圆形眼（覆盖再小一点），绿虹膜黑瞳层次，
        # 轻微凸出但自然嵌入；眼位向两侧、朝向贴头侧，
        # 远侧眼在侧前方角度被轮廓自然遮挡
        m = run_js("head24Metrics()")
        self.assertGreaterEqual(m["eyeR24"], 0.128)
        self.assertGreater(m["eyeR24"], m["eyeR23"])
        self.assertAlmostEqual(m["pupilRatio24"], 0.59, delta=0.03)
        self.assertLess(m["eyeProtrude24"], 0.025)  # 轻微凸出
        self.assertLess(m["eyeProtrude24"], m["eyeProtrude23"] * 0.35)
        self.assertGreater(m["eyeX24"], m["eyeX23"])  # 向两侧
        self.assertGreater(m["eyeYaw24"], m["eyeYaw23"] + 0.1)  # 贴头侧
        self.assertGreater(m["eyeAngle24"], m["eyeAngle23"] + 4)
        self.assertLess(m["eyeOuter24"], m["headHalfW24"])  # 眼在头轮廓内


class TestRegression24(unittest.TestCase):
    def test_other_parts_untouched(self):
        # 身体/腹部/手臂/腿脚/材质/大笑/相机回归（只改头部）
        hand = run_js("hand22Metrics()")
        self.assertGreater(hand["fingerWorstClear22"], 0.0)
        self.assertLess(hand["endInHand22"], 0.75)
        self.assertLess(run_js("bellyMetrics()")["maxGap"], 0.04)
        self.assertLess(run_js("foot20Metrics()")["ratio20"], 1.35)
        self.assertLess(run_js("materialMetrics()")["bumpScale"], 0.03)
        self.assertGreater(run_js("laughPose(0.4)")["tilt"], 0.2)
        self.assertGreater(run_js("viewMetrics()")["yawDeg"], 48)
        a = run_js("armMetrics()")
        self.assertTrue(a["shoulderInside"])
        self.assertGreater(a["wrapInward"], 0.15)

    def test_page_interactions_and_winding(self):
        for token in ["btnHead23", "btnHead24", "applyHead24",
                      "body23", "eyes23", "beak23", "SECTIONS24",
                      "btnArm21", "btnArm22", "applyArm22",
                      "btnFoot19", "btnFoot20", "applyFoot20",
                      "btnOldView", "btnNewView", "applyView17",
                      "stretchGroup.position.x",
                      "laughStart = performance.now()",
                      "from './three.module.js'"]:
            self.assertIn(token, HTML)
        self.assertNotIn("importmap", HTML)
        self.assertEqual(
            HTML.count("idx.push(a, a + 1, b, b, a + 1, b + 1)"), 4)


if __name__ == "__main__":
    unittest.main(verbosity=2)
