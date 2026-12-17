"""第 26 课测试：脚背斜坡与趾尖圆润，抽纯函数用 node 真跑。

跑法：python3 test_naiwa_lesson_26.py（需 node）
"""
import json
import pathlib
import subprocess
import unittest

HTML = pathlib.Path(__file__).with_name("naiwa-lesson-26.html").read_text(encoding="utf-8")
PURE = HTML.split("<script>")[1].split("</script>")[0]


def run_js(expr):
    out = subprocess.run(
        ["node", "-e", PURE + f"\nconsole.log(JSON.stringify({expr}))"],
        capture_output=True, text=True, timeout=30)
    assert out.returncode == 0, out.stderr
    return json.loads(out.stdout)


class TestFoot26(unittest.TestCase):
    def test_instep_slope_smooth(self):
        # 旧脚背分段插值斜率波浪（多个极值、甚至往上翘）；
        # 新脚背 S 曲线一条斜坡：全程只下不上、无平台波浪
        m = run_js("foot26Metrics()")
        self.assertGreaterEqual(m["old"]["extrema"], 2)
        self.assertGreater(m["old"]["maxSlope"], 0.0)  # 旧版有一段上翘
        self.assertLessEqual(m["neu"]["extrema"], 1)
        self.assertLess(m["neu"]["maxSlope"], 0.0)  # 全程只下不上
        # 中段最陡程度与旧版接近，不是把脚背压平
        self.assertLess(m["neu"]["minSlope"], -0.40)  # 含趾尖滚圆段
        instep = m["neu"]["slopes"][:29]
        self.assertLess(min(instep), -0.28)
        self.assertGreater(min(instep), -0.38)

    def test_toe_roll_round(self):
        # 趾尖顶面滚圆收下、前裙边外凸收圆，尖端仍宽厚不薄
        m = run_js("foot26Metrics()")
        self.assertAlmostEqual(m["old"]["rollDrop"], 0.0, delta=0.001)
        self.assertGreater(m["neu"]["rollDrop"], 0.04)
        self.assertGreater(m["neu"]["tipThick"], 0.15)  # 仍宽厚
        self.assertLess(m["neu"]["tipThick"], m["old"]["tipThick"])
        self.assertGreater(m["neu"]["skirtFront"]["bulge"], 0.03)
        self.assertGreater(m["neu"]["skirtFront"]["frac"], 0.55)
        # 脚跟裙边不变，只圆趾尖前脸
        self.assertAlmostEqual(m["neu"]["skirtHeel"]["bulge"], 0.018, delta=1e-9)
        self.assertAlmostEqual(m["neu"]["skirtHeel"]["frac"], 0.45, delta=1e-9)

    def test_foot_size_unchanged(self):
        # 只改脚背斜坡和趾尖圆润：脚长/脚宽/站距/脚底/趾尖位置/
        # 趾沟深度基本不变，脚踝仍埋进脚掌
        m = run_js("foot26Metrics()")
        for k in ("footLength", "footWidth", "stanceGap", "bottomY", "toeTipZ"):
            self.assertAlmostEqual(m["neu"][k], m["old"][k], delta=0.005, msg=k)
        self.assertGreaterEqual(m["neu"]["grooveDepth"],
                                m["old"]["grooveDepth"] - 0.005)
        self.assertGreater(m["neu"]["grooveTop"], 0.05)  # 趾沟仍清楚
        self.assertTrue(m["neu"]["ankleBuried"])


class TestRegression26(unittest.TestCase):
    def test_other_parts_untouched(self):
        # 头部（第24课）/手指（第25课）/腹部/手臂环抱/材质/大笑/
        # 相机回归，只改脚；旧脚指标保持原义
        head = run_js("head24Metrics()")
        self.assertTrue(head["lowerBodySame"])
        self.assertLess(head["beakProtrude24"], 0.045)
        self.assertGreaterEqual(head["eyeR24"], 0.128)
        fin = run_js("finger25Metrics()")
        for f in fin["fingers"]:
            self.assertGreater(f["curl"], 8.0)
            self.assertGreater(f["worstClear"], 0.0)
        self.assertLess(run_js("bellyMetrics()")["maxGap"], 0.04)
        self.assertLess(run_js("foot20Metrics()")["ratio20"], 1.35)
        self.assertLess(run_js("materialMetrics()")["bumpScale"], 0.03)
        self.assertGreater(run_js("laughPose(0.4)")["tilt"], 0.2)
        self.assertGreater(run_js("viewMetrics()")["yawDeg"], 48)
        a = run_js("armMetrics()")
        self.assertTrue(a["shoulderInside"])
        self.assertGreater(a["wrapInward"], 0.15)

    def test_page_interactions_and_winding(self):
        for token in ["btnFoot25", "btnFoot26", "applyFoot26",
                      "foot26Group", "FOOT26", "foot26Metrics",
                      "footSkirtAt", "toeRoll",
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
