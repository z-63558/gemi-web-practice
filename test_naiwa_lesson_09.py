"""第 9 课测试：纵向椭圆梨形轮廓，抽纯函数用 node 真跑。

跑法：python3 test_naiwa_lesson_09.py（需 node）
"""
import json
import pathlib
import subprocess
import unittest

HTML = pathlib.Path(__file__).with_name("naiwa-lesson-09.html").read_text(encoding="utf-8")
PURE = HTML.split("<script>")[1].split("</script>")[0]


def run_js(expr):
    out = subprocess.run(
        ["node", "-e", PURE + f"\nconsole.log(JSON.stringify({expr}))"],
        capture_output=True, text=True, timeout=30)
    assert out.returncode == 0, out.stderr
    return json.loads(out.stdout)


class TestLongitudinalPear(unittest.TestCase):
    def test_new_profile_is_longitudinal_not_spherical(self):
        # 第三轮：纵向椭圆梨形。高/宽从旧 0.90 提到约 1.22，
        # 最宽点在全高约 32%（下半渐宽），上部 3/4 高处半径
        # 只有最宽约 0.71（上半收窄），下部 1/4 高处接近最宽。
        r = run_js("({n:profileMetrics(PEAR_PROFILE),o:profileMetrics(OLD_PROFILE)})")
        self.assertLess(r["o"]["ratio"], 0.95)          # 旧的确实偏球
        self.assertGreater(r["n"]["ratio"], 1.15)       # 新的纵向
        self.assertLess(r["n"]["ratio"], 1.35)          # 但不拉成细长条
        self.assertLess(r["n"]["widestFrac"], 0.40)     # 最宽在下半
        self.assertLess(r["n"]["upperFrac"], 0.75)      # 上窄
        self.assertGreater(r["n"]["lowerFrac"], 0.95)   # 下宽饱满
        self.assertTrue(r["n"]["monoAboveWidest"])      # 无脖子
        # 不是单纯放大：高度变大、最宽反而收小
        self.assertGreater(r["n"]["height"], r["o"]["height"])
        self.assertLess(r["n"]["maxR"], r["o"]["maxR"])

    def test_subdivision_and_normals_still_smooth(self):
        # 沿用第 8 课细分+解析法线：细分后转角小、头顶法线向上
        r = run_js("({turn:maxTurnAngleDeg(PEAR_PROFILE),"
                   "top:profileNormal(1.36),nearTop:profileNormal(1.28),"
                   "bottom:profileNormal(-1.22)})")
        self.assertLess(r["turn"], 2.5)
        self.assertEqual(r["top"], [0, 1])
        self.assertEqual(r["bottom"], [0, -1])
        self.assertGreater(r["nearTop"][1], 0.85)

    def test_parts_sit_on_new_surface(self):
        # 眼睛/腹部只挪位置贴新表面，设计不变
        r = run_js("({eyeZ:surfaceZ(0.90,0.24),bellyZ:surfaceZ(-0.42,0),"
                   "laugh:laughPose(0.4),idle:laughPose(0),toes:toeOffsets()})")
        self.assertGreater(r["eyeZ"], 0.4)
        self.assertGreater(r["bellyZ"], 0.85)
        self.assertGreater(r["laugh"]["tilt"], 0.3)
        self.assertEqual(r["idle"]["tilt"], 0)
        self.assertEqual(len(r["toes"]), 3)

    def test_material_and_eyes_untouched_this_lesson(self):
        # 第三轮优先级：先三结构，不改材质、不改眼睛设计
        for needle in ["CLAY_PRESET = { roughness: 1.0",
                       "ball(MAT.green, 0.098, 0.098, 0.080)",
                       "ball(MAT.beak, 0.12, 0.028, 0.06)"]:
            self.assertIn(needle, HTML)

    def test_page_structure_and_feature_regression(self):
        # 新旧轮廓对比开关 + 已有功能不丢失：单侧拉伸/点大笑/
        # 拖空白旋转/黏土开关/三分之四朝左初始视角
        for needle in ["btnOld", "btnNew", "function profileMetrics(profile)",
                       "smoothLathe(PEAR_PROFILE, 160)", "smoothLathe(OLD_PROFILE, 160)",
                       "applyStretch", "stretch.tx",
                       "laughStart = performance.now()", "yaw = down.yaw",
                       "btnClay", "let yaw = -0.68"]:
            self.assertIn(needle, HTML)


if __name__ == "__main__":
    unittest.main(verbosity=2)
