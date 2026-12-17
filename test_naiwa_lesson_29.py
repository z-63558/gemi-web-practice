"""第 29 课测试：拖拽抓取点跟手感，抽纯函数用 node 真跑。

跑法：python3 test_naiwa_lesson_29.py（需 node）
"""
import json
import pathlib
import subprocess
import unittest

HTML = pathlib.Path(__file__).with_name("naiwa-lesson-29.html").read_text(encoding="utf-8")
PURE = HTML.split("<script>")[1].split("</script>")[0]


def run_js(expr):
    out = subprocess.run(
        ["node", "-e", PURE + f"\nconsole.log(JSON.stringify({expr}))"],
        capture_output=True, text=True, timeout=30)
    assert out.returncode == 0, out.stderr
    return json.loads(out.stdout)


class TestDrag29(unittest.TestCase):
    def test_no_jump_no_hard_wall(self):
        # 起步不跳：死区过界旧版目标跳 0.025，新版从 0 连续长；
        # 没有硬墙：拉满旧版到顶 0.5 后不动，新版 120px 约 0.456、
        # 继续拉还涨、渐近但不超过 0.5
        m = run_js("drag29Metrics()")
        self.assertGreater(m["jumpOld"], 0.02)
        self.assertLess(m["jumpNew"], 0.001)
        self.assertEqual(m["at120Old"], 0.5)
        self.assertTrue(0.42 < m["at120New"] < 0.48)
        self.assertGreater(m["at480New"], m["at120New"])
        self.assertLess(m["at480New"], 0.5)
        self.assertGreater(m["slopeFarNew"], 0)

    def test_screen_and_zoom_consistent(self):
        # 大小屏同比例手势拉伸量一致；缩小（zoom 大）后拖更少
        # 像素得到同样拉伸，放大反之，手感不随屏幕/缩放漂移
        m = run_js("drag29Metrics()")
        self.assertAlmostEqual(m["smallScreen"], m["bigScreen"], delta=1e-9)
        self.assertAlmostEqual(m["zoomedOut"], m["zoomedIn"], delta=1e-9)

    def test_grab_follows_and_opposite_edge_fixed(self):
        # 匀速拖时抓取点滞后明显变小；斜拖时反方向边真正不动
        # （旧版挪约 0.046）；松手过冲与旧版完全一致，果冻抖回不动
        m = run_js("drag29Metrics()")
        self.assertLess(m["lagNew"], m["lagOld"] * 0.75)
        self.assertGreater(m["oppEdgeOld"], 0.04)
        self.assertLess(abs(m["oppEdgeNew"]), 0.001)
        self.assertAlmostEqual(m["releaseNew"], m["releaseOld"], delta=1e-12)
        self.assertLess(m["releaseNew"], -0.1)  # 松手仍有过冲抖回
        # 帧率一致：30fps 与 120fps 同一时刻位置几乎相同
        self.assertAlmostEqual(m["frame30"], m["frame120"], delta=0.001)


class TestRegression29(unittest.TestCase):
    def test_other_parts_untouched(self):
        # 只改拖拽：身体黄色（第28课）/眼眶嘴线/手指/脚/腹部/
        # 手臂环抱/大笑/相机/头形回归
        m = run_js("drag29Metrics()")
        self.assertEqual(m["body"], 0xDFA83F)
        face = run_js("face27Metrics()")
        self.assertGreater(face["newRingWidth"], 0.018)
        fin = run_js("finger25Metrics()")
        for f in fin["fingers"]:
            self.assertGreater(f["curl"], 8.0)
        foot = run_js("foot26Metrics()")
        self.assertLessEqual(foot["neu"]["extrema"], 1)
        self.assertLess(run_js("bellyMetrics()")["maxGap"], 0.04)
        self.assertGreater(run_js("laughPose(0.4)")["tilt"], 0.2)
        self.assertGreater(run_js("viewMetrics()")["yawDeg"], 48)
        a = run_js("armMetrics()")
        self.assertTrue(a["shoulderInside"])
        self.assertTrue(run_js("head24Metrics()")["lowerBodySame"])

    def test_page_interactions_and_winding(self):
        for token in ["btnDrag28", "btnDrag29", "dragTarget29",
                      "dragTransform29", "dragSpringStep29", "drag29Metrics",
                      "btnBody27", "btnBody28", "applyBody28",
                      "btnFace26", "btnFace27", "applyFace27",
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
