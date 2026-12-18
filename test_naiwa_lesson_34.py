"""第 34 课测试：顶高再低约两指宽、头顶与后脑/额头连接缓和。

跑法：python3 test_naiwa_lesson_34.py（需 node）
子俊张 2026-12-18 08:18 反馈：顶高再低一点约两指宽；
头顶与后脑勺、额头的连接处再优化缓和一点。只改这两处，
其他不用变，基于第33课。
"""
import json
import pathlib
import subprocess
import sys
import unittest

HERE = pathlib.Path(__file__).parent
HTML = (HERE / "naiwa-lesson-34.html").read_text(encoding="utf-8")
PURE = HTML.split("<script>")[1].split("</script>")[0]
sys.path.insert(0, str(HERE))
import naiwa_blender as nb  # noqa: E402


def run_js(expr):
    out = subprocess.run(
        ["node", "-e", PURE + f"\nconsole.log(JSON.stringify({expr}))"],
        capture_output=True, text=True, timeout=30)
    assert out.returncode == 0, out.stderr
    return json.loads(out.stdout)


class TestHead34(unittest.TestCase):
    def test_top_lower_by_two_fingers(self):
        # 顶高 1.450 -> 1.380，再低 0.07（约两指宽的可见量，
        # 明显大于第33课只压的 0.015）；半宽单调收细不鼓包
        m = run_js("head34Metrics()")
        self.assertTrue(m["lowerSame"])   # y<=1.06 逐字不动
        self.assertTrue(m["crownMono"])
        self.assertAlmostEqual(m["top33"], 1.45, delta=0.001)
        self.assertAlmostEqual(m["top34"], 1.38, delta=0.001)
        self.assertGreaterEqual(m["top33"] - m["top34"], 0.06)
        self.assertLessEqual(m["top33"] - m["top34"], 0.09)

    def test_crown_connections_smoother(self):
        # 额头/后脑/侧面三条轮廓的最大转角都比第33课小：
        # 头顶与额头、后脑勺的连接更缓和，没有折角
        m = run_js("head34Metrics()")
        self.assertLess(m["turnRx34"], m["turnRx33"])
        self.assertLess(m["turnFront34"], m["turnFront33"])
        self.assertLess(m["turnBack34"], m["turnBack33"])
        self.assertLess(m["turnRx34"], 9.5)
        self.assertLess(m["turnFront34"], 8.5)
        self.assertLess(m["turnBack34"], 8.5)

    def test_face_eyes_unchanged(self):
        # 只改头顶：眼睛大小位置、眼处表面、头宽不变
        m = run_js("head34Metrics()")
        self.assertEqual(m["eyeX"], 0.255)
        self.assertEqual(m["eyeY"], 0.99)
        self.assertEqual(m["eyeR"], 0.128)
        self.assertAlmostEqual(m["eyeSurfaceZ34"], m["eyeSurfaceZ33"],
                               delta=0.001)
        self.assertAlmostEqual(m["headWidth34"], 0.844, delta=0.01)

    def test_blender_script_synced(self):
        m = nb.metrics()
        self.assertEqual(m["parts"], 27)
        self.assertTrue(m["all_outward"])
        self.assertAlmostEqual(m["body_height"], 2.66, delta=0.01)
        js = run_js("blender31Metrics()")
        self.assertAlmostEqual(m["body_height"], js["bodyHeight"], delta=0.01)
        self.assertAlmostEqual(m["body_width"], js["bodyWidth"], delta=0.02)
        embedded = HTML.split('id="blender31src">\n')[1].split("</script>")[0]
        real = (HERE / "naiwa_blender.py").read_text(encoding="utf-8")
        self.assertEqual(embedded, real)
        self.assertEqual(nb.SECTIONS[-1][0], 1.38)


class TestRegression34(unittest.TestCase):
    def test_other_parts_untouched(self):
        self.assertEqual(run_js("shader30Metrics()")["edge"], 0.18)
        self.assertLess(run_js("drag29Metrics()")["jumpNew"], 0.001)
        self.assertEqual(run_js("blender31Metrics()")["body"], 0xDFA83F)
        self.assertGreater(run_js("face27Metrics()")["newRingWidth"], 0.018)
        for f in run_js("finger25Metrics()")["fingers"]:
            self.assertGreater(f["curl"], 8.0)
        self.assertLessEqual(run_js("foot26Metrics()")["neu"]["extrema"], 1)
        self.assertLess(run_js("bellyMetrics()")["maxGap"], 0.04)
        self.assertGreater(run_js("laughPose(0.4)")["tilt"], 0.2)
        self.assertGreater(run_js("viewMetrics()")["yawDeg"], 48)
        self.assertTrue(run_js("armMetrics()")["shoulderInside"])
        self.assertTrue(run_js("head33Metrics()")["lowerSame"])
        self.assertTrue(run_js("head33Metrics()")["faceSame"])

    def test_page_interactions_and_winding(self):
        for token in ["btnHead33v", "btnHead34", "applyHead34",
                      "head34Metrics", "SECTIONS34", "body33",
                      "btnHead32v", "btnHead33", "applyHead33",
                      "btnHead31", "btnHead32", "applyHead32",
                      "btnBlender31", "btnShader30", "fresnel30",
                      "btnDrag29", "dragTarget29",
                      "btnBody28", "applyBody28",
                      "btnFace27", "applyFace27",
                      "btnFoot26", "applyFoot26",
                      "btnFinger25", "applyFinger25",
                      "btnHead23", "btnHead24", "applyHead24",
                      "btnArm22", "applyArm22",
                      "btnFoot20", "applyFoot20",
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
