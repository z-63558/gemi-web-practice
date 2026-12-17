"""第 18 课测试：整体比例分段拉伸，抽纯函数用 node 真跑。

跑法：python3 test_naiwa_lesson_18.py（需 node）
"""
import json
import pathlib
import subprocess
import unittest

HTML = pathlib.Path(__file__).with_name("naiwa-lesson-18.html").read_text(encoding="utf-8")
PURE = HTML.split("<script>")[1].split("</script>")[0]


def run_js(expr):
    out = subprocess.run(
        ["node", "-e", PURE + f"\nconsole.log(JSON.stringify({expr}))"],
        capture_output=True, text=True, timeout=30)
    assert out.returncode == 0, out.stderr
    return json.loads(out.stdout)


class TestProportion(unittest.TestCase):
    def test_hw_ratio_close_to_reference(self):
        # 高宽比 1.53 -> 约 1.97，接近参考图 2.00，不再矮胖
        m = run_js("prop18Metrics()")
        self.assertGreater(m["hwRatio"], 1.85)
        self.assertLess(m["hwRatio"], 2.05)
        self.assertGreater(m["hwRatio"], m["hwOld"] + 0.35)
        self.assertGreater(m["height"], 3.55)

    def test_legs_longer_head_untouched(self):
        # 腿可见长度变长；头顶几乎不动、眼睛只挪一点（不拉变形）
        m = run_js("prop18Metrics()")
        self.assertGreater(m["legVisible"], m["legVisibleOld"] + 0.05)
        self.assertLess(m["headShift"], 0.03)
        self.assertLess(m["eyeShift"], 0.05)
        self.assertGreater(m["headXFactor"], 0.97)   # 头不收窄
        self.assertLess(m["bellyXFactor"], 0.95)     # 身体略收窄

    def test_stretch_smooth_no_fold(self):
        # 拉伸曲线斜率处处为正且接近 1：不翻折、无折角台阶
        m = run_js("prop18Metrics()")
        self.assertGreater(m["minSlope"], 0.9)
        self.assertLess(m["minSlope"], 1.2)

    def test_camera_refit_new_size(self):
        # 相机按新身高构图：注视点对准新中心、占高不裁边
        v = run_js("viewMetrics()")
        self.assertLess(v["targetOff"], 0.06)
        self.assertLessEqual(v["portraitHeightFill"], 0.76)
        self.assertLessEqual(v["portraitWidthFill"], 0.86)
        self.assertGreater(v["yawDeg"], 48)  # 朝左三分之四保留

    def test_regression_parts_untouched(self):
        # 腹部贴面/双臂环抱/腿脚/面部/材质/大笑底座数据不动
        self.assertLess(run_js("bellyMetrics()")["maxGap"], 0.04)
        self.assertGreater(run_js("armMetrics()")["wrapInward"], 0.2)
        self.assertLess(run_js("legFootMetrics()")["taperRatio"], 0.55)
        self.assertGreater(run_js("faceMetrics()")["eyeR"], 0.12)
        self.assertLess(run_js("materialMetrics()")["bumpScale"], 0.03)
        self.assertGreater(run_js("laughPose(0.4)")["tilt"], 0.2)

    def test_page_interactions_and_winding(self):
        for token in ["btnOldProp", "btnNewProp", "applyProp18",
                      "prop18Point", "prop18Y(FOOT.bottomY)",
                      "stretchGroup.position.x",
                      "laughStart = performance.now()",
                      "cameraPose17", "fitDistance17",
                      "from './three.module.js'"]:
            self.assertIn(token, HTML)
        self.assertNotIn("importmap", HTML)
        # loft/sweep/leg/beak 绕序朝外（写反变空心，不许再犯）
        self.assertEqual(
            HTML.count("idx.push(a, a + 1, b, b, a + 1, b + 1)"), 4)


if __name__ == "__main__":
    unittest.main(verbosity=2)
