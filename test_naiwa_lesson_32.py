"""第 32 课测试：头和脖子再瘦一圈、头顶去尖。

跑法：python3 test_naiwa_lesson_32.py（需 node）
子俊张 2026-12-18 07:44 反馈：头和脖子整体再瘦一圈；
头顶有点尖、优化。只改这两处，其他不用变。
"""
import json
import pathlib
import subprocess
import sys
import unittest

HERE = pathlib.Path(__file__).parent
HTML = (HERE / "naiwa-lesson-32.html").read_text(encoding="utf-8")
PURE = HTML.split("<script>")[1].split("</script>")[0]
sys.path.insert(0, str(HERE))
import naiwa_blender as nb  # noqa: E402


def run_js(expr):
    out = subprocess.run(
        ["node", "-e", PURE + f"\nconsole.log(JSON.stringify({expr}))"],
        capture_output=True, text=True, timeout=30)
    assert out.returncode == 0, out.stderr
    return json.loads(out.stdout)


class TestHead32(unittest.TestCase):
    def test_head_and_neck_slimmer(self):
        # 脖子宽约1.08->约1.00、头宽约0.91->约0.84、头深约1.04->约0.96
        # （收细约7~8%，是"再瘦一圈"不是换头）；胸口只收约3%平滑过渡
        m = run_js("head32Metrics()")
        self.assertTrue(m["lowerBodySame"])  # y<=0.34 身体一字不动
        self.assertAlmostEqual(m["neckWidth31"], 1.08, delta=0.01)
        self.assertAlmostEqual(m["neckWidth32"], 1.00, delta=0.01)
        self.assertTrue(0.90 < m["neckWidth32"] / m["neckWidth31"] < 0.95)
        self.assertTrue(0.90 < m["headWidth32"] / m["headWidth31"] < 0.95)
        self.assertTrue(0.90 < m["headDepth32"] / m["headDepth31"] < 0.95)
        self.assertTrue(0.96 < m["chestWidth32"] / m["chestWidth31"] < 0.99)
        # 喉下凹陷保留：喉前比胸前和脸前都靠后，头身一体无接缝
        self.assertLess(m["throat32"], m["chestFront32"] - 0.08)
        self.assertLess(m["throat32"], m["faceFront32"] - 0.05)

    def test_crown_no_longer_pointy(self):
        # 头顶加密控制层+上部饱满：y=1.44 半宽约0.088->约0.118，
        # 轮廓最大转角约15度->约11度，半宽一路单调收细不鼓包，
        # 头顶高度只多0.005（比例不变）
        m = run_js("head32Metrics()")
        self.assertTrue(m["crownMono"])
        self.assertGreater(m["crownRx32"], m["crownRx31"] * 1.25)
        self.assertGreater(m["crownTurn31"], 14)
        self.assertLess(m["crownTurn32"], 12)
        self.assertAlmostEqual(m["top32"] - m["top31"], 0.005, delta=0.001)

    def test_eyes_mouth_only_follow_surface(self):
        # 眼睛大小/位置/眼距不动，只随瘦下来的头表面往后贴合
        m = run_js("head32Metrics()")
        self.assertEqual(m["eyeX"], 0.255)
        self.assertEqual(m["eyeY"], 0.99)
        self.assertEqual(m["eyeR"], 0.128)
        self.assertLess(m["eyeSurfaceZ32"], m["eyeSurfaceZ31"] - 0.03)

    def test_blender_script_synced(self):
        # Blender 脚本同步新截面：27部件绕序朝外、尺寸和网页一致、
        # 页面嵌的下载脚本就是 naiwa_blender.py 全文
        m = nb.metrics()
        self.assertEqual(m["parts"], 27)
        self.assertTrue(m["all_outward"])
        self.assertAlmostEqual(m["body_height"], 2.745, delta=0.01)
        self.assertTrue(1.90 < m["body_width"] < 2.02)
        js = run_js("blender31Metrics()")
        self.assertAlmostEqual(m["body_height"], js["bodyHeight"], delta=0.01)
        self.assertAlmostEqual(m["body_width"], js["bodyWidth"], delta=0.02)
        embedded = HTML.split('id="blender31src">\n')[1].split("</script>")[0]
        real = (HERE / "naiwa_blender.py").read_text(encoding="utf-8")
        self.assertEqual(embedded, real)
        # 脚本截面和页面 SECTIONS32 同数（脖子半宽0.500、头顶1.465）
        self.assertEqual(nb.SECTIONS[10][1], 0.500)
        self.assertEqual(nb.SECTIONS[-1][0], 1.465)


class TestRegression32(unittest.TestCase):
    def test_other_parts_untouched(self):
        # 只改头和脖子：着色器/拖拽/黄色/眼眶嘴线/手指/脚/腹部/
        # 手臂环抱/大笑/相机回归
        self.assertEqual(run_js("shader30Metrics()")["edge"], 0.18)
        self.assertLess(run_js("drag29Metrics()")["jumpNew"], 0.001)
        self.assertEqual(run_js("blender31Metrics()")["body"], 0xDFA83F)
        self.assertGreater(run_js("face27Metrics()")["newRingWidth"], 0.018)
        for f in run_js("finger25Metrics()")["fingers"]:
            self.assertGreater(f["curl"], 8.0)
        self.assertLessEqual(run_js("foot26Metrics()")["neu"]["extrema"], 1)
        self.assertLess(run_js("bellyMetrics()")["maxGap"], 0.04)
        self.assertGreater(run_js("laughPose(0.4)")["tilt"], 0.2)
        self.assertGreater(run_js("viewMetrics()")["yawDeg"], 48)
        self.assertTrue(run_js("armMetrics()")["shoulderInside"])
        self.assertTrue(run_js("head24Metrics()")["lowerBodySame"])

    def test_page_interactions_and_winding(self):
        for token in ["btnHead31", "btnHead32", "applyHead32",
                      "head32Metrics", "SECTIONS32", "body31",
                      "btnBlender31", "btnShader30", "fresnel30",
                      "btnDrag29", "dragTarget29",
                      "btnBody28", "applyBody28",
                      "btnFace27", "applyFace27",
                      "btnFoot26", "applyFoot26",
                      "btnFinger25", "applyFinger25",
                      "btnHead23", "btnHead24", "applyHead24",
                      "btnArm22", "applyArm22",
                      "btnFoot20", "applyFoot20",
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
