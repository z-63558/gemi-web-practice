"""第 23 课测试：眼睛再小一点，其他不用变，抽纯函数用 node 真跑。

跑法：python3 test_naiwa_lesson_23.py（需 node）
"""
import json
import pathlib
import subprocess
import unittest

HTML = pathlib.Path(__file__).with_name("naiwa-lesson-23.html").read_text(encoding="utf-8")
PURE = HTML.split("<script>")[1].split("</script>")[0]


def run_js(expr):
    out = subprocess.run(
        ["node", "-e", PURE + f"\nconsole.log(JSON.stringify({expr}))"],
        capture_output=True, text=True, timeout=30)
    assert out.returncode == 0, out.stderr
    return json.loads(out.stdout)


class TestEye23(unittest.TestCase):
    def test_eyes_a_little_smaller(self):
        # 子俊张 22:28：认可第22课，下次眼睛再小一点。
        # 虹膜 0.128 -> 0.117（约小 9%，“一点”不是大改），
        # 瞳孔/眼眶同比例，瞳孔占虹膜比例基本不变
        m = run_js("eye23Metrics()")
        self.assertAlmostEqual(m["eyeR22"], 0.128, delta=1e-9)
        self.assertLess(m["eyeR23"], m["eyeR22"] - 0.008)
        self.assertGreater(m["eyeScale"], 0.88)
        self.assertLess(m["eyeScale"], 0.95)
        self.assertLess(m["pupilR23"], m["pupilR22"])
        self.assertLess(m["rimR23"], m["rimR22"])
        self.assertAlmostEqual(m["pupilRatio23"], m["pupilRatio22"], delta=0.01)
        # 眼睛变小后两眼内侧间隙变宽、外缘收进头内
        self.assertGreater(m["eyeGap23"], m["eyeGap22"])
        self.assertLess(m["eyeOuter23"], m["headHalfW"])

    def test_eye_position_and_spacing_unchanged(self):
        # 只缩小，位置/眼距/高度/朝向/鸟喙都不动
        m = run_js("eye23Metrics()")
        self.assertAlmostEqual(m["eyeX"], 0.215, delta=1e-9)
        self.assertAlmostEqual(m["eyeY"], 0.97, delta=1e-9)
        self.assertAlmostEqual(m["eyeSpacing"], 0.43, delta=1e-9)
        self.assertAlmostEqual(m["eyeYaw"], 0.42, delta=1e-9)
        self.assertAlmostEqual(m["beakY"], 0.835, delta=1e-9)
        self.assertTrue(m["sectionsSameAs22"])


class TestRegression23(unittest.TestCase):
    def test_other_parts_untouched(self):
        # 第22课头/连接/手部 + 腹部/脚掌/材质/大笑/相机/环抱回归
        h = run_js("head22Metrics()")
        self.assertLess(h["connRatio22"], 1.20)
        self.assertGreater(h["depthWidth22"], 1.10)
        self.assertLess(h["snout22"], h["snout21"] - 0.015)
        self.assertTrue(h["lowerBodySame"])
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
        for token in ["btnEye22", "btnEye23", "applyEye23", "eyes22",
                      "btnHead21", "btnHead22", "applyHead22",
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
