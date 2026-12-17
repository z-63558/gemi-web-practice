"""第 19 课测试：回第17课比例 + 头再小一点往外伸，抽纯函数用 node 真跑。

跑法：python3 test_naiwa_lesson_19.py（需 node）
"""
import json
import pathlib
import subprocess
import unittest

HTML = pathlib.Path(__file__).with_name("naiwa-lesson-19.html").read_text(encoding="utf-8")
PURE = HTML.split("<script>")[1].split("</script>")[0]


def run_js(expr):
    out = subprocess.run(
        ["node", "-e", PURE + f"\nconsole.log(JSON.stringify({expr}))"],
        capture_output=True, text=True, timeout=30)
    assert out.returncode == 0, out.stderr
    return json.loads(out.stdout)


class TestHead19(unittest.TestCase):
    def test_body_back_to_lesson17_proportions(self):
        # 身体 y<=0.58 截面与第17课逐字相同；总高回到约3.25，
        # 不是第18课拉长后的 3.60；最宽仍是第17课的身体宽
        m = run_js("head19Metrics()")
        self.assertTrue(m["lowerBodySameAs17"])
        self.assertLess(m["height19"], 3.35)
        self.assertGreater(m["height19"], 3.15)
        self.assertAlmostEqual(m["maxWidth19"], 1.96, delta=0.02)
        self.assertNotIn("prop18Point", HTML)  # 第18课拉伸没有带进来

    def test_head_smaller(self):
        # 眼高处头宽收窄、头顶降低、眼距随小头略收近
        m = run_js("head19Metrics()")
        self.assertLess(m["headWidth19"], m["headWidth17"] - 0.04)
        self.assertLess(m["top19"], m["top17"])
        self.assertLess(m["eyeSpacing19"], m["eyeSpacing17"])

    def test_head_reaches_outward(self):
        # 头中心前移、脸面最前点比第17课更靠前（往外伸），
        # 喉部下凹保留，头身不脱节
        m = run_js("head19Metrics()")
        self.assertGreater(m["headCz19"], m["headCz17"] + 0.03)
        self.assertGreater(m["faceFront19"], m["faceFront17"] + 0.015)
        self.assertGreater(m["throatDip19"], 0.02)
        self.assertLess(m["turn19"], 20)  # 轮廓无折角/尖顶

    def test_camera_and_face_still_fit(self):
        # 相机仍朝左三分之四、注视点对准中心；眼睛还在脸上
        v = run_js("viewMetrics()")
        self.assertGreater(v["yawDeg"], 48)
        self.assertLess(v["targetOff"], 0.06)
        f = run_js("faceMetrics()")
        self.assertLess(f["eyeOuter"], f["headHalfW"])
        self.assertGreater(f["beakProtrude"], 0.08)

    def test_regression_parts_untouched(self):
        # 腹部贴面/双臂环抱/腿脚/材质/大笑底座数据不动
        self.assertLess(run_js("bellyMetrics()")["maxGap"], 0.04)
        self.assertGreater(run_js("armMetrics()")["wrapInward"], 0.2)
        self.assertLess(run_js("legFootMetrics()")["taperRatio"], 0.55)
        self.assertLess(run_js("materialMetrics()")["bumpScale"], 0.03)
        self.assertGreater(run_js("laughPose(0.4)")["tilt"], 0.2)

    def test_page_interactions_and_winding(self):
        for token in ["btnHead17", "btnHead19", "applyHead19",
                      "btnOldView", "btnNewView", "applyView17",
                      "stretchGroup.position.x",
                      "laughStart = performance.now()",
                      "from './three.module.js'"]:
            self.assertIn(token, HTML)
        self.assertNotIn("importmap", HTML)
        # loft/sweep/leg/beak 绕序朝外（写反变空心，不许再犯）
        self.assertEqual(
            HTML.count("idx.push(a, a + 1, b, b, a + 1, b + 1)"), 4)


if __name__ == "__main__":
    unittest.main(verbosity=2)
