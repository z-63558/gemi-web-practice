"""第 15 课测试：面部眼睛与鸟喙，抽纯函数用 node 真跑。

跑法：python3 test_naiwa_lesson_15.py（需 node）
"""
import json
import pathlib
import subprocess
import unittest

HTML = pathlib.Path(__file__).with_name("naiwa-lesson-15.html").read_text(encoding="utf-8")
PURE = HTML.split("<script>")[1].split("</script>")[0]


def run_js(expr):
    out = subprocess.run(
        ["node", "-e", PURE + f"\nconsole.log(JSON.stringify({expr}))"],
        capture_output=True, text=True, timeout=30)
    assert out.returncode == 0, out.stderr
    return json.loads(out.stdout)


class TestFace(unittest.TestCase):
    def test_eyes_bigger_pupil_big(self):
        # 眼睛放大三成、黑瞳占虹膜约六成、两眼不粘连不超出头
        m = run_js("faceMetrics()")
        self.assertGreater(m["eyeR"], m["eyeROld"] * 1.25)
        self.assertGreater(m["pupilRatio"], 0.55)
        self.assertLess(m["pupilRatio"], 0.68)
        self.assertGreater(m["eyeGap"], 0.12)
        self.assertLess(m["eyeOuter"], m["headHalfW"])

    def test_eyes_turned_outward(self):
        # 眼组朝外转贴头侧（参考图眼睛在头侧面），不是正对前方
        m = run_js("faceMetrics()")
        self.assertGreater(m["eyeYaw"], 0.3)
        self.assertLess(m["eyeYaw"], 0.6)
        n = run_js("eyeNormal(1)")
        self.assertGreater(n[0], 0.35)
        self.assertGreater(n[2], 0.85)

    def test_beak_small_pointed_protruding(self):
        # 喙：比旧横椭球窄、尖端伸出脸面、向尖渐细、微垂
        m = run_js("faceMetrics()")
        self.assertLess(m["beakWidth"], m["beakWidthOld"] * 0.85)
        self.assertGreater(m["beakProtrude"], 0.08)
        self.assertLess(m["beakProtrude"], 0.16)  # 短小，不是长尖嘴
        self.assertLess(m["beakTipThin"], 0.15)
        self.assertGreater(m["beakTipDrop"], 0.03)
        self.assertLess(m["beakHeight"], 0.11)

    def test_mouth_line_flat_on_face(self):
        # 嘴线：细水平线向两边延伸、基本平、两端贴回脸面
        m = run_js("faceMetrics()")
        self.assertGreater(m["mouthWidth"], 0.34)
        self.assertLess(m["mouthWidth"], 0.48)
        self.assertLess(m["mouthFlat"], 0.012)
        self.assertAlmostEqual(m["mouthEndZ"] - m["mouthEndFaceZ"], 0.01, places=3)

    def test_regression_body_belly_arms_legs_laugh(self):
        # 已好的不动：小头近眼距、腹部贴面、双臂环抱、腿脚、大笑
        h = run_js("headMetrics()")
        self.assertLess(h["eyeSpacing"], 0.5)
        self.assertLess(h["turn"], 12)
        b = run_js("bellyMetrics()")
        self.assertLess(b["maxGap"], 0.04)
        arm = run_js("armMetrics()")
        self.assertGreater(arm["wrapInward"], 0.2)
        leg = run_js("legFootMetrics()")
        self.assertLess(leg["taperRatio"], 0.55)
        laugh = run_js("laughPose(0.4)")
        self.assertGreater(laugh["tilt"], 0.2)

    def test_page_interactions_and_winding(self):
        # 页面：新旧面部对比、单侧拉伸、拖空白旋转、三分之四朝左
        for token in ["btnOldFace", "btnNewFace", "beakGeometry",
                      "mouthLinePoint", "stretchGroup.position.x",
                      "yaw = -0.68", "btnClay",
                      "laughStart = performance.now()",
                      "from './three.module.js'"]:
            self.assertIn(token, HTML)
        self.assertNotIn("importmap", HTML)
        # loft/sweep/leg/beak 绕序朝外（写反变空心，不许再犯）
        self.assertEqual(
            HTML.count("idx.push(a, a + 1, b, b, a + 1, b + 1)"), 4)


if __name__ == "__main__":
    unittest.main(verbosity=2)
