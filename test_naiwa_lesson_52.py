"""第 52 版测试：24下惊喜（全部消失+惊喜背景+嘶吼版+音量杆）。

跑法：python3 test_naiwa_lesson_52.py（需 node）
子俊张 2026-12-22 15:40 教的惊喜。24下之前同第51版。
"""
import base64
import hashlib
import json
import pathlib
import re
import subprocess
import unittest

HERE = pathlib.Path(__file__).parent
HTML = (HERE / "naiwa-lesson-52.html").read_text(encoding="utf-8")
SINGLE = (HERE / "naiwa-3d-52.html").read_text(encoding="utf-8")
AUDIO = (HERE / "shihou.m4a").read_bytes()
BG = (HERE / "surprise-bg52.jpg").read_bytes()
GREEN = (HERE.parent / "naiwa-xmas-bg-green-chosen.jpg").read_bytes()
PURE = HTML.split("<script>")[1].split("</script>")[0]
B64 = re.compile(r"data:image/jpeg;base64,([A-Za-z0-9+/=]+)")
AB64 = re.compile(r"data:audio/mp4;base64,([A-Za-z0-9+/=]+)")


def run_js(expr):
    out = subprocess.run(
        ["node"], input=PURE + f"\nconsole.log(JSON.stringify({expr}))",
        capture_output=True, text=True, timeout=30)
    assert out.returncode == 0, out.stderr
    return json.loads(out.stdout)


class Test52(unittest.TestCase):
    def test_surprise_trigger_and_hiding(self):
        self.assertIn("if (clickCount47 === 24 && window.__surprise52)",
                      HTML)
        self.assertIn("if (clickCount47 === 23 && window.__prime52)",
                      HTML)
        self.assertIn("document.body.classList.add('surprise52')", HTML)
        # 全部消失，只留音乐区
        self.assertIn("body.surprise52 #rail,body.surprise52 #top46,",
                      HTML)
        self.assertIn("body.surprise52 #stage,body.surprise52 #fallback"
                      "{display:none}", HTML)
        self.assertIn('<div id="surprise52"></div>', HTML)
        self.assertIn("body.surprise52 #surprise52{display:block}", HTML)
        # 惊喜背景图内嵌（他发的图压缩版）+ 原圣诞背景还在
        imgs = [hashlib.sha256(base64.b64decode(x)).hexdigest()
                for x in B64.findall(HTML)]
        self.assertIn(hashlib.sha256(BG).hexdigest(), imgs)
        self.assertIn(hashlib.sha256(GREEN).hexdigest(), imgs)

    def test_shihou_embedded_and_controls_switch(self):
        found = AB64.findall(HTML)
        self.assertEqual(len(found), 1)
        self.assertEqual(
            hashlib.sha256(base64.b64decode(found[0])).hexdigest(),
            hashlib.sha256(AUDIO).hexdigest())
        self.assertIn("active = shihou;", HTML)
        self.assertIn("audio.pause();", HTML)  # 试听停掉
        self.assertIn("shihou.currentTime = 0", HTML)
        self.assertIn("gains.audio52", HTML)   # 音量杆管嘶吼
        self.assertNotIn("autoplay", HTML)

    def test_before_24_same_as_51(self):
        self.assertIn("点击奶蛙24下有惊喜哦🙄💅🏼", HTML)
        self.assertIn("audio-ssl.itunes.apple.com", HTML)  # 试听还在
        self.assertIn('#musicBox51{position:fixed;z-index:4;top:57%;',
                      HTML)
        self.assertIn('<input id="volume51" type="range" '
                      'min="0" max="100" step="1" value="80"', HTML)
        r = run_js("(() => ({ cap: click49Next(24),"
                   " e24: click49Emoji(24),"
                   " up: frame49Metrics().upFrac }))()")
        self.assertEqual(r, {"cap": 24, "e24": "🖕🏻", "up": 0.05})
        eye = run_js("eye40Metrics()")
        self.assertEqual(eye["exposedGreen40"], 1.0)
        drag = run_js("drag29Metrics()")
        self.assertLess(abs(drag["oppEdgeNew"]), 0.001)
        laugh = run_js("[laughPose(0), laughPose(0.5)]")
        self.assertGreater(laugh[1]["tilt"], 0.3)

    def test_single_file_scripts_inlined(self):
        self.assertNotIn("importmap", SINGLE)
        self.assertNotIn("./three.module.js", SINGLE)
        self.assertIsNone(re.search(r'<script[^>]+src="https?://', SINGLE))
        self.assertEqual(len(AB64.findall(SINGLE)), 1)
        self.assertIn('id="surprise52"', SINGLE)


if __name__ == "__main__":
    unittest.main(verbosity=2)
