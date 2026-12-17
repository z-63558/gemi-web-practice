"""第 30 课测试：着色器边缘透光，抽纯函数用 node 真跑。

跑法：python3 test_naiwa_lesson_30.py（需 node）
"""
import json
import pathlib
import subprocess
import unittest

HTML = pathlib.Path(__file__).with_name("naiwa-lesson-30.html").read_text(encoding="utf-8")
PURE = HTML.split("<script>")[1].split("</script>")[0]


def run_js(expr):
    out = subprocess.run(
        ["node", "-e", PURE + f"\nconsole.log(JSON.stringify({expr}))"],
        capture_output=True, text=True, timeout=30)
    assert out.returncode == 0, out.stderr
    return json.loads(out.stdout)


class TestShader30(unittest.TestCase):
    def test_center_untouched_edge_glows(self):
        # 正对相机完全不变、近正面几乎不变（正面颜色/黄色不被
        # 着色器改掉），越靠轮廓边透光越强且单调
        m = run_js("shader30Metrics()")
        self.assertEqual(m["center"], 0)
        self.assertLess(m["nearCenter"], 0.001)
        self.assertLess(m["mid"], 0.03)  # 半侧面也只透一点点
        self.assertAlmostEqual(m["edge"], 0.18, delta=1e-9)
        self.assertTrue(m["monotonic"])

    def test_restrained_and_tinted_by_base(self):
        # 边缘增亮克制：金黄边缘多约一成七亮度不冲爆；透光按
        # 底色走，深棕手脚边缘增亮绝对量远小于金黄，不泛黄光
        m = run_js("shader30Metrics()")
        ratio = m["goldEdgeAdd"] / m["goldLum"]
        self.assertTrue(0.10 < ratio < 0.22)
        self.assertLess(m["brownEdgeAdd"], m["goldEdgeAdd"] * 0.35)
        self.assertLess(m["brownAddRatio"], 0.06)

    def test_glsl_injected_into_clay_only(self):
        # 着色器注入黏土材质（onBeforeCompile + 菲涅尔公式 +
        # 共享 uniform 开关），眼睛 glossy 不注入；GLSL 公式与
        # 纯函数同参数
        for token in ["addRimShader30", "onBeforeCompile",
                      "uRim30On", "uRim30Strength", "uRim30Power",
                      "pow( 1.0 - rim30Ndotv, uRim30Power )",
                      "diffuseColor.rgb", "customProgramCacheKey",
                      "btnShader29", "btnShader30", "shader30Uniform"]:
            self.assertIn(token, HTML)
        # clay 工厂走注入，glossy 工厂不走
        self.assertIn("return addRimShader30(m)", HTML)
        glossy = HTML.split("const glossy =")[1].split(";")[0]
        self.assertNotIn("addRimShader30", glossy)


class TestRegression30(unittest.TestCase):
    def test_other_parts_untouched(self):
        # 只加着色器：拖拽（第29课）/身体黄色/眼眶嘴线/手指/
        # 脚/腹部/手臂环抱/大笑/相机/头形回归
        drag = run_js("drag29Metrics()")
        self.assertLess(drag["jumpNew"], 0.001)
        self.assertLess(drag["lagNew"], drag["lagOld"] * 0.75)
        self.assertEqual(run_js("shader30Metrics()")["body"], 0xDFA83F)
        face = run_js("face27Metrics()")
        self.assertGreater(face["newRingWidth"], 0.018)
        fin = run_js("finger25Metrics()")
        for f in fin["fingers"]:
            self.assertGreater(f["curl"], 8.0)
        foot = run_js("foot26Metrics()")
        self.assertLessEqual(foot["neu"]["extrema"], 1)
        self.assertLess(run_js("bellyMetrics()")["maxGap"], 0.04)
        self.assertGreater(run_js("laughPose(0.4)")["tilt"], 0.2)
        self.assertGreater(run_js("viewMetrics()")["yawDeg"], 48)
        a = run_js("armMetrics()")
        self.assertTrue(a["shoulderInside"])
        self.assertTrue(run_js("head24Metrics()")["lowerBodySame"])

    def test_page_interactions_and_winding(self):
        for token in ["btnShader29", "btnShader30", "fresnel30",
                      "rimAdd30", "shader30Metrics",
                      "btnDrag28", "btnDrag29", "dragTarget29",
                      "btnBody27", "btnBody28", "applyBody28",
                      "btnFace26", "btnFace27", "applyFace27",
                      "btnFoot25", "btnFoot26", "applyFoot26",
                      "btnFinger24", "btnFinger25", "applyFinger25",
                      "btnHead23", "btnHead24", "applyHead24",
                      "btnArm21", "btnArm22", "applyArm22",
                      "btnFoot19", "btnFoot20", "applyFoot20",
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
