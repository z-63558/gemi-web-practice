"""第 37 课测试：整个头部等比例缩小一点。

跑法：python3 test_naiwa_lesson_37.py（需 node）
子俊张 2026-12-18 14:18 补充反馈：整个头部也稍微等比例
缩小一点；基于第36课只改这一处，身体和眼睛大小不动。
"""
import json
import pathlib
import subprocess
import sys
import unittest

HERE = pathlib.Path(__file__).parent
HTML = (HERE / "naiwa-lesson-37.html").read_text(encoding="utf-8")
PURE = HTML.split("<script>")[1].split("</script>")[0]
sys.path.insert(0, str(HERE))
import naiwa_blender as nb  # noqa: E402


def run_js(expr):
    out = subprocess.run(
        ["node"], input=PURE + f"\nconsole.log(JSON.stringify({expr}))",
        capture_output=True, text=True, timeout=30)
    assert out.returncode == 0, out.stderr
    return json.loads(out.stdout)


class TestHead37(unittest.TestCase):
    def test_head_proportionally_smaller(self):
        # 整头宽/深同乘约0.94，头顶1.455 -> 约1.410，
        # 脖子过渡区收细但比头部收得少（平滑过渡不断口）
        m = run_js("head37Metrics()")
        self.assertEqual(m["scale"], 0.94)
        self.assertAlmostEqual(m["top36"], 1.455, delta=0.001)
        self.assertAlmostEqual(m["top37"], 1.4097, delta=0.002)
        self.assertAlmostEqual(m["headWRatio"], 0.94, delta=0.005)
        self.assertAlmostEqual(m["headDepthRatio"], 0.94, delta=0.005)
        self.assertGreater(m["neckWRatio"], 0.94)
        self.assertLess(m["neckWRatio"], 1.0)

    def test_body_unchanged(self):
        # y<=0.46 身体截面与第36课逐字相同；轮廓转角仍约1度，
        # 过渡无折痕/横向环带不回来
        m = run_js("head37Metrics()")
        self.assertTrue(m["lowerSame"])
        self.assertLess(m["turnRx37"], 2.0)
        self.assertLess(m["turnFront37"], 2.0)
        self.assertLess(m["turnBack37"], 2.0)

    def test_eyes_size_embedding_unchanged(self):
        # 眼睛大小不变，眼心随头等比例走，第36课嵌入深度不变
        m = run_js("head37Metrics()")
        self.assertEqual(m["eyeR37"], 0.128)
        self.assertEqual(m["pupilR37"], 0.076)
        self.assertAlmostEqual(m["eyeX37"], 0.215 * 0.94, delta=0.001)
        self.assertAlmostEqual(m["eyeY37"], 0.9726, delta=0.001)
        self.assertAlmostEqual(m["pupilProtrude37"], 0.006, delta=0.001)
        e = run_js("eye36Metrics()")  # 第36课眼距/嵌入指标仍在
        self.assertAlmostEqual(e["spacing36"], 0.43, delta=0.001)

    def test_mouth_scales_with_head(self):
        m = run_js("head37Metrics()")
        self.assertAlmostEqual(m["beakY37"], 0.8363, delta=0.001)
        self.assertAlmostEqual(m["mouthHalfWRatio"], 0.94, delta=0.005)

    def test_blender_script_synced(self):
        self.assertEqual(nb.EYE["x"], 0.2021)
        self.assertEqual(nb.EYE["iris_r"], 0.128)
        self.assertAlmostEqual(nb.SECTIONS[-1][0], 1.4097, delta=0.001)
        m = nb.metrics()
        self.assertEqual(m["parts"], 27)
        self.assertTrue(m["all_outward"])
        self.assertAlmostEqual(m["body_height"], 2.6897, delta=0.01)
        embedded = HTML.split('id="blender31src">\n')[1].split("</script>")[0]
        real = (HERE / "naiwa_blender.py").read_text(encoding="utf-8")
        self.assertEqual(embedded, real)


class TestRegression37(unittest.TestCase):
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

    def test_page_interactions_and_winding(self):
        for token in ["btnHead36", "btnHead37", "applyHead37",
                      "head37Metrics", "HEAD37", "SECTIONS37",
                      "EYE37", "FACE37", "eyes37", "beak37", "body37",
                      "btnEye35", "btnEye36", "applyEye36",
                      "eye36Metrics", "EYE36", "FACE36", "eyes36",
                      "btnHead34v", "btnHead35", "applyHead35",
                      "head35Metrics", "SECTIONS35", "body34",
                      "eyes35", "beak35", "FACE35", "surfaceNormal35",
                      "btnHead33v", "btnHead34", "applyHead34",
                      "btnHead32v", "btnHead33", "applyHead33",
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

    def test_single_file_delivery(self):
        single = (HERE / "naiwa-3d-37.html").read_text(encoding="utf-8")
        self.assertIn("btnHead37", single)
        self.assertNotIn("importmap", single)
        self.assertNotIn("./three.module.js", single)
        self.assertNotIn('src="http', single)


if __name__ == "__main__":
    unittest.main(verbosity=2)
