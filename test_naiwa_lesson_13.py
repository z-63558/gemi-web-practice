"""第 13 课测试：头部缩小、眼距拉近、头身过渡更流畅，抽纯函数用 node 真跑。

跑法：python3 test_naiwa_lesson_13.py（需 node）
"""
import json
import pathlib
import subprocess
import unittest

HTML = pathlib.Path(__file__).with_name("naiwa-lesson-13.html").read_text(encoding="utf-8")
PURE = HTML.split("<script>")[1].split("</script>")[0]


def run_js(expr):
    out = subprocess.run(
        ["node", "-e", PURE + f"\nconsole.log(JSON.stringify({expr}))"],
        capture_output=True, text=True, timeout=30)
    assert out.returncode == 0, out.stderr
    return json.loads(out.stdout)


class TestSmallerHeadCloserEyes(unittest.TestCase):
    def test_head_smaller_width_and_height(self):
        # 头再小一点：眼高处头宽和头顶高度都明显收小（宽高一起收，
        # 不是只收窄变尖锥）
        m = run_js("headMetrics()")
        self.assertLess(m["headWidth"], m["headWidthOld"] * 0.93)
        self.assertLess(m["top"], m["topOld"] - 0.05)

    def test_eyes_closer_and_on_face(self):
        # 眼距近一点：眼距收窄两成以上，眼睛仍落在脸面上
        m = run_js("headMetrics()")
        self.assertLess(m["eyeSpacing"], m["eyeSpacingOld"] * 0.82)
        self.assertTrue(m["eyeOnFace"])

    def test_transition_smoother_no_kink(self):
        # 头身过渡更流畅：整条头部轮廓最大转角大幅下降（旧版
        # 头顶一步收太多出折角），且胸以下截面未动
        m = run_js("headMetrics()")
        self.assertLess(m["turn"], m["turnOld"] * 0.6)
        self.assertLess(m["turn"], 12)
        self.assertTrue(m["lowerBodyUnchanged"])

    def test_side_profile_kept(self):
        # 侧面轮廓不丢：喉凹、脸前凸、背长斜坡、前后不对称
        a = run_js("asymmetryMetrics()")
        self.assertGreater(a["throatDip"], 0.03)
        self.assertGreater(a["frontBackDiff"], 0.15)
        self.assertTrue(a["backMono"])
        self.assertGreater(a["backSlope"], 0.5)

    def test_belly_arms_laugh_page_regression(self):
        # 已好的不动：腹部贴面、双臂真环抱、大笑；页面新旧头
        # 对比、单侧拉伸、拖空白旋转、三分之四朝左、本地库
        b = run_js("bellyMetrics()")
        self.assertLess(b["maxGap"], 0.04)
        arm = run_js("armMetrics()")
        self.assertGreater(arm["wrapInward"], 0.2)
        self.assertLess(arm["handGap"], 0.08)
        laugh = run_js("laughPose(0.4)")
        self.assertGreater(laugh["tilt"], 0.2)
        for token in ["btnOldHead", "btnNewHead", "setHeadVariant",
                      "stretchGroup.position.x", "yaw = -0.68",
                      "btnClay", "laughStart = performance.now()",
                      "from './three.module.js'"]:
            self.assertIn(token, HTML)
        self.assertNotIn("importmap", HTML)
        # loft/sweep 绕序朝外（写反变空心，已犯过两次不许再犯）
        self.assertEqual(
            HTML.count("idx.push(a, a + 1, b, b, a + 1, b + 1)"), 2)


if __name__ == "__main__":
    unittest.main(verbosity=2)
