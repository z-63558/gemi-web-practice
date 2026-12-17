"""第 21 课测试：头部重塑 + 手和胳膊连接，抽纯函数用 node 真跑。

跑法：python3 test_naiwa_lesson_21.py（需 node）
"""
import json
import pathlib
import subprocess
import unittest

HTML = pathlib.Path(__file__).with_name("naiwa-lesson-21.html").read_text(encoding="utf-8")
PURE = HTML.split("<script>")[1].split("</script>")[0]


def run_js(expr):
    out = subprocess.run(
        ["node", "-e", PURE + f"\nconsole.log(JSON.stringify({expr}))"],
        capture_output=True, text=True, timeout=30)
    assert out.returncode == 0, out.stderr
    return json.loads(out.stdout)


class TestHead21(unittest.TestCase):
    def test_snout_forward_and_throat_dip(self):
        # 吻部明显朝前伸（约+0.10），喉下凹陷比第20课深一倍多
        m = run_js("head21Metrics()")
        self.assertGreater(m["snout21"], m["snout20"] + 0.08)
        self.assertGreater(m["throatDip21"], m["throatDip20"] + 0.012)
        self.assertLess(m["throat21"], m["throat20"])

    def test_long_head_and_gentle_back_arc(self):
        # 纵向偏长：头深/宽比约1.01->1.20；背线最大陡度下降（长弧）
        m = run_js("head21Metrics()")
        self.assertGreater(m["depthWidth21"], 1.15)
        self.assertLess(m["depthWidth20"], 1.05)
        self.assertLess(m["backSlope21"], m["backSlope20"] - 0.25)
        self.assertGreater(m["foreheadRecede21"], 0.15)

    def test_eyes_unchanged_and_body_untouched(self):
        # 子俊张说眼睛不用改：大小/眼距/高度/朝向与第20课相同；
        # y<=0.58 身体截面逐字相同（第17课比例不动）
        m = run_js("head21Metrics()")
        self.assertAlmostEqual(m["eyeX"], 0.215, delta=1e-9)
        self.assertAlmostEqual(m["eyeY"], 0.97, delta=1e-9)
        self.assertAlmostEqual(m["eyeR"], 0.128, delta=1e-9)
        self.assertAlmostEqual(m["pupilR"], 0.076, delta=1e-9)
        self.assertTrue(m["lowerBodySame"])


class TestArmHand21(unittest.TestCase):
    def test_forearm_ends_inside_hand(self):
        # 第20课末端在掌外（归一化距离>1，有断口）；新版末端埋进掌内
        m = run_js("armHand21Metrics()")
        self.assertGreater(m["endInHand20"], 1.0)
        self.assertLess(m["endInHand21"], 0.6)
        self.assertLess(m["fingerRootInHand21"], 1.0)

    def test_taper_and_color_gradient(self):
        # 肩->腕->进掌末端一路渐细；颜色金黄渐变到与手掌相同的深棕
        m = run_js("armHand21Metrics()")
        self.assertGreater(m["radiusShoulder21"], m["radiusWrist21"])
        self.assertGreater(m["radiusWrist21"], m["radiusEnd21"])
        self.assertTrue(m["colorEndIsBrown"])
        self.assertTrue(m["colorMidIsGold"])
        self.assertAlmostEqual(m["handGap"], 0.045, delta=0.001)


class TestRegression21(unittest.TestCase):
    def test_other_parts_untouched(self):
        # 腹部贴面/脚掌/材质/大笑/相机回归，其他不用变
        self.assertLess(run_js("bellyMetrics()")["maxGap"], 0.04)
        f = run_js("foot20Metrics()")
        self.assertLess(f["ratio20"], 1.35)
        self.assertLess(run_js("materialMetrics()")["bumpScale"], 0.03)
        self.assertGreater(run_js("laughPose(0.4)")["tilt"], 0.2)
        v = run_js("viewMetrics()")
        self.assertGreater(v["yawDeg"], 48)
        a = run_js("armMetrics()")
        self.assertTrue(a["shoulderInside"])
        self.assertGreater(a["wrapInward"], 0.15)

    def test_page_interactions_and_winding(self):
        for token in ["btnHead20", "btnHead21", "applyHead21",
                      "btnArm20", "btnArm21", "applyArm21",
                      "btnFoot19", "btnFoot20", "applyFoot20",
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
