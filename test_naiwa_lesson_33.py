"""第 33 课测试：头顶平一点、后脑与身体连接自然。

跑法：python3 test_naiwa_lesson_33.py（需 node）
子俊张 2026-12-18 08:02 附参考图反馈：头顶可以平一点；
后脑勺和身体连接自然一点。只改这两处，其他不用变，基于第32课。
"""
import json
import pathlib
import subprocess
import sys
import unittest

HERE = pathlib.Path(__file__).parent
HTML = (HERE / "naiwa-lesson-33.html").read_text(encoding="utf-8")
PURE = HTML.split("<script>")[1].split("</script>")[0]
sys.path.insert(0, str(HERE))
import naiwa_blender as nb  # noqa: E402


def run_js(expr):
    out = subprocess.run(
        ["node", "-e", PURE + f"\nconsole.log(JSON.stringify({expr}))"],
        capture_output=True, text=True, timeout=30)
    assert out.returncode == 0, out.stderr
    return json.loads(out.stdout)


class TestHead33(unittest.TestCase):
    def test_back_line_one_long_arc(self):
        # 第32课背线斜率约0.32~0.63（先陡后平、中间鼓出竖直后脑）；
        # 第33课只补 back 一列，斜率收成约0.49~0.55 一条连续长弧
        m = run_js("head33Metrics()")
        self.assertTrue(m["lowerSame"])   # y<=0.46 逐字不动
        self.assertTrue(m["faceSame"])    # 脸侧 rx/front/cz 逐字不动
        self.assertLess(m["slopeLo32"], 0.35)
        self.assertGreater(m["slopeHi32"], 0.60)
        self.assertGreater(m["slopeLo33"], 0.46)
        self.assertLess(m["slopeHi33"], 0.57)
        self.assertLess(m["slopeHi33"] - m["slopeLo33"],
                        (m["slopeHi32"] - m["slopeLo32"]) / 3)
        # 后脑往后补约0.02~0.04 填平折感，不是往前削
        self.assertLess(m["backNeck33"], m["backNeck32"] - 0.02)
        self.assertLess(m["backHead33"], m["backHead32"] + 0.02)

    def test_crown_flatter_not_flat_cut(self):
        # 顶高 1.465->1.450，离顶0.02处半宽约0.10->约0.14，
        # 平缓平弧；半宽一路单调收细不鼓包、没有平切台阶
        m = run_js("head33Metrics()")
        self.assertTrue(m["crownMono"])
        self.assertAlmostEqual(m["top32"], 1.465, delta=0.001)
        self.assertAlmostEqual(m["top33"], 1.45, delta=0.001)
        self.assertGreater(m["crownRx33"], m["crownRx32"] * 1.25)

    def test_face_eyes_unchanged(self):
        # 只改头顶+后脑：眼睛大小位置、脸前表面、头宽（第32课瘦版）不变
        m = run_js("head33Metrics()")
        self.assertEqual(m["eyeX"], 0.255)
        self.assertEqual(m["eyeY"], 0.99)
        self.assertEqual(m["eyeR"], 0.128)
        self.assertAlmostEqual(m["frontEye33"], m["frontEye32"], delta=1e-9)
        self.assertAlmostEqual(m["eyeSurfaceZ33"], m["eyeSurfaceZ32"],
                               delta=1e-9)
        self.assertAlmostEqual(m["headWidth33"], 0.844, delta=0.01)

    def test_blender_script_synced(self):
        m = nb.metrics()
        self.assertEqual(m["parts"], 27)
        self.assertTrue(m["all_outward"])
        self.assertAlmostEqual(m["body_height"], 2.73, delta=0.01)
        js = run_js("blender31Metrics()")
        self.assertAlmostEqual(m["body_height"], js["bodyHeight"], delta=0.01)
        self.assertAlmostEqual(m["body_width"], js["bodyWidth"], delta=0.02)
        embedded = HTML.split('id="blender31src">\n')[1].split("</script>")[0]
        real = (HERE / "naiwa_blender.py").read_text(encoding="utf-8")
        self.assertEqual(embedded, real)
        self.assertEqual(nb.SECTIONS[-1][0], 1.45)


class TestRegression33(unittest.TestCase):
    def test_other_parts_untouched(self):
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
        self.assertTrue(run_js("head32Metrics()")["lowerBodySame"])

    def test_page_interactions_and_winding(self):
        for token in ["btnHead32v", "btnHead33", "applyHead33",
                      "head33Metrics", "SECTIONS33", "body32",
                      "btnHead31", "btnHead32", "applyHead32",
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
