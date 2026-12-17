"""第 22 课测试：头圆润一点 + 连接瘦一点 + 修手部穿模，抽纯函数用 node 真跑。

跑法：python3 test_naiwa_lesson_22.py（需 node）
"""
import json
import pathlib
import subprocess
import unittest

HTML = pathlib.Path(__file__).with_name("naiwa-lesson-22.html").read_text(encoding="utf-8")
PURE = HTML.split("<script>")[1].split("</script>")[0]


def run_js(expr):
    out = subprocess.run(
        ["node", "-e", PURE + f"\nconsole.log(JSON.stringify({expr}))"],
        capture_output=True, text=True, timeout=30)
    assert out.returncode == 0, out.stderr
    return json.loads(out.stdout)


class TestHead22(unittest.TestCase):
    def test_head_rounder_a_little_not_ball(self):
        # 子俊张：头部再圆润一点、不用太多。深/宽比 1.20->约1.15
        # （小幅回调），仍明显大于第20课圆球头的约1.01；头顶截面
        # 更饱满，吻部略收不那么尖
        m = run_js("head22Metrics()")
        self.assertLess(m["depthWidth22"], m["depthWidth21"] - 0.03)
        self.assertGreater(m["depthWidth22"], 1.10)
        self.assertGreater(m["topFull22"], m["topFull21"] + 0.03)
        self.assertLess(m["snout22"], m["snout21"] - 0.015)
        self.assertGreater(m["snout22"], 0.74)  # 仍朝前伸，不缩回去

    def test_connection_slim_like_head(self):
        # 头和身体连接处再瘦一点、和头部差不多瘦：连接宽/头宽
        # 约1.35 -> 约1.15；喉下凹陷保留（喉前低于胸前和吻部）
        m = run_js("head22Metrics()")
        self.assertLess(m["connRatio22"], 1.20)
        self.assertGreater(m["connRatio21"], 1.30)
        self.assertLess(m["connWidth22"], m["connWidth21"] - 0.12)
        self.assertLess(m["throat22"], m["chestFront22"])
        self.assertLess(m["throat22"], m["snout22"] - 0.12)

    def test_eyes_unchanged_and_lower_body_untouched(self):
        # 眼睛仍不用改；y<=0.34 身体截面逐字相同（第17课比例不动）
        m = run_js("head22Metrics()")
        self.assertAlmostEqual(m["eyeX"], 0.215, delta=1e-9)
        self.assertAlmostEqual(m["eyeY"], 0.97, delta=1e-9)
        self.assertAlmostEqual(m["eyeR"], 0.128, delta=1e-9)
        self.assertAlmostEqual(m["pupilR"], 0.076, delta=1e-9)
        self.assertTrue(m["lowerBodySame"])


class TestHand22(unittest.TestCase):
    def test_no_clipping_into_belly(self):
        # 第21课穿模：掌背陷约0.05、指管下表面陷约0.03、拇指陷约0.01
        # 第22课：掌背只轻贴（陷<0.02 保接触），手指/拇指下表面
        # 在腹部贴面之上（贴腹不插腹），也不悬空太远
        m = run_js("hand22Metrics()")
        self.assertLess(m["palmBackClear21"], -0.04)
        self.assertGreater(m["palmBackClear22"], -0.02)
        self.assertLess(m["fingerWorstClear21"], -0.025)
        self.assertGreater(m["fingerWorstClear22"], 0.0)
        self.assertLess(m["fingerBestClear22"], 0.04)
        self.assertLess(m["thumbWorstClear21"], 0.0)
        self.assertGreater(m["thumbWorstClear22"], 0.0)

    def test_forearm_still_connected_not_poking_out(self):
        # 修穿模不能把连接修断：前臂末端仍埋在掌内（归一化<1），
        # 且管子前面不穿出掌面；末端比第21课收细
        m = run_js("hand22Metrics()")
        self.assertLess(m["endInHand22"], 0.75)
        self.assertLess(m["endFront22"], m["palmFront22"])
        self.assertLess(m["radiusEnd22"], 0.082)
        # 指尖伸出手掌内缘露在肚皮上（第21课指尖只到掌缘、全埋在掌里）
        self.assertLess(m["fingerTipX22"], m["palmInnerEdgeX"] - 0.04)
        self.assertGreater(m["radiusWrist22"], m["radiusEnd22"])


class TestRegression22(unittest.TestCase):
    def test_other_parts_untouched(self):
        # 腹部贴面/脚掌/材质/大笑/相机/环抱回归，其他不用变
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
        # 第21课体检仍可真跑（对比开关的数据没被改坏）
        self.assertGreater(run_js("head21Metrics()")["snout21"], 0.79)
        self.assertLess(run_js("armHand21Metrics()")["endInHand21"], 0.6)

    def test_page_interactions_and_winding(self):
        for token in ["btnHead21", "btnHead22", "applyHead22",
                      "btnArm21", "btnArm22", "applyArm22",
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
