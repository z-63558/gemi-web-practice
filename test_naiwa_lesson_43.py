"""第 43 版测试：模型缩小35%上方留白 + 滑杆缩短/文字/蓝色圆圈。

跑法：python3 test_naiwa_lesson_43.py（需 node）
子俊张 2026-12-20 17:00 反馈第42版：模型缩小35%左右
（上面留写字空间）；滑杆做短一点并配硬度/阻尼文字；
滑杆圆圈变蓝色。其他不动。
"""
import json
import pathlib
import re
import subprocess
import unittest

HERE = pathlib.Path(__file__).parent
HTML = (HERE / "naiwa-lesson-43.html").read_text(encoding="utf-8")
SINGLE = (HERE / "naiwa-3d-43.html").read_text(encoding="utf-8")
PREV = (HERE.parent / "lesson-20261220-naiwa-lesson-42"
        / "naiwa-lesson-42.html").read_text(encoding="utf-8")
PURE = HTML.split("<script>")[1].split("</script>")[0]


def run_js(expr):
    out = subprocess.run(
        ["node"], input=PURE + f"\nconsole.log(JSON.stringify({expr}))",
        capture_output=True, text=True, timeout=30)
    assert out.returncode == 0, out.stderr
    return json.loads(out.stdout)


class Test43(unittest.TestCase):
    def test_model_35pct_smaller_top_space(self):
        # 画面里正好是第42版的65%（缩小35%），脚底高度不变，
        # 多出来的空间全在上方：竖屏/横屏头顶上方留白都 >35%
        m = run_js("frame43Metrics()")
        self.assertEqual(m["scale"], 0.65)
        for view in (m["portrait"], m["desktop"]):
            self.assertAlmostEqual(view["sizeRatio"], 0.65, delta=1e-9)
            self.assertAlmostEqual(view["bottomMargin43"],
                                   view["bottomMargin42"], delta=1e-9)
            self.assertGreater(view["topMargin"], 0.35)
        # 渲染循环真用新构图，拖拽换算同步缩小比例
        self.assertIn("frame43Now.dist", HTML)
        self.assertIn("frame43Now.targetY", HTML)
        self.assertIn("zoom17 / VIEW43.scale", HTML)

    def test_sliders_shorter_with_labels_blue_thumb(self):
        # 滑杆 340px/42dvh -> 220px/26dvh（约短35%），旧尺寸没了
        self.assertIn("height:min(26dvh,220px)", HTML)
        self.assertIn("width:min(26dvh,220px)", HTML)
        self.assertNotIn("42dvh", HTML)
        self.assertNotIn("340px", HTML)
        # 硬度/阻尼文字在对应滑杆上方（硬度在前、阻尼在后）
        self.assertIn('<div class="lab">硬度</div>', HTML)
        self.assertIn('<div class="lab">阻尼</div>', HTML)
        self.assertLess(HTML.index("硬度</div>"), HTML.index("阻尼</div>"))
        self.assertLess(HTML.index("硬度</div>"),
                        HTML.index('id="stiffness41"'))
        self.assertLess(HTML.index("阻尼</div>"),
                        HTML.index('id="damping41"'))
        # 圆圈蓝色：webkit + moz 两套拇指都是蓝，旧黄圆圈没了
        self.assertEqual(
            HTML.count("background:#2478e0;border:2px solid #155aab"), 2)
        self.assertNotIn("background:#dfa83f;border:2px solid #8a7a5c",
                         HTML)
        # 页面可见文字只有硬度/阻尼（其余字体仍全去掉）
        self.assertIn("<title></title>", HTML)
        self.assertNotIn("<h1", HTML)
        self.assertNotIn("<button", HTML)
        body = HTML.split("<body>")[1].split("<script>")[0]
        self.assertEqual(re.sub(r"\s+", "", re.sub(r"<[^>]+>", "", body)),
                         "硬度阻尼")
        self.assertNotIn("getElementById('btn", HTML)

    def test_sliders_still_work_same_defaults(self):
        # 范围/默认值/接线不变，默认手感=第40版，极端组合稳定
        self.assertIn('id="stiffness41" type="range" min="20" '
                      'max="300" step="1" value="150"', HTML)
        self.assertIn('id="damping41" type="range" min="1" '
                      'max="40" step="0.1" value="6.5"', HTML)
        self.assertIn("rotate(-90deg)", HTML)
        self.assertIn("#rail{position:fixed", HTML)
        m = run_js("spring41Metrics()")
        drag = run_js("drag29Metrics()")
        self.assertEqual(m["kDefault"], m["kFree40"])
        self.assertEqual(m["dDefault"], m["dFree40"])
        self.assertAlmostEqual(m["defaultPeak"], drag["releaseNew"],
                               delta=1e-12)
        self.assertLess(m["stiffFirstZero"], m["softFirstZero"] / 2)
        self.assertLessEqual(m["cornerMaxAbs"], 0.4)
        self.assertLess(m["cornerEndAbs"], 0.001)

    def test_model_and_background_unchanged(self):
        # 模型几何/眼睛/颜色与第42版逐字相同，圣诞背景平铺保留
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
        self.assertTrue(eye["sectionsSameAs39"])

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
        self.assertIn('<div class="lab">硬度</div>', SINGLE)
        self.assertIn('<div class="lab">阻尼</div>', SINGLE)
        self.assertIn("background:#2478e0", SINGLE)
        body = SINGLE.split("<body>")[1].split("<script>")[0]
        self.assertEqual(re.sub(r"\s+", "", re.sub(r"<[^>]+>", "", body)),
                         "硬度阻尼")


if __name__ == "__main__":
    unittest.main(verbosity=2)
