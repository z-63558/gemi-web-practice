"""第 42 版测试：第6张圣诞背景内嵌 + 第41版滑杆/无字体回归。

跑法：python3 test_naiwa_lesson_42.py（需 node）
子俊张 2026-12-20 16:47 选第6张圣诞背景（浅蓝底圣诞老人/
小鹿/雪人贴图）换到模型背景，紧接着第41版做；模型、左侧
竖排滑杆、无字体全保留，背景图内嵌单文件零外网依赖。
"""
import json
import pathlib
import re
import subprocess
import unittest

HERE = pathlib.Path(__file__).parent
HTML = (HERE / "naiwa-lesson-42.html").read_text(encoding="utf-8")
SINGLE = (HERE / "naiwa-3d-42.html").read_text(encoding="utf-8")
PREV = (HERE.parent / "lesson-20261220-naiwa-lesson-41"
        / "naiwa-lesson-41.html").read_text(encoding="utf-8")
PURE = HTML.split("<script>")[1].split("</script>")[0]


def run_js(expr):
    out = subprocess.run(
        ["node"], input=PURE + f"\nconsole.log(JSON.stringify({expr}))",
        capture_output=True, text=True, timeout=30)
    assert out.returncode == 0, out.stderr
    return json.loads(out.stdout)


class TestXmas42(unittest.TestCase):
    def test_default_feel_same_as_40(self):
        # 默认150/6.5=第40课松手参数，松手过冲与第40版逐字一致
        m = run_js("spring41Metrics()")
        drag = run_js("drag29Metrics()")
        self.assertEqual(m["kDefault"], m["kFree40"])
        self.assertEqual(m["dDefault"], m["dFree40"])
        self.assertAlmostEqual(m["defaultPeak"], drag["releaseNew"],
                               delta=1e-12)

    def test_sliders_do_what_they_say(self):
        # 硬度大弹回快（首次过零早）；阻尼小抖得凶（过冲大），
        # 阻尼大几乎不过冲
        m = run_js("spring41Metrics()")
        self.assertLess(m["stiffFirstZero"], m["softFirstZero"] / 2)
        self.assertLess(m["lowDampPeak"], m["midDampPeak"] - 0.1)
        self.assertGreater(m["highDampPeak"], -0.01)

    def test_extremes_stable_and_settle(self):
        # 四个极端组合（最软/最硬 x 最小/最大阻尼）不爆、停稳
        m = run_js("spring41Metrics()")
        self.assertLessEqual(m["cornerMaxAbs"], 0.4)
        self.assertLess(m["cornerEndAbs"], 0.001)
        self.assertEqual(m["clamped"], {"k": 300, "d": 1})

    def test_no_visible_text_on_page(self):
        # 字体全去掉：无标题/说明/按钮，body 里没有任何可见文字
        self.assertIn("<title></title>", HTML)
        self.assertNotIn("<h1", HTML)
        self.assertNotIn("<button", HTML)
        self.assertNotIn("<p>", HTML)
        body = HTML.split("<body>")[1].split("<script>")[0]
        self.assertEqual(re.sub(r"<[^>]+>", "", body).strip(), "")
        # 按钮绑定残留会报错整页空白，必须删干净
        self.assertNotIn("getElementById('btn", HTML)

    def test_vertical_sliders_on_left(self):
        # 两根滑杆：原弹簧小球范围，竖排（rotate -90）在左侧栏，
        # 栏在舞台之前、固定定位靠左；默认值为第40课手感
        self.assertIn('id="stiffness41" type="range" min="20" '
                      'max="300" step="1" value="150"', HTML)
        self.assertIn('id="damping41" type="range" min="1" '
                      'max="40" step="0.1" value="6.5"', HTML)
        self.assertIn("rotate(-90deg)", HTML)
        self.assertIn("#rail{position:fixed", HTML)
        self.assertLess(HTML.index('id="rail"'), HTML.index('id="stage"'))
        # 滑杆接线：input 事件更新松手弹簧
        self.assertIn("getElementById('stiffness41')"
                      ".addEventListener('input'", HTML)
        self.assertIn("getElementById('damping41')"
                      ".addEventListener('input'", HTML)
        self.assertIn("drag29On, spring41)", HTML)

    def test_model_unchanged_from_40(self):
        # 模型几何/眼睛/颜色参数与第40课逐字相同
        for key in ("const SECTIONS40", "const FACE40 =",
                    "const FACE40_RIM", "eyeR: 0.104",
                    "const PALETTE", "loftGeometry", "sweepGeometry"):
            self.assertIn(key, HTML)
            self.assertIn(key, PREV)
        eye = run_js("eye40Metrics()")
        self.assertEqual(eye["exposedDisc40"], 1.0)
        self.assertEqual(eye["exposedGreen40"], 1.0)
        self.assertTrue(eye["sectionsSameAs39"])

    def test_three_interactions_regression(self):
        # 单侧拉伸反边不动、松手抖回、大笑姿势都在
        drag = run_js("drag29Metrics()")
        self.assertLess(abs(drag["oppEdgeNew"]), 0.001)
        self.assertLess(drag["releaseNew"], -0.1)
        laugh = run_js("[laughPose(0), laughPose(0.5)]")
        self.assertEqual(laugh[0]["tilt"], 0)
        self.assertGreater(laugh[1]["tilt"], 0.3)
        self.assertGreater(laugh[1]["mouth"], 0.9)
        # 拖空白旋转/点大笑的事件绑定还在
        self.assertIn("yaw = down.yaw + dx * 0.008", HTML)
        self.assertIn("laughStart = performance.now()", HTML)

    def test_xmas_background_embedded(self):
        # 圣诞背景内嵌 data URI 平铺，渲染器透明露出背景，
        # 旧纯色场景背景去掉；单文件同样内嵌
        for page in (HTML, SINGLE):
            self.assertIn("background-image:url(data:image/jpeg;base64,", page)
            self.assertIn("background-size:460px 460px", page)
            self.assertIn("alpha: true", page)
            self.assertIn("scene.background = null", page)
            self.assertNotIn("scene.background = new THREE.Color(0xe6e4df)", page)
        # 内嵌图体积克制（压过，微信打开不卡）
        import base64 as b64mod
        data = HTML.split("base64,")[1].split(")")[0]
        self.assertLess(len(b64mod.b64decode(data)), 300_000)
        self.assertGreater(len(b64mod.b64decode(data)), 50_000)

    def test_single_file_no_external_deps(self):
        self.assertNotIn("importmap", SINGLE)
        self.assertNotIn("./three.module.js", SINGLE)
        self.assertIsNone(re.search(r'src="https?://', SINGLE))
        self.assertIn('id="stiffness41"', SINGLE)
        self.assertIn('id="damping41"', SINGLE)
        body = SINGLE.split("<body>")[1].split("<script>")[0]
        self.assertEqual(re.sub(r"<[^>]+>", "", body).strip(), "")


if __name__ == "__main__":
    unittest.main(verbosity=2)
