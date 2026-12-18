"""第 36 课测试：眼距收窄、眼睛嵌入回调适中。

跑法：python3 test_naiwa_lesson_36.py（需 node）
子俊张 2026-12-18 14:17 第35版验收反馈：眼距太宽、眼睛
嵌入太深；只改这两处，眼睛大小不变，其他不用变。
"""
import json
import pathlib
import subprocess
import sys
import unittest

HERE = pathlib.Path(__file__).parent
HTML = (HERE / "naiwa-lesson-36.html").read_text(encoding="utf-8")
PURE = HTML.split("<script>")[1].split("</script>")[0]
sys.path.insert(0, str(HERE))
import naiwa_blender as nb  # noqa: E402


def run_js(expr):
    out = subprocess.run(
        ["node", "-e", PURE + f"\nconsole.log(JSON.stringify({expr}))"],
        capture_output=True, text=True, timeout=30)
    assert out.returncode == 0, out.stderr
    return json.loads(out.stdout)


class TestEye36(unittest.TestCase):
    def test_spacing_narrower(self):
        # 眼心 0.255 -> 0.215，中心距 0.51 -> 0.43，内缘更近；
        # 眼高不变，z 按新 x 处脸面贴放（更靠前）
        m = run_js("eye36Metrics()")
        self.assertEqual(m["eyeX35"], 0.255)
        self.assertEqual(m["eyeX36"], 0.215)
        self.assertAlmostEqual(m["spacing35"], 0.51, delta=0.001)
        self.assertAlmostEqual(m["spacing36"], 0.43, delta=0.001)
        self.assertLess(m["innerGap36"], m["innerGap35"] - 0.05)
        self.assertEqual(m["eyeY36"], 0.99)
        self.assertGreater(m["surfaceZ36"], m["surfaceZ35"])

    def test_embedding_moderate(self):
        # 嵌入回调：瞳孔凸出约-0.001 -> 约+0.006，介于第35课
        # 和第34课（约+0.011）之间，不埋深也不外挂
        m = run_js("eye36Metrics()")
        self.assertLess(abs(m["pupilProtrude35"]), 0.004)
        self.assertGreater(m["pupilProtrude36"], 0.003)
        self.assertLess(m["pupilProtrude36"], m["pupilProtrude34"])
        self.assertAlmostEqual(m["pupilProtrude36"], 0.006, delta=0.001)
        self.assertLess(m["eyeSink36"], m["eyeSink35"])

    def test_size_yaw_unchanged(self):
        # 眼睛大小/朝向/深度不变，只动眼距和嵌入
        m = run_js("eye36Metrics()")
        self.assertEqual(m["eyeR36"], m["eyeR35"])
        self.assertEqual(m["eyeR36"], 0.128)
        self.assertEqual(m["pupilR36"], 0.076)
        self.assertEqual(m["eyeYaw36"], 0.60)
        self.assertEqual(m["irisDepth36"], 0.024)
        self.assertEqual(m["pupilDepth36"], 0.022)

    def test_head_unchanged(self):
        # 头形仍是第35课截面（蛋形顶高1.455、消环带指标不变），
        # 嘴细缝不变——只改眼睛
        m = run_js("eye36Metrics()")
        self.assertTrue(m["sectionsIs35"])
        self.assertAlmostEqual(m["headTop"], 1.455, delta=0.001)
        h = run_js("head35Metrics()")
        self.assertTrue(h["lowerSame"])
        self.assertLess(h["slopeJumpNew"], 0.15)
        self.assertLessEqual(h["beakProtrude35"], 0.015)

    def test_blender_script_synced(self):
        self.assertEqual(nb.EYE["x"], 0.215)
        self.assertEqual(nb.EYE["iris_r"], 0.128)
        m = nb.metrics()
        self.assertEqual(m["parts"], 27)
        self.assertTrue(m["all_outward"])
        self.assertAlmostEqual(m["body_height"], 2.735, delta=0.01)
        embedded = HTML.split('id="blender31src">\n')[1].split("</script>")[0]
        real = (HERE / "naiwa_blender.py").read_text(encoding="utf-8")
        self.assertEqual(embedded, real)


class TestRegression36(unittest.TestCase):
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
        for token in ["btnEye35", "btnEye36", "applyEye36",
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
        single = (HERE / "naiwa-3d-36.html").read_text(encoding="utf-8")
        self.assertIn("btnEye36", single)
        self.assertNotIn("importmap", single)
        self.assertNotIn("./three.module.js", single)
        self.assertNotIn('src="http', single)


if __name__ == "__main__":
    unittest.main(verbosity=2)
