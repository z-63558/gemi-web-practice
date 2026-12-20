"""第 44 版测试：模型变大10%往右一点 + 文字黑色 + 调节杆白色。

跑法：python3 test_naiwa_lesson_44.py（需 node）
子俊张 2026-12-20 23:43 反馈第43版：模型再变大10%
（相对第43版）并往右一点；硬度/阻尼文字改黑色；
调节杆改白色。其他不动。
"""
import json
import pathlib
import re
import subprocess
import unittest

HERE = pathlib.Path(__file__).parent
HTML = (HERE / "naiwa-lesson-44.html").read_text(encoding="utf-8")
SINGLE = (HERE / "naiwa-3d-44.html").read_text(encoding="utf-8")
PREV = (HERE.parent / "lesson-20261220-naiwa-lesson-43"
        / "naiwa-lesson-43.html").read_text(encoding="utf-8")
PURE = HTML.split("<script>")[1].split("</script>")[0]


def run_js(expr):
    out = subprocess.run(
        ["node"], input=PURE + f"\nconsole.log(JSON.stringify({expr}))",
        capture_output=True, text=True, timeout=30)
    assert out.returncode == 0, out.stderr
    return json.loads(out.stdout)


class Test44(unittest.TestCase):
    def test_model_10pct_bigger_and_right(self):
        # 相对第43版正好大10%（0.65*1.10=0.715），脚底高度
        # 不变，上方仍留 >30% 写字空间；中心右移到画面宽56%
        m = run_js("frame44Metrics()")
        self.assertAlmostEqual(m["scale"], 0.715, delta=1e-9)
        self.assertEqual(m["rightFrac"], 0.06)
        for view in (m["portrait"], m["desktop"]):
            self.assertAlmostEqual(view["sizeRatioVs43"], 1.10, delta=1e-9)
            self.assertAlmostEqual(view["bottomMargin44"],
                                   view["bottomMargin43"], delta=1e-9)
            self.assertGreater(view["topMargin"], 0.30)
            self.assertAlmostEqual(view["centerXFrac"], 0.56, delta=1e-9)
            self.assertAlmostEqual(view["shiftFrac"], 0.06, delta=1e-9)
        # 渲染循环真用新构图（距离/注视点/右移偏移），
        # 拖拽换算同步新大小比例
        self.assertIn("frame44Now.dist", HTML)
        self.assertIn("frame44Now.targetY", HTML)
        self.assertIn("frame44Now.offset", HTML)
        self.assertIn("zoom17 / VIEW44.scale", HTML)
        self.assertNotIn("frame43Now", HTML)

    def test_black_labels_white_track_blue_thumb(self):
        # 硬度/阻尼文字黑色，旧深蓝灰没了；文字位置不变
        self.assertIn(".lab{font-size:14px;font-weight:700;"
                      "color:#000000;", HTML)
        self.assertNotIn("color:#2e4a73", HTML)
        self.assertIn('<div class="lab">硬度</div>', HTML)
        self.assertIn('<div class="lab">阻尼</div>', HTML)
        # 调节杆白色：webkit + moz 两套轨道都白，旧棕轨道没了
        self.assertEqual(HTML.count("background:#ffffff"), 2)
        self.assertIn("::-webkit-slider-runnable-track{height:6px;"
                      "border-radius:3px;\n    background:#ffffff}", HTML)
        self.assertIn("::-moz-range-track{height:6px;border-radius:3px;\n"
                      "    background:#ffffff}", HTML)
        self.assertNotIn("rgba(138,122,92,.35)", HTML)
        # 圆圈保持蓝色，滑杆长度保持第43版
        self.assertEqual(
            HTML.count("background:#2478e0;border:2px solid #155aab"), 2)
        self.assertIn("height:min(26dvh,220px)", HTML)
        self.assertIn("width:min(26dvh,220px)", HTML)
        # 页面可见文字仍只有硬度/阻尼
        body = HTML.split("<body>")[1].split("<script>")[0]
        self.assertEqual(re.sub(r"\s+", "", re.sub(r"<[^>]+>", "", body)),
                         "硬度阻尼")

    def test_sliders_still_work_same_defaults(self):
        self.assertIn('id="stiffness41" type="range" min="20" '
                      'max="300" step="1" value="150"', HTML)
        self.assertIn('id="damping41" type="range" min="1" '
                      'max="40" step="0.1" value="6.5"', HTML)
        m = run_js("spring41Metrics()")
        drag = run_js("drag29Metrics()")
        self.assertEqual(m["kDefault"], m["kFree40"])
        self.assertEqual(m["dDefault"], m["dFree40"])
        self.assertAlmostEqual(m["defaultPeak"], drag["releaseNew"],
                               delta=1e-12)
        self.assertLessEqual(m["cornerMaxAbs"], 0.4)

    def test_model_and_background_unchanged(self):
        # 模型几何/眼睛/颜色与第43版逐字相同，圣诞背景平铺保留
        for key in ("const SECTIONS40", "const FACE40 =",
                    "const FACE40_RIM", "eyeR: 0.104",
                    "const PALETTE", "loftGeometry", "sweepGeometry",
                    "background-size:460px 460px", "alpha: true",
                    "scene.background = null"):
            self.assertIn(key, HTML)
            self.assertIn(key, PREV)
        eye = run_js("eye40Metrics()")
        self.assertEqual(eye["exposedDisc40"], 1.0)
        self.assertEqual(eye["exposedGreen40"], 1.0)

    def test_three_interactions_regression(self):
        # 单侧拉伸反边不动、松手抖回、大笑、拖空白旋转都在
        drag = run_js("drag29Metrics()")
        self.assertLess(abs(drag["oppEdgeNew"]), 0.001)
        self.assertLess(drag["releaseNew"], -0.1)
        laugh = run_js("[laughPose(0), laughPose(0.5)]")
        self.assertEqual(laugh[0]["tilt"], 0)
        self.assertGreater(laugh[1]["tilt"], 0.3)
        self.assertGreater(laugh[1]["mouth"], 0.9)
        self.assertIn("yaw = down.yaw + dx * 0.008", HTML)
        self.assertIn("laughStart = performance.now()", HTML)

    def test_single_file_no_external_deps(self):
        self.assertNotIn("importmap", SINGLE)
        self.assertNotIn("./three.module.js", SINGLE)
        self.assertIsNone(re.search(r'src="https?://', SINGLE))
        self.assertIn("background-image:url(data:image/jpeg;base64,",
                      SINGLE)
        self.assertIn("color:#000000", SINGLE)
        self.assertEqual(SINGLE.count("background:#ffffff"), 2)
        self.assertIn("background:#2478e0", SINGLE)
        body = SINGLE.split("<body>")[1].split("<script>")[0]
        self.assertEqual(re.sub(r"\s+", "", re.sub(r"<[^>]+>", "", body)),
                         "硬度阻尼")


if __name__ == "__main__":
    unittest.main(verbosity=2)
