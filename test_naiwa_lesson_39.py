"""第 39 课测试：眼睛再小一点、绿色眼珠露出100%。

跑法：python3 test_naiwa_lesson_39.py（需 node）
子俊张 2026-12-18 20:24 反馈：眼睛再小一点，绿色眼珠
露出100%（完全露出、不埋）；基于第38课只改眼睛，其他不动。
"""
import json
import pathlib
import subprocess
import sys
import unittest

HERE = pathlib.Path(__file__).parent
HTML = (HERE / "naiwa-lesson-39.html").read_text(encoding="utf-8")
PURE = HTML.split("<script>")[1].split("</script>")[0]
sys.path.insert(0, str(HERE))
import naiwa_blender as nb  # noqa: E402


def run_js(expr):
    out = subprocess.run(
        ["node"], input=PURE + f"\nconsole.log(JSON.stringify({expr}))",
        capture_output=True, text=True, timeout=30)
    assert out.returncode == 0, out.stderr
    return json.loads(out.stdout)


class TestEye39(unittest.TestCase):
    def test_green_eye_100_percent_exposed(self):
        # 第38课虹膜圆面露约72%、绿色环带约68%；缩小+外移后
        # 圆面和绿色环带都100%在头外，整圈绿眼露全
        m = run_js("eye39Metrics()")
        self.assertAlmostEqual(m["exposedDisc38"], 0.72, delta=0.02)
        self.assertAlmostEqual(m["exposedGreen38"], 0.68, delta=0.02)
        self.assertEqual(m["exposedDisc39"], 1.0)
        self.assertEqual(m["exposedGreen39"], 1.0)
        # 虹膜边缘一圈刚好全部在头外（椭圆值>1）但贴近1，
        # 没有飘离脸面；眼球背面仍在头里（<1），不悬空
        self.assertGreater(m["edgeEllipseMin39"], 1.0)
        self.assertLess(m["edgeEllipseMin39"], 1.01)
        self.assertLess(m["backEllipse39"], 1.0)

    def test_eye_smaller_and_moved_out(self):
        # 虹膜0.128->0.115（约小一成）、瞳孔0.076->0.068占比
        # 不变、眼眶同比例缩小；eyeSink0.026->0.006外移0.020
        m = run_js("eye39Metrics()")
        self.assertEqual(m["eyeR38"], 0.128)
        self.assertEqual(m["eyeR39"], 0.115)
        self.assertAlmostEqual(m["eyeScale39"], 0.90, delta=0.01)
        self.assertEqual(m["pupilR39"], 0.068)
        self.assertAlmostEqual(m["pupilRatio39"], 0.076 / 0.128, delta=0.01)
        self.assertLess(m["rimOuter39"], m["rimOuter38"])
        self.assertEqual(m["eyeSink38"], 0.026)
        self.assertEqual(m["eyeSink39"], 0.006)
        self.assertAlmostEqual(m["movedOut"], 0.020, delta=0.0001)
        self.assertAlmostEqual(m["pupilProtrude38"], 0.018, delta=0.001)
        self.assertAlmostEqual(m["pupilProtrude39"], 0.038, delta=0.001)

    def test_only_eyes_changed(self):
        # 眼距/眼高/朝向/深度不变，FACE 其余参数、头截面与
        # 第38课逐字相同（头形/嘴/身体全不动）
        m = run_js("eye39Metrics()")
        self.assertTrue(m["faceOnlyEyeDiffers"])
        self.assertTrue(m["sectionsSameAs38"])
        self.assertAlmostEqual(m["headTop39"], 1.4097, delta=0.001)
        self.assertAlmostEqual(m["eyeX39"], 0.2021, delta=0.0001)
        self.assertAlmostEqual(m["eyeY39"], 0.9726, delta=0.0001)
        self.assertAlmostEqual(m["spacing39"], 0.4042, delta=0.001)
        self.assertEqual(m["eyeYaw39"], 0.60)
        self.assertEqual(m["irisDepth39"], 0.024)
        self.assertEqual(m["pupilDepth39"], 0.022)
        # 第38课指标仍在（旧眼睛留作对比）
        old = run_js("eye38Metrics()")
        self.assertAlmostEqual(old["exposedDisc38"], 0.70, delta=0.05)

    def test_blender_script_synced(self):
        self.assertEqual(nb.EYE["x"], 0.2021)
        self.assertEqual(nb.EYE["iris_r"], 0.115)
        self.assertEqual(nb.EYE["pupil_r"], 0.068)
        src = (HERE / "naiwa_blender.py").read_text(encoding="utf-8")
        self.assertIn("z + 0.025", src)   # 虹膜随眼组外移0.020
        self.assertIn("z + 0.051", src)   # 瞳孔同量外移
        m = nb.metrics()
        self.assertEqual(m["parts"], 27)
        self.assertTrue(m["all_outward"])
        embedded = HTML.split('id="blender31src">\n')[1].split("</script>")[0]
        self.assertEqual(embedded, src)


class TestRegression39(unittest.TestCase):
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
        for token in ["btnEye38v", "btnEye39", "applyEye39",
                      "eye39Metrics", "FACE39", "FACE39_RIM",
                      "EYE39", "eyes39", "rims39",
                      "btnEye37v", "btnEye38", "applyEye38",
                      "eye38Metrics", "irisExposed38", "FACE38",
                      "EYE38", "eyes38", "rims38",
                      "btnHead36", "btnHead37", "applyHead37",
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
        single = (HERE / "naiwa-3d-39.html").read_text(encoding="utf-8")
        self.assertIn("btnEye39", single)
        self.assertNotIn("importmap", single)
        self.assertNotIn("./three.module.js", single)
        self.assertNotIn('src="http', single)


if __name__ == "__main__":
    unittest.main(verbosity=2)
