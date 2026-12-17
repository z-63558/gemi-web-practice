"""第 10 课测试：腹部贴面与边缘融合，抽纯函数用 node 真跑。

跑法：python3 test_naiwa_lesson_10.py（需 node）
"""
import json
import pathlib
import subprocess
import unittest

HTML = pathlib.Path(__file__).with_name("naiwa-lesson-10.html").read_text(encoding="utf-8")
PURE = HTML.split("<script>")[1].split("</script>")[0]


def run_js(expr):
    out = subprocess.run(
        ["node", "-e", PURE + f"\nconsole.log(JSON.stringify({expr}))"],
        capture_output=True, text=True, timeout=30)
    assert out.returncode == 0, out.stderr
    return json.loads(out.stdout)


class TestBellyPatch(unittest.TestCase):
    def test_belly_smaller_and_thinner(self):
        # 第三轮：面积适当缩小、不覆盖正面大部分、外凸大幅减薄
        m = run_js("bellyMetrics()")
        self.assertLess(m["areaRatio"], 0.78)      # 面积约缩小三成
        self.assertGreater(m["areaRatio"], 0.55)   # 但不是缩没了
        self.assertLess(m["widthFrac"], 0.55)      # 半宽不到身体最宽一半多
        self.assertLess(m["heightFrac"], 0.50)     # 高不到全高一半
        self.assertLess(m["maxGap"], 0.04)         # 最大外凸仅 0.028
        self.assertLess(m["maxGap"], m["oldDepth"] / 4)  # 不到旧椭球厚 1/4
        self.assertGreater(m["minGap"], 0)         # 全程在表面外，不穿模

    def test_edge_blends_into_body(self):
        # 边缘：抬起量收到近零、斜率趋零（相切无台阶）、颜色回到金黄
        m = run_js("bellyMetrics()")
        self.assertLess(m["minGap"], 0.006)
        self.assertLess(m["edgeSlope"], 0.01)
        self.assertEqual(m["edgeBlend"], 0)        # 边缘=身体色
        self.assertEqual(m["centerBlend"], 1)      # 中心=浅米黄
        r = run_js("[bellyBlend(0.7),bellyBlend(0.9),bellyLift(0),bellyLift(0.9)]")
        self.assertEqual(r[0], 1)                  # 内圈纯米黄
        self.assertTrue(0 < r[1] < 1)              # 外圈渐变中
        self.assertGreater(r[2], r[3])             # 中心抬起多、边缘贴平

    def test_patch_follows_body_surface(self):
        # 曲面片每点都贴着身体表面走（不是平面、不是独立球）
        r = run_js("({c:bellyPoint(0,0),side:bellyPoint(1,0),"
                   "top:bellyPoint(1,Math.PI/2),bot:bellyPoint(1,-Math.PI/2),"
                   "surfC:surfaceZ(BELLY.cy,0)})")
        self.assertAlmostEqual(r["c"][2] - r["surfC"], 0.028, places=3)
        # 侧边点 z 明显小于中心（跟着身体弧面弯回去）
        self.assertLess(r["side"][2], r["c"][2] - 0.12)
        self.assertAlmostEqual(r["side"][0], 0.52, places=6)
        self.assertAlmostEqual(r["top"][1], 0.10, places=6)
        self.assertAlmostEqual(r["bot"][1], -1.06, places=6)

    def test_body_material_eyes_untouched(self):
        # 三结构顺序：这课只改腹部，轮廓保持第 9 课、材质眼睛不动
        r = run_js("({p:profileMetrics(PEAR_PROFILE),laugh:laughPose(0.4),"
                   "idle:laughPose(0),toes:toeOffsets()})")
        self.assertTrue(1.15 < r["p"]["ratio"] < 1.35)   # 纵向梨形保持
        self.assertGreater(r["laugh"]["tilt"], 0.3)
        self.assertEqual(r["idle"]["tilt"], 0)
        self.assertEqual(len(r["toes"]), 3)
        for needle in ["CLAY_PRESET = { roughness: 1.0",
                       "ball(MAT.green, 0.098, 0.098, 0.080)",
                       "ball(MAT.beak, 0.12, 0.028, 0.06)"]:
            self.assertIn(needle, HTML)

    def test_page_structure_and_feature_regression(self):
        # 新旧腹部对比开关 + 已有功能不丢失：单侧拉伸/点大笑/
        # 拖空白旋转/黏土开关/三分之四朝左初始视角
        for needle in ["btnOldBelly", "btnNewBelly", "function bellyPatchGeometry",
                       "bellyMat.vertexColors = true",
                       "smoothLathe(PEAR_PROFILE, 160)",
                       "applyStretch", "stretch.tx",
                       "laughStart = performance.now()", "yaw = down.yaw",
                       "btnClay", "let yaw = -0.68"]:
            self.assertIn(needle, HTML)


if __name__ == "__main__":
    unittest.main(verbosity=2)
