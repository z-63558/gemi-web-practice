"""第 27 课测试：眼眶暗环与嘴线顺滑，抽纯函数用 node 真跑。

跑法：python3 test_naiwa_lesson_27.py（需 node）
"""
import json
import pathlib
import subprocess
import unittest

HTML = pathlib.Path(__file__).with_name("naiwa-lesson-27.html").read_text(encoding="utf-8")
PURE = HTML.split("<script>")[1].split("</script>")[0]


def run_js(expr):
    out = subprocess.run(
        ["node", "-e", PURE + f"\nconsole.log(JSON.stringify({expr}))"],
        capture_output=True, text=True, timeout=30)
    assert out.returncode == 0, out.stderr
    return json.loads(out.stdout)


class TestFace27(unittest.TestCase):
    def test_rim_ring_wider_softer(self):
        # 旧眼眶扁椭球只露 0.006 宽暗环、边缘斜率陡（硬边）；
        # 新环形曲面暗环放宽数倍、剖面斜率有界、颜色渐变到金黄
        m = run_js("face27Metrics()")
        self.assertAlmostEqual(m["oldRingWidth"], 0.006, delta=0.001)
        self.assertGreater(m["newRingWidth"], 0.018)
        self.assertGreater(m["newRingWidth"], 3 * m["oldRingWidth"])
        self.assertGreater(m["oldMaxSlope"], 2.5)
        self.assertLess(m["newMaxSlope"], 1.6)
        self.assertLess(m["newMaxSlope"], m["oldMaxSlope"] / 2)
        self.assertEqual(m["blendAtPeak"], 1)
        self.assertEqual(m["blendAtOuter"], 0)  # 外圈渐变回身体金黄
        self.assertLess(m["rimOuterZ"], -0.01)  # 外圈沉进头里
        self.assertGreater(m["rimPeakZ"], 0)  # 暗环仍有轻微隆起

    def test_mouth_line_smooth_ends(self):
        # 旧嘴线中心 V 形折角、两端等粗浮在脸面；新嘴线折角
        # 抹平、两端渐细贴脸，中心抬升/线径/端点高度不变
        m = run_js("face27Metrics()")
        self.assertGreater(m["oldKink"], 0.01)
        self.assertLess(m["newKink"], m["oldKink"] / 20)
        self.assertAlmostEqual(m["oldEndLift"], 0.006, delta=0.001)
        self.assertLess(m["newEndLift"], 0.0025)  # 两端贴回脸面
        self.assertAlmostEqual(m["newCenterLift"], m["oldCenterLift"],
                               delta=0.001)
        self.assertAlmostEqual(m["mouthEndYNew"], m["mouthEndYOld"],
                               delta=1e-9)
        self.assertAlmostEqual(m["radiusCenter"], m["radiusOld"],
                               delta=1e-9)
        self.assertLess(m["radiusEnd"], 0.4 * m["radiusOld"])

    def test_eye_size_unchanged(self):
        # 只改眼眶和嘴线：眼睛大小/瞳孔/嘴宽不变（第24课尺寸）
        m = run_js("face27Metrics()")
        self.assertAlmostEqual(m["eyeR"], 0.128, delta=1e-9)
        self.assertAlmostEqual(m["pupilR"], 0.076, delta=1e-9)
        self.assertAlmostEqual(m["mouthHalfW"], 0.155, delta=1e-9)
        head = run_js("head24Metrics()")
        self.assertTrue(head["lowerBodySame"])
        self.assertLess(head["beakProtrude24"], 0.045)  # 喙不动
        self.assertGreaterEqual(head["eyeR24"], 0.128)


class TestRegression27(unittest.TestCase):
    def test_other_parts_untouched(self):
        # 手指（第25课）/脚（第26课）/腹部/手臂环抱/材质/大笑/
        # 相机回归，只改眼眶和嘴线
        fin = run_js("finger25Metrics()")
        for f in fin["fingers"]:
            self.assertGreater(f["curl"], 8.0)
            self.assertGreater(f["worstClear"], 0.0)
        foot = run_js("foot26Metrics()")
        self.assertLessEqual(foot["neu"]["extrema"], 1)
        self.assertLess(foot["neu"]["maxSlope"], 0.0)
        self.assertGreater(foot["neu"]["rollDrop"], 0.04)
        self.assertLess(run_js("bellyMetrics()")["maxGap"], 0.04)
        self.assertLess(run_js("materialMetrics()")["bumpScale"], 0.03)
        self.assertGreater(run_js("laughPose(0.4)")["tilt"], 0.2)
        self.assertGreater(run_js("viewMetrics()")["yawDeg"], 48)
        a = run_js("armMetrics()")
        self.assertTrue(a["shoulderInside"])
        self.assertGreater(a["wrapInward"], 0.15)

    def test_page_interactions_and_winding(self):
        for token in ["btnFace26", "btnFace27", "applyFace27",
                      "rim27Geometry", "rim27Profile", "FACE27",
                      "mouthLinePoint27", "mouthRadius27",
                      "face27Metrics", "rims26", "rims27",
                      "mouthLine27",
                      "btnFoot25", "btnFoot26", "applyFoot26",
                      "btnFinger24", "btnFinger25", "applyFinger25",
                      "btnHead23", "btnHead24", "applyHead24",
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
