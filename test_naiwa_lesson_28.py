"""第 28 课测试：身体黄色再沉一点，抽纯函数用 node 真跑。

跑法：python3 test_naiwa_lesson_28.py（需 node）
"""
import json
import pathlib
import subprocess
import unittest

HTML = pathlib.Path(__file__).with_name("naiwa-lesson-28.html").read_text(encoding="utf-8")
PURE = HTML.split("<script>")[1].split("</script>")[0]


def run_js(expr):
    out = subprocess.run(
        ["node", "-e", PURE + f"\nconsole.log(JSON.stringify({expr}))"],
        capture_output=True, text=True, timeout=30)
    assert out.returncode == 0, out.stderr
    return json.loads(out.stdout)


class TestBody28(unittest.TestCase):
    def test_deeper_same_hue(self):
        # 同一种黄、只是更沉：色相几乎不变，明度/亮度降约一成，
        # 饱和度略升，不往橙/棕偏（色相仍在 35~45 度金黄区）
        m = run_js("body28Metrics()")
        self.assertEqual(m["body"], 0xDFA83F)
        self.assertEqual(m["body27"], 0xEAB54D)
        self.assertLess(abs(m["hueNew"] - m["hueOld"]), 1.5)
        self.assertTrue(35 < m["hueNew"] < 45)
        self.assertLess(m["valNew"], m["valOld"] - 0.02)
        self.assertGreater(m["satNew"], m["satOld"] + 0.02)
        self.assertLess(m["lumNew"], m["lumOld"] * 0.92)   # 亮度降 >8%
        self.assertGreater(m["lumNew"], m["lumOld"] * 0.80)  # 不是大改

    def test_other_colors_unchanged(self):
        # 只改身体色：腹部浅米黄/喙/手脚深棕不动，腹与身仍低
        # 对比（腹部不跳出来），喙与新身体色仍接近同族
        m = run_js("body28Metrics()")
        self.assertEqual(m["belly"], 0xF0DBAB)
        self.assertEqual(m["beak"], 0xE6AC45)
        self.assertEqual(m["brown"], 0x6E5626)
        self.assertGreater(m["bellyContrastNew"], m["bellyContrastOld"])
        self.assertLess(m["bellyContrastNew"], 0.35)
        self.assertLess(m["beakLumDiff"], 0.06)
        # 哑光黏土材质参数不动
        self.assertAlmostEqual(m["roughness"], 0.92, delta=1e-9)
        self.assertLess(m["bumpScale"], 0.03)

    def test_gradient_ends_match_body(self):
        # 手臂上段/腿上部的金黄渐变端必须等于新身体色，
        # 不在大腿根/肩部留色差接缝；脚踝仍是深棕
        m = run_js("body28Metrics()")
        self.assertLess(m["armGoldErr"], 1e-9)
        self.assertLess(m["legGoldErr"], 1e-9)
        self.assertLess(max(m["legAnkle"]), 0.25)


class TestRegression28(unittest.TestCase):
    def test_other_parts_untouched(self):
        # 眼眶嘴线（第27课）/手指（第25课）/脚（第26课）/腹部/
        # 手臂环抱/大笑/相机回归，只改身体黄色
        face = run_js("face27Metrics()")
        self.assertGreater(face["newRingWidth"], 0.018)
        self.assertLess(face["newKink"], face["oldKink"] / 20)
        fin = run_js("finger25Metrics()")
        for f in fin["fingers"]:
            self.assertGreater(f["curl"], 8.0)
            self.assertGreater(f["worstClear"], 0.0)
        foot = run_js("foot26Metrics()")
        self.assertLessEqual(foot["neu"]["extrema"], 1)
        self.assertGreater(foot["neu"]["rollDrop"], 0.04)
        self.assertLess(run_js("bellyMetrics()")["maxGap"], 0.04)
        self.assertGreater(run_js("laughPose(0.4)")["tilt"], 0.2)
        self.assertGreater(run_js("viewMetrics()")["yawDeg"], 48)
        a = run_js("armMetrics()")
        self.assertTrue(a["shoulderInside"])
        self.assertGreater(a["wrapInward"], 0.15)
        head = run_js("head24Metrics()")
        self.assertTrue(head["lowerBodySame"])

    def test_page_interactions_and_winding(self):
        for token in ["btnBody27", "btnBody28", "applyBody28",
                      "BODY27", "BODY28", "body28Metrics",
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
        self.assertNotIn("const LEG_GOLD", HTML)  # 腿金黄不再写死旧色
        self.assertEqual(
            HTML.count("idx.push(a, a + 1, b, b, a + 1, b + 1)"), 4)


if __name__ == "__main__":
    unittest.main(verbosity=2)
