"""第 25 课测试：手指弯曲细节，抽纯函数用 node 真跑。

跑法：python3 test_naiwa_lesson_25.py（需 node）
"""
import json
import pathlib
import subprocess
import unittest

HTML = pathlib.Path(__file__).with_name("naiwa-lesson-25.html").read_text(encoding="utf-8")
PURE = HTML.split("<script>")[1].split("</script>")[0]


def run_js(expr):
    out = subprocess.run(
        ["node", "-e", PURE + f"\nconsole.log(JSON.stringify({expr}))"],
        capture_output=True, text=True, timeout=30)
    assert out.returncode == 0, out.stderr
    return json.loads(out.stdout)


class TestFinger25(unittest.TestCase):
    def test_finger_curl_arc(self):
        # 旧手指线性下弯、弯曲角约 0 度（三根平行小棍）；新手指
        # 根部顺掌面、指节弯曲、指尖扣下，弯曲角明显大于 0
        m = run_js("finger25Metrics()")
        for old in m["old"]:
            self.assertAlmostEqual(old["curl"], 0.0, delta=0.5)
        for f in m["fingers"]:
            self.assertGreater(f["curl"], 8.0)
            self.assertLess(f["curl"], 20.0)  # 自然弯曲，不过折

    def test_three_fingers_differ(self):
        # 中指略长、两侧略短；间距/弯曲/粗细有自然差异，
        # 不再等长等距完全平行
        m = run_js("finger25Metrics()")
        f = m["fingers"]
        self.assertGreater(f[1]["len"], f[0]["len"] + 0.02)  # 中指最长
        self.assertGreater(f[0]["len"], f[2]["len"] + 0.01)  # 下指最短
        self.assertLess(f[1]["tipX"], f[0]["tipX"])  # 中指尖伸得最靠中线
        self.assertLess(f[0]["tipX"], f[2]["tipX"])
        self.assertGreater(m["lenSpread25"], m["lenSpread24"] * 4)
        # 根部间距不等、指尖间距也不等（微微扇开）
        self.assertGreater(abs(m["rootGap25"][0] - m["rootGap25"][1]), 0.005)
        self.assertGreater(abs(m["tipGapY25"][0] - m["tipGapY25"][1]), 0.01)
        # 弯曲总量中指最大、下指最小；粗细中指最粗
        self.assertGreater(f[1]["drop"], f[0]["drop"])
        self.assertGreater(f[0]["drop"], f[2]["drop"])
        self.assertGreater(f[1]["rRoot"], f[0]["rRoot"])
        self.assertGreater(f[0]["rRoot"], f[2]["rRoot"])

    def test_finger_clearance_and_root(self):
        # 手指下表面贴腹不插腹（沿用第22课 clearance 算法，
        # 沿样条采样 41 点）、指尖轻轻扣在腹面上、根部埋进
        # 掌内无断口、掌外不粘连、半径平滑渐细指尖收细
        m = run_js("finger25Metrics()")
        for f in m["fingers"]:
            self.assertGreater(f["worstClear"], 0.0)  # 全程不插腹
            self.assertLess(f["tipClear"], 0.012)  # 指尖贴腹扣下
            self.assertGreater(f["tipClear"], 0.0)
            self.assertLess(f["minEll"], 0.85)  # 穿过掌内，根部埋掌
            self.assertLess(f["rTip"], f["rRoot"] * 0.7)  # 指尖收细
            self.assertGreater(f["rTip"], 0.028)  # 仍短粗圆润不尖
        self.assertGreater(m["minGapOut25"], 0.0)  # 掌外不粘连
        self.assertGreater(m["minTipGap25"], 0.02)  # 指尖分得开
        # 拇指同步顺滑：贴腹不插腹、根部在掌边、指尖收细
        self.assertGreater(m["thumbWorstClear25"], 0.0)
        self.assertLess(m["thumbMinEll25"], 1.05)
        self.assertLess(m["thumbRTip25"], 0.045)


class TestRegression25(unittest.TestCase):
    def test_other_parts_untouched(self):
        # 头部（第24课）/腹部/手臂环抱/脚/材质/大笑/相机回归，
        # 只改手指：手掌位置和第22课手部指标保持原义
        head = run_js("head24Metrics()")
        self.assertTrue(head["lowerBodySame"])
        self.assertLess(head["beakProtrude24"], 0.045)
        self.assertGreaterEqual(head["eyeR24"], 0.128)
        hand = run_js("hand22Metrics()")
        self.assertGreater(hand["fingerWorstClear22"], 0.0)
        self.assertLess(hand["endInHand22"], 0.75)
        self.assertAlmostEqual(hand["fingerTipX22"], 0.20, delta=1e-9)
        self.assertLess(run_js("bellyMetrics()")["maxGap"], 0.04)
        self.assertLess(run_js("foot20Metrics()")["ratio20"], 1.35)
        self.assertLess(run_js("materialMetrics()")["bumpScale"], 0.03)
        self.assertGreater(run_js("laughPose(0.4)")["tilt"], 0.2)
        self.assertGreater(run_js("viewMetrics()")["yawDeg"], 48)
        a = run_js("armMetrics()")
        self.assertTrue(a["shoulderInside"])
        self.assertGreater(a["wrapInward"], 0.15)

    def test_page_interactions_and_winding(self):
        for token in ["btnFinger24", "btnFinger25", "applyFinger25",
                      "arms24", "fingerCurvePoints24", "FINGER25",
                      "fingerRadius25", "thumbCurvePoints25",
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
