"""第 12 课测试：沿曲线扫掠的真环抱手臂，抽纯函数用 node 真跑。

跑法：python3 test_naiwa_lesson_12.py（需 node）
"""
import json
import pathlib
import subprocess
import unittest

HTML = pathlib.Path(__file__).with_name("naiwa-lesson-12.html").read_text(encoding="utf-8")
PURE = HTML.split("<script>")[1].split("</script>")[0]


def run_js(expr):
    out = subprocess.run(
        ["node", "-e", PURE + f"\nconsole.log(JSON.stringify({expr}))"],
        capture_output=True, text=True, timeout=30)
    assert out.returncode == 0, out.stderr
    return json.loads(out.stdout)


class TestHuggingArms(unittest.TestCase):
    def test_shoulder_grows_from_body_side(self):
        # 肩根埋进身体侧面，连接处无接缝（不是外挂零件）
        m = run_js("armMetrics()")
        self.assertTrue(m["shoulderInside"])

    def test_forearm_wraps_inward_and_forward(self):
        # 真环抱：肘在外侧，前臂向前再向内收绕住腹部
        m = run_js("armMetrics()")
        self.assertGreater(m["wrapInward"], 0.2)
        self.assertGreater(m["wristForward"], 0.2)
        self.assertLess(m["wristX"], m["elbowX"])

    def test_hand_and_fingers_conform_to_belly(self):
        # 手掌贴腹面（间隙小不悬空）、手指朝中线伸且贴面
        m = run_js("armMetrics()")
        self.assertGreater(m["handGap"], 0)
        self.assertLess(m["handGap"], 0.08)
        self.assertGreater(m["fingerInward"], 0.2)
        self.assertGreater(m["fingerGap"], 0)
        self.assertLess(m["fingerGap"], 0.06)

    def test_tapered_smooth_sweep(self):
        # 肩粗腕细（不是等粗圆柱），中心线光滑无折角
        m = run_js("armMetrics()")
        self.assertGreater(m["radiusShoulder"], m["radiusWrist"] * 1.6)
        self.assertLess(m["maxTurnDeg"], 12)

    def test_body_belly_laugh_and_page_regression(self):
        # 第 11 课非对称身体、第 10 课腹部贴面、大笑保留；
        # 页面：新旧手臂对比、单侧拉伸、拖空白旋转、三分之四朝左
        a = run_js("asymmetryMetrics()")
        self.assertGreater(a["frontBackDiff"], 0.15)
        b = run_js("bellyMetrics()")
        self.assertLess(b["maxGap"], 0.04)
        laugh = run_js("laughPose(0.4)")
        self.assertGreater(laugh["tilt"], 0.2)
        for token in ["btnOldArms", "btnNewArms", "sweepGeometry",
                      "stretchGroup.position.x", "yaw = -0.68",
                      "btnClay", "laughStart = performance.now()"]:
            self.assertIn(token, HTML)


if __name__ == "__main__":
    unittest.main(verbosity=2)
