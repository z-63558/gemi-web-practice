"""第 38 课测试：眼睛嵌入回调、绿色眼球露出约70%。

跑法：python3 test_naiwa_lesson_38.py（需 node）
子俊张 2026-12-18 14:34 补充反馈：眼睛嵌入还是太深，
绿色眼球露出70%左右；基于第37课只调嵌入深度，其他不动。
"""
import json
import pathlib
import subprocess
import sys
import unittest

HERE = pathlib.Path(__file__).parent
HTML = (HERE / "naiwa-lesson-38.html").read_text(encoding="utf-8")
PURE = HTML.split("<script>")[1].split("</script>")[0]
sys.path.insert(0, str(HERE))
import naiwa_blender as nb  # noqa: E402


def run_js(expr):
    out = subprocess.run(
        ["node"], input=PURE + f"\nconsole.log(JSON.stringify({expr}))",
        capture_output=True, text=True, timeout=30)
    assert out.returncode == 0, out.stderr
    return json.loads(out.stdout)


class TestEye38(unittest.TestCase):
    def test_green_eye_about_70_percent_exposed(self):
        # 第37课虹膜圆面只露约28%、绿色环带约36%（埋太深）；
        # 外移后圆面约72%、绿色环带约68%，合起来约七成
        m = run_js("eye38Metrics()")
        self.assertAlmostEqual(m["exposedDisc37"], 0.285, delta=0.02)
        self.assertAlmostEqual(m["exposedGreen37"], 0.364, delta=0.02)
        self.assertAlmostEqual(m["exposedDisc38"], 0.70, delta=0.05)
        self.assertAlmostEqual(m["exposedGreen38"], 0.70, delta=0.05)
        avg = (m["exposedDisc38"] + m["exposedGreen38"]) / 2
        self.assertAlmostEqual(avg, 0.70, delta=0.03)

    def test_only_embedding_depth_changed(self):
        # 只动 eyeSink 0.038 -> 0.026（眼组外移0.012），
        # FACE 其余参数、头截面与第37课逐字相同
        m = run_js("eye38Metrics()")
        self.assertEqual(m["eyeSink37"], 0.038)
        self.assertEqual(m["eyeSink38"], 0.026)
        self.assertAlmostEqual(m["movedOut"], 0.012, delta=0.0001)
        self.assertTrue(m["faceOnlySinkDiffers"])
        self.assertTrue(m["sectionsSameAs37"])
        self.assertAlmostEqual(m["headTop38"], 1.4097, delta=0.001)
        self.assertAlmostEqual(m["pupilProtrude37"], 0.006, delta=0.001)
        self.assertAlmostEqual(m["pupilProtrude38"], 0.018, delta=0.001)

    def test_eye_size_spacing_position_unchanged(self):
        # 眼睛大小/眼距/眼高/朝向/深度全不变
        m = run_js("eye38Metrics()")
        self.assertEqual(m["eyeR38"], 0.128)
        self.assertEqual(m["pupilR38"], 0.076)
        self.assertAlmostEqual(m["eyeX38"], 0.2021, delta=0.0001)
        self.assertAlmostEqual(m["eyeY38"], 0.9726, delta=0.0001)
        self.assertAlmostEqual(m["spacing38"], 0.4042, delta=0.001)
        self.assertEqual(m["eyeYaw38"], 0.60)
        self.assertEqual(m["irisDepth38"], 0.024)
        self.assertEqual(m["pupilDepth38"], 0.022)
        # 第37课头部指标仍在（头没动）
        h = run_js("head37Metrics()")
        self.assertAlmostEqual(h["headWRatio"], 0.94, delta=0.005)
        self.assertTrue(h["lowerSame"])

    def test_blender_script_synced(self):
        self.assertEqual(nb.EYE["x"], 0.2021)
        self.assertEqual(nb.EYE["iris_r"], 0.128)
        src = (HERE / "naiwa_blender.py").read_text(encoding="utf-8")
        self.assertIn("z + 0.005", src)   # 虹膜随眼组外移0.012
        self.assertIn("z + 0.031", src)   # 瞳孔同量外移
        m = nb.metrics()
        self.assertEqual(m["parts"], 27)
        self.assertTrue(m["all_outward"])
        embedded = HTML.split('id="blender31src">\n')[1].split("</script>")[0]
        self.assertEqual(embedded, src)


class TestRegression38(unittest.TestCase):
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
        for token in ["btnEye37v", "btnEye38", "applyEye38",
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
        single = (HERE / "naiwa-3d-38.html").read_text(encoding="utf-8")
        self.assertIn("btnEye38", single)
        self.assertNotIn("importmap", single)
        self.assertNotIn("./three.module.js", single)
        self.assertNotIn('src="http', single)


if __name__ == "__main__":
    unittest.main(verbosity=2)
