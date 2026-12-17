"""第 11 课测试：非对称侧面轮廓，抽纯函数用 node 真跑。

跑法：python3 test_naiwa_lesson_11.py（需 node）
"""
import json
import pathlib
import subprocess
import unittest

HTML = pathlib.Path(__file__).with_name("naiwa-lesson-11.html").read_text(encoding="utf-8")
PURE = HTML.split("<script>")[1].split("</script>")[0]


def run_js(expr):
    out = subprocess.run(
        ["node", "-e", PURE + f"\nconsole.log(JSON.stringify({expr}))"],
        capture_output=True, text=True, timeout=30)
    assert out.returncode == 0, out.stderr
    return json.loads(out.stdout)


class TestAsymmetricProfile(unittest.TestCase):
    def test_front_back_asymmetric(self):
        # 参考图：胸腹向前凸，前后不对称（旧车削前后必然一样）
        m = run_js("asymmetryMetrics()")
        self.assertGreater(m["frontBackDiff"], 0.15)
        self.assertGreater(m["bellyFront"], m["chestFront"])
        self.assertGreater(m["chestFront"], m["throatFront"])

    def test_throat_dip_and_face_forward(self):
        # 喉部下凹、脸比喉咙突出、头中心比臀部靠前
        m = run_js("asymmetryMetrics()")
        self.assertGreater(m["throatDip"], 0)
        self.assertGreater(m["faceFront"], m["throatFront"])
        self.assertGreater(m["headForward"], 0.08)

    def test_back_long_slope(self):
        # 背部从臀到头顶一路向前收的长斜坡，不回凸
        m = run_js("asymmetryMetrics()")
        self.assertTrue(m["backMono"])
        self.assertGreater(m["backSlope"], 0.5)

    def test_section_point_smooth_egg(self):
        # 截面：正前/正后/侧面位置正确，整圈光滑无跳变
        r = run_js("({f:sectionPoint(-0.36,0),b:sectionPoint(-0.36,Math.PI),"
                   "s:sectionPoint(-0.36,Math.PI/2)})")
        self.assertAlmostEqual(r["f"][2], 1.03, places=2)
        self.assertAlmostEqual(r["b"][2], -0.76, places=2)
        self.assertAlmostEqual(r["s"][0], 0.98, places=2)
        jump = run_js("""(()=>{let w=0,p=sectionPoint(0.2,0);
          for(let i=1;i<=360;i++){const q=sectionPoint(0.2,i/360*2*Math.PI);
          w=Math.max(w,Math.hypot(q[0]-p[0],q[2]-p[2]));p=q;}return w;})()""")
        self.assertLess(jump, 0.05)

    def test_belly_laugh_and_page_regression(self):
        # 腹部贴面方法保留（外凸仍小、边缘融合），大笑保留，
        # 页面功能：新旧身体对比、单侧拉伸、拖空白旋转、三分之四朝左
        m = run_js("bellyMetrics()")
        self.assertLess(m["maxGap"], 0.04)
        self.assertEqual(m["edgeBlend"], 0)
        laugh = run_js("laughPose(0.4)")
        self.assertGreater(laugh["tilt"], 0.2)
        for token in ["btnOldBody", "btnNewBody", "loftGeometry",
                      "stretchGroup.position.x", "yaw = -0.68",
                      "btnClay", "laughStart = performance.now()"]:
            self.assertIn(token, HTML)


if __name__ == "__main__":
    unittest.main(verbosity=2)
