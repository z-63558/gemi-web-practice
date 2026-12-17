"""第 17 课测试：相机视角与构图，抽纯函数用 node 真跑。

跑法：python3 test_naiwa_lesson_17.py（需 node）
"""
import json
import pathlib
import subprocess
import unittest

HTML = pathlib.Path(__file__).with_name("naiwa-lesson-17.html").read_text(encoding="utf-8")
PURE = HTML.split("<script>")[1].split("</script>")[0]


def run_js(expr):
    out = subprocess.run(
        ["node", "-e", PURE + f"\nconsole.log(JSON.stringify({expr}))"],
        capture_output=True, text=True, timeout=30)
    assert out.returncode == 0, out.stderr
    return json.loads(out.stdout)


class TestView(unittest.TestCase):
    def test_initial_angle_closer_to_reference(self):
        # 初始约 53 度朝左（旧 39 度太正），微微俯视，不是正面
        m = run_js("viewMetrics()")
        self.assertGreater(m["yawDeg"], 48)
        self.assertLess(m["yawDeg"], 60)
        self.assertGreater(m["yawDeg"], m["yawDegOld"] + 10)
        self.assertGreater(m["pitchDeg"], 4)
        self.assertLess(m["pitchDeg"], 14)

    def test_camera_targets_model_center(self):
        # 注视点对准模型中心（旧偏了 0.29，构图上下失衡）
        m = run_js("viewMetrics()")
        self.assertLess(m["targetOff"], 0.06)
        self.assertGreater(m["targetOffOld"], 0.25)

    def test_framing_fits_both_screens(self):
        # 竖屏高占约七成接近参考图 0.692 且宽不裁边；横屏占得更满
        m = run_js("viewMetrics()")
        self.assertAlmostEqual(m["portraitHeightFill"], m["refHeightFrac"], delta=0.04)
        self.assertLessEqual(m["portraitWidthFill"], 0.86)
        self.assertGreater(m["desktopHeightFill"], m["oldHeightFill"] + 0.1)
        self.assertLess(m["desktopDist"], m["portraitDist"])

    def test_camera_pose_orbits(self):
        # 轨道相机：朝左时相机在模型右前方上方，距离正确
        pose = run_js("cameraPose17(VIEW17_NEW, 7)")
        x, y, z = pose["pos"]
        self.assertGreater(x, 4)          # 相机绕到侧前方
        self.assertGreater(z, 3)
        self.assertGreater(y, pose["target"][1])  # 微微俯视
        d = sum((a - b) ** 2 for a, b in zip(pose["pos"], pose["target"])) ** 0.5
        self.assertAlmostEqual(d, 7, places=5)

    def test_regression_geometry_material_untouched(self):
        # 只改相机：轮廓/腹部/手臂/腿脚/面部/材质/大笑全不动
        b = run_js("bellyMetrics()")
        self.assertLess(b["maxGap"], 0.04)
        arm = run_js("armMetrics()")
        self.assertGreater(arm["wrapInward"], 0.2)
        leg = run_js("legFootMetrics()")
        self.assertLess(leg["taperRatio"], 0.55)
        face = run_js("faceMetrics()")
        self.assertGreater(face["eyeR"], 0.12)
        mat = run_js("materialMetrics()")
        self.assertLess(mat["bumpScale"], 0.03)
        laugh = run_js("laughPose(0.4)")
        self.assertGreater(laugh["tilt"], 0.2)

    def test_page_interactions_and_winding(self):
        # 页面：新旧视角对比、轨道相机、单侧拉伸、拖空白旋转
        for token in ["btnOldView", "btnNewView", "applyView17",
                      "cameraPose17", "fitDistance17", "camera.lookAt",
                      "stretchGroup.position.x",
                      "laughStart = performance.now()",
                      "from './three.module.js'"]:
            self.assertIn(token, HTML)
        self.assertNotIn("importmap", HTML)
        self.assertNotIn("btnOldMat", HTML)  # 第 16 课对比开关已退役
        # loft/sweep/leg/beak 绕序朝外（写反变空心，不许再犯）
        self.assertEqual(
            HTML.count("idx.push(a, a + 1, b, b, a + 1, b + 1)"), 4)


if __name__ == "__main__":
    unittest.main(verbosity=2)
