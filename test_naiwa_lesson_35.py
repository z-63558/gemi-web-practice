"""第 35 课测试：头部几何修正（蛋形圆弧、眼睛嵌入、嘴细缝、消横向环带）。

跑法：python3 test_naiwa_lesson_35.py（需 node）
子俊张 2026-12-18 08:32 详细要求：基于第34课只改头部几何/
五官/网格法线，身体腹部手臂腿脚站姿颜色材质相机灯光全不动。
"""
import json
import pathlib
import subprocess
import sys
import unittest

HERE = pathlib.Path(__file__).parent
HTML = (HERE / "naiwa-lesson-35.html").read_text(encoding="utf-8")
PURE = HTML.split("<script>")[1].split("</script>")[0]
sys.path.insert(0, str(HERE))
import naiwa_blender as nb  # noqa: E402


def run_js(expr):
    out = subprocess.run(
        ["node", "-e", PURE + f"\nconsole.log(JSON.stringify({expr}))"],
        capture_output=True, text=True, timeout=30)
    assert out.returncode == 0, out.stderr
    return json.loads(out.stdout)


class TestHead35(unittest.TestCase):
    def test_egg_crown_restored(self):
        # 头顶恢复圆润饱满蛋形：顶高 1.380 -> 1.455，不再平顶；
        # y<=0.46 身体逐字不动；头宽保持第32课瘦下来的量级
        m = run_js("head35Metrics()")
        self.assertTrue(m["lowerSame"])
        self.assertAlmostEqual(m["top34"], 1.38, delta=0.001)
        self.assertAlmostEqual(m["top35"], 1.455, delta=0.001)
        self.assertGreater(m["crownRx35"], m["crownRx34"] + 0.05)
        self.assertAlmostEqual(m["headWidth35"], 0.85, delta=0.02)

    def test_forehead_back_gradual(self):
        # 前额斜率一路渐变向嘴收窄（单调变陡、无近竖直后猛折）；
        # 后脑斜率全程温和长弧滑进颈背
        m = run_js("head35Metrics()")
        fs = m["foreheadSlope35"]
        for a, b in zip(fs, fs[1:]):
            self.assertLess(b, a)          # 逐段更陡，渐变
            self.assertGreater(b - a, -0.25)  # 每段变化小，无折角
        self.assertGreater(fs[0], -0.2)    # 额头上部平缓
        self.assertLess(fs[-1], -0.7)      # 向嘴收窄
        for sl in m["backSlope35"]:
            self.assertGreater(sl, 0.25)
            self.assertLess(sl, 0.7)

    def test_no_ring_bands(self):
        # 横向环带根源修正：旧插值控制层斜率跳变约1.28，
        # 新切线连续插值约0.06；轮廓转角约1度量级；
        # 解析法线接缝两侧同值、控制层两侧连续、朝外
        m = run_js("head35Metrics()")
        self.assertGreater(m["slopeJumpOld"], 0.8)
        self.assertLess(m["slopeJumpNew"], 0.15)
        self.assertLess(m["turnRx35"], 1.5)
        self.assertLess(m["turnFront35"], 1.5)
        self.assertLess(m["turnBack35"], 1.5)
        self.assertLess(m["seamNormalAngle"], 0.01)
        self.assertLess(m["knotNormalAngle"], 1.5)
        self.assertGreater(m["normalFrontZ"], 0.9)
        self.assertGreater(m["normalSideX"], 0.9)
        self.assertGreater(m["normalTopY"], 0.9)
        self.assertIn("surfaceNormal35(y, phi, sections)", HTML)
        self.assertNotIn("geo.computeVertexNormals();\n  return geo;\n}\n"
                         "const body", HTML)

    def test_eyes_embedded_same_size(self):
        # 眼睛大小不变（不靠缩小），只压薄深度自然嵌入：
        # 瞳孔凸出约0.011 -> 约0，绿眼圈变薄，眼位朝向不变
        m = run_js("head35Metrics()")
        self.assertEqual(m["eyeR35"], m["eyeR34"])
        self.assertEqual(m["eyeR35"], 0.128)
        self.assertEqual(m["pupilR35"], 0.076)
        self.assertGreater(m["pupilProtrude34"], 0.008)
        self.assertLess(abs(m["pupilProtrude35"]), 0.004)
        self.assertLess(m["irisDepth35"], m["irisDepth34"])
        self.assertLess(m["rimPeak35"], m["rimPeak34"])
        self.assertLess(m["rimOuter35"], m["rimOuter34"])
        self.assertEqual(m["eyeX"], 0.255)
        self.assertEqual(m["eyeY"], 0.99)
        self.assertEqual(m["eyeYaw35"], 0.60)

    def test_mouth_slit_weakened(self):
        # 喙大幅弱化：伸出 0.032 -> 0.012，嘴缝更短更细贴脸
        m = run_js("head35Metrics()")
        self.assertAlmostEqual(m["beakProtrude34"], 0.032, delta=0.001)
        self.assertLessEqual(m["beakProtrude35"], 0.015)
        self.assertLess(m["beakWidth35"], 0.09)
        self.assertLess(m["beakHeight35"], 0.04)
        self.assertLess(m["mouthHalfW35"], m["mouthHalfW34"])
        self.assertLess(m["mouthLineR35"], 0.0048)

    def test_blender_script_synced(self):
        m = nb.metrics()
        self.assertEqual(m["parts"], 27)
        self.assertTrue(m["all_outward"])
        self.assertAlmostEqual(m["body_height"], 2.735, delta=0.01)
        js = run_js("blender31Metrics()")
        self.assertAlmostEqual(m["body_height"], js["bodyHeight"], delta=0.01)
        self.assertAlmostEqual(m["body_width"], js["bodyWidth"], delta=0.02)
        embedded = HTML.split('id="blender31src">\n')[1].split("</script>")[0]
        real = (HERE / "naiwa_blender.py").read_text(encoding="utf-8")
        self.assertEqual(embedded, real)
        self.assertEqual(nb.SECTIONS[-1][0], 1.455)


class TestRegression35(unittest.TestCase):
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
        self.assertTrue(run_js("head34Metrics()")["lowerSame"])
        self.assertTrue(run_js("head33Metrics()")["lowerSame"])

    def test_page_interactions_and_winding(self):
        for token in ["btnHead34v", "btnHead35", "applyHead35",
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


if __name__ == "__main__":
    unittest.main(verbosity=2)
