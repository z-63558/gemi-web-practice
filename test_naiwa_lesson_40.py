"""第 40 课测试：眼睛再缩小一点。

跑法：python3 test_naiwa_lesson_40.py（需 node）
子俊张 2026-12-18 20:39 反馈：眼睛再缩小一点；
基于第39课只改眼睛大小，其他不动，绿眼露出100%保持。
"""
import json
import pathlib
import subprocess
import sys
import unittest

HERE = pathlib.Path(__file__).parent
HTML = (HERE / "naiwa-lesson-40.html").read_text(encoding="utf-8")
PURE = HTML.split("<script>")[1].split("</script>")[0]
sys.path.insert(0, str(HERE))
import naiwa_blender as nb  # noqa: E402


def run_js(expr):
    out = subprocess.run(
        ["node"], input=PURE + f"\nconsole.log(JSON.stringify({expr}))",
        capture_output=True, text=True, timeout=30)
    assert out.returncode == 0, out.stderr
    return json.loads(out.stdout)


class TestEye40(unittest.TestCase):
    def test_green_eye_still_100_percent_exposed(self):
        # 缩小后绿眼仍100%露出，边缘刚好在头外贴脸、背面连头
        m = run_js("eye40Metrics()")
        self.assertEqual(m["exposedDisc39"], 1.0)
        self.assertEqual(m["exposedDisc40"], 1.0)
        self.assertEqual(m["exposedGreen40"], 1.0)
        self.assertGreater(m["edgeEllipseMin40"], 1.0)
        self.assertLess(m["edgeEllipseMin40"], 1.01)
        self.assertLess(m["backEllipse40"], 1.0)

    def test_eye_smaller_again(self):
        # 虹膜0.115->0.104（再小约一成）、瞳孔0.068->0.061占比
        # 不变、眼眶同比例缩小；eyeSink0.006->0.004只外移0.002
        m = run_js("eye40Metrics()")
        self.assertEqual(m["eyeR39"], 0.115)
        self.assertEqual(m["eyeR40"], 0.104)
        self.assertAlmostEqual(m["eyeScale40"], 0.90, delta=0.01)
        self.assertEqual(m["pupilR40"], 0.061)
        self.assertAlmostEqual(m["pupilRatio40"], 0.068 / 0.115, delta=0.01)
        self.assertLess(m["rimOuter40"], m["rimOuter39"])
        self.assertEqual(m["eyeSink39"], 0.006)
        self.assertEqual(m["eyeSink40"], 0.004)
        self.assertAlmostEqual(m["movedOut"], 0.002, delta=0.0001)
        self.assertAlmostEqual(m["pupilProtrude39"], 0.038, delta=0.001)
        self.assertAlmostEqual(m["pupilProtrude40"], 0.040, delta=0.001)
        self.assertGreater(m["innerGap40"], m["innerGap39"])

    def test_only_eyes_changed(self):
        m = run_js("eye40Metrics()")
        self.assertTrue(m["faceOnlyEyeDiffers"])
        self.assertTrue(m["sectionsSameAs39"])
        self.assertAlmostEqual(m["headTop40"], 1.4097, delta=0.001)
        self.assertAlmostEqual(m["eyeX40"], 0.2021, delta=0.0001)
        self.assertAlmostEqual(m["eyeY40"], 0.9726, delta=0.0001)
        self.assertAlmostEqual(m["spacing40"], 0.4042, delta=0.001)
        self.assertEqual(m["eyeYaw40"], 0.60)
        self.assertEqual(m["irisDepth40"], 0.024)
        self.assertEqual(m["pupilDepth40"], 0.022)
        old = run_js("eye39Metrics()")
        self.assertEqual(old["exposedDisc39"], 1.0)

    def test_blender_script_synced(self):
        self.assertEqual(nb.EYE["x"], 0.2021)
        self.assertEqual(nb.EYE["iris_r"], 0.104)
        self.assertEqual(nb.EYE["pupil_r"], 0.061)
        src = (HERE / "naiwa_blender.py").read_text(encoding="utf-8")
        self.assertIn("z + 0.027", src)
        self.assertIn("z + 0.053", src)
        m = nb.metrics()
        self.assertEqual(m["parts"], 27)
        self.assertTrue(m["all_outward"])
        embedded = HTML.split('id="blender31src">\n')[1].split("</script>")[0]
        self.assertEqual(embedded, src)


class TestRegression40(unittest.TestCase):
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
        for token in ["btnEye39v", "btnEye40", "applyEye40",
                      "eye40Metrics", "FACE40", "FACE40_RIM",
                      "EYE40", "eyes40", "rims40",
                      "btnEye38v", "btnEye39", "applyEye39",
                      "eye39Metrics", "FACE39", "EYE39", "eyes39",
                      "btnEye37v", "btnEye38", "applyEye38",
                      "eye38Metrics", "irisExposed38", "FACE38",
                      "btnHead36", "btnHead37", "applyHead37",
                      "btnBlender31", "btnShader30", "fresnel30",
                      "btnDrag29", "dragTarget29",
                      "btnBody28", "applyBody28",
                      "btnFace27", "applyFace27",
                      "btnFoot26", "applyFoot26",
                      "btnFinger25", "applyFinger25",
                      "stretchGroup.position.x",
                      "laughStart = performance.now()",
                      "from './three.module.js'"]:
            self.assertIn(token, HTML)
        self.assertNotIn("importmap", HTML)
        self.assertEqual(
            HTML.count("idx.push(a, a + 1, b, b, a + 1, b + 1)"), 4)

    def test_single_file_delivery(self):
        single = (HERE / "naiwa-3d-40.html").read_text(encoding="utf-8")
        self.assertIn("btnEye40", single)
        self.assertNotIn("importmap", single)
        self.assertNotIn("./three.module.js", single)
        self.assertNotIn('src="http', single)


if __name__ == "__main__":
    unittest.main(verbosity=2)
