"""第 8 课测试：抽页面纯函数用 node 真跑，验证细分平滑真功夫。

跑法：python3 test_naiwa_3d_08.py（需 node）
"""
import json
import pathlib
import subprocess
import unittest

HTML = pathlib.Path(__file__).with_name("naiwa-3d-08.html").read_text(encoding="utf-8")
PURE = HTML.split("<script>")[1].split("</script>")[0]


def run_js(expr):
    out = subprocess.run(
        ["node", "-e", PURE + f"\nconsole.log(JSON.stringify({expr}))"],
        capture_output=True, text=True, timeout=30)
    assert out.returncode == 0, out.stderr
    return json.loads(out.stdout)


class TestSubdivision(unittest.TestCase):
    def test_chaikin_cuts_corners_each_iteration(self):
        # 笼子最大转角约 29°（硬折角），每细分一次约减半，4 次后 <2.5°
        r = run_js("""[0,1,2,3,4].map(i=>maxTurnAngleDeg(chaikinSubdivide(PEAR_CAGE,i)))""")
        self.assertGreater(r[0], 20)
        for a, b in zip(r, r[1:]):
            self.assertLess(b, a * 0.65)
        self.assertLess(r[4], 2.5)

    def test_subdivided_profile_keeps_pear_shape(self):
        # 细分不能把矮胖梨形切没：最宽在中下、高/宽<0.95、无脖子
        r = run_js("""(()=>{const p=PEAR_PROFILE;
          const widest=p.reduce((a,q)=>q[1]>a[1]?q:a);
          let mono=true; for(let i=1;i<p.length;i++)
            if(p[i][0]>widest[0]&&p[i][1]>p[i-1][1]+1e-9) mono=false;
          return {n:p.length,maxR:widest[1],yMax:widest[0],
                  h:p.at(-1)[0]-p[0][0],mono,
                  rTop:p.at(-1)[1],rBottom:p[0][1]};})()""")
        self.assertEqual(r["n"], 192)
        self.assertGreater(r["maxR"], 1.15)
        self.assertLess(r["yMax"], 0)               # 最宽在中下部
        self.assertLess(r["h"] / (2 * r["maxR"]), 0.95)  # 矮胖
        self.assertTrue(r["mono"])                  # 过最宽一路变小，无脖子
        self.assertEqual(r["rTop"], 0)              # 极点收口
        self.assertEqual(r["rBottom"], 0)

    def test_analytic_normals_no_pole_spike(self):
        # 头顶法线纯向上、近头顶以竖直为主、腰部以径向为主、法线连续
        r = run_js("""({top:profileNormal(1.13),nearTop:profileNormal(1.05),
          equator:profileNormal(-0.3),bottom:profileNormal(-1.04)})""")
        self.assertEqual(r["top"], [0, 1])
        self.assertEqual(r["bottom"], [0, -1])
        self.assertGreater(r["nearTop"][1], 0.85)   # 穹顶光照平滑，非尖峰
        self.assertGreater(r["equator"][0], 0.95)
        # 相邻高度法线方向变化小（无明暗折线）
        jumps = run_js("""(()=>{let m=0,prev=profileNormal(-1.0);
          for(let y=-0.98;y<=1.1;y+=0.02){const n=profileNormal(y);
            m=Math.max(m,Math.hypot(n[0]-prev[0],n[1]-prev[1]));prev=n;}
          return m;})()""")
        self.assertLess(jumps, 0.12)

    def test_surface_and_laugh_still_work(self):
        r = run_js("""({z:surfaceZ(0.76,0.26),r:pearRadius(0.76),
          laugh:laughPose(0.4),idle:laughPose(0),toes:toeOffsets()})""")
        self.assertGreater(r["z"], 0.5)
        self.assertGreater(r["laugh"]["tilt"], 0.3)
        self.assertEqual(r["idle"]["tilt"], 0)
        self.assertEqual(len(r["toes"]), 3)

    def test_page_structure_and_feature_regression(self):
        # 细分对比开关 + 已有功能不丢失：单侧拉伸/点大笑/拖空白旋转/
        # 黏土开关/三分之四朝左初始视角/解析法线写入
        for needle in ["btnCoarse", "btnSmooth", "chaikinSubdivide(PEAR_CAGE, 4)",
                       "smoothLathe(PEAR_PROFILE, 160)", "profileNormal(y)",
                       "flatShading", "applyStretch", "stretch.tx",
                       "laughStart = performance.now()", "yaw = down.yaw",
                       "btnClay", "let yaw = -0.68"]:
            self.assertIn(needle, HTML)


if __name__ == "__main__":
    unittest.main(verbosity=2)
