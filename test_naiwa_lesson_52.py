"""第 52 版测试：嘶吼版音频内嵌（原视频去画面），其他不动。

跑法：python3 test_naiwa_lesson_52.py（需 node）
子俊张 2026-12-22 15:31 发来原视频，提取音频嵌进页面
替换 Apple 30秒试听；音乐区位置/音量杆同第51版。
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
    def test_shihou_audio_embedded_exact(self):
        found = AB64.findall(HTML)
        self.assertEqual(len(found), 1)
        decoded = base64.b64decode(found[0])
        self.assertEqual(
            hashlib.sha256(decoded).hexdigest(),
            hashlib.sha256(AUDIO).hexdigest())  # 原视频音频原样
        self.assertGreater(len(decoded), 100_000)
        self.assertLess(len(decoded), 200_000)
        self.assertIn('loop preload="none"', HTML)
        self.assertNotIn("autoplay", HTML)
        self.assertNotIn("audio-ssl.itunes.apple.com", HTML)

    def test_music_box_and_volume_kept(self):
        self.assertIn('#musicBox51{position:fixed;z-index:4;top:57%;',
                      HTML)
        self.assertIn('<input id="volume51" type="range" '
                      'min="0" max="100" step="1" value="80"', HTML)
        self.assertIn("gain51.gain.value = v;", HTML)
        self.assertIn("audio.play()", HTML)
        self.assertIn("audio.pause()", HTML)

    def test_everything_else_kept(self):
        self.assertIn("点击奶蛙24下有惊喜哦🙄💅🏼", HTML)
        r = run_js("(() => ({ cap: click49Next(24),"
                   " e24: click49Emoji(24),"
                   " up: frame49Metrics().upFrac }))()")
        self.assertEqual(r, {"cap": 24, "e24": "🖕🏻", "up": 0.05})
        for bad in ("surprise46", "confetti46"):
            self.assertNotIn(bad, HTML)
        found = B64.findall(HTML)
        self.assertEqual(len(found), 1)
        self.assertEqual(
            hashlib.sha256(base64.b64decode(found[0])).hexdigest(),
            hashlib.sha256(GREEN).hexdigest())
        eye = run_js("eye40Metrics()")
        self.assertEqual(eye["exposedGreen40"], 1.0)
        drag = run_js("drag29Metrics()")
        self.assertLess(abs(drag["oppEdgeNew"]), 0.001)
        laugh = run_js("[laughPose(0), laughPose(0.5)]")
        self.assertGreater(laugh[1]["tilt"], 0.3)

    def test_single_file_zero_external(self):
        self.assertNotIn("importmap", SINGLE)
        self.assertNotIn("./three.module.js", SINGLE)
        self.assertIsNone(re.search(r'<script[^>]+src="https?://', SINGLE))
        self.assertIsNone(re.search(r'src="https?://', SINGLE))
        self.assertEqual(len(AB64.findall(SINGLE)), 1)


if __name__ == "__main__":
    unittest.main(verbosity=2)
