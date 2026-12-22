"""第 51 版测试：音乐按钮移到奶蛙右边小猫处 + 竖音量杆。

跑法：python3 test_naiwa_lesson_51.py（需 node）
子俊张 2026-12-22 15:26：音乐按钮移到奶蛙右边的小猫
头像那里，并加上音乐声音大小调节器竖着的。
"""
import base64
import hashlib
import json
import pathlib
import re
import subprocess
import unittest

HERE = pathlib.Path(__file__).parent
HTML = (HERE / "naiwa-lesson-51.html").read_text(encoding="utf-8")
SINGLE = (HERE / "naiwa-3d-51.html").read_text(encoding="utf-8")
GREEN = (HERE.parent / "naiwa-xmas-bg-green-chosen.jpg").read_bytes()
PURE = HTML.split("<script>")[1].split("</script>")[0]
B64 = re.compile(r"data:image/jpeg;base64,([A-Za-z0-9+/=]+)")
PREVIEW = ("https://audio-ssl.itunes.apple.com/itunes-assets/"
           "AudioPreview221/v4/e7/66/cb/"
           "e766cb32-d698-622b-578d-b6958226a113/"
           "mzaf_10070581768790620458.plus.aac.p.m4a")


def run_js(expr):
    out = subprocess.run(
        ["node"], input=PURE + f"\nconsole.log(JSON.stringify({expr}))",
        capture_output=True, text=True, timeout=30)
    assert out.returncode == 0, out.stderr
    return json.loads(out.stdout)


class Test51(unittest.TestCase):
    def test_music_box_right_side_cat_height(self):
        self.assertIn('#musicBox51{position:fixed;z-index:4;top:57%;',
                      HTML)
        self.assertIn("right:calc(env(safe-area-inset-right,0px) + 10px)",
                      HTML)
        # 不再是右下角
        self.assertNotIn("bottom:calc(env(safe-area-inset-bottom,0px) + 18px)",
                         HTML)
        self.assertIn('<div id="musicBox51"><button id="music50"', HTML)

    def test_vertical_volume_slider(self):
        self.assertIn('<input id="volume51" type="range" '
                      'min="0" max="100" step="1" value="80" '
                      'aria-label="音乐音量">', HTML)
        self.assertIn('<div class="lab">音量</div>', HTML)
        self.assertIn("transform:translate(-50%,-50%) rotate(-90deg)",
                      HTML)  # 竖着的
        self.assertIn("vol.addEventListener('input', applyVolume51);",
                      HTML)
        self.assertIn("gain51.gain.value = v;", HTML)
        self.assertIn("audio.volume = v;", HTML)
        self.assertIn('crossorigin="anonymous"', HTML)

    def test_preview_and_everything_else_kept(self):
        self.assertIn(f'src="{PREVIEW}" loop preload="none"', HTML)
        self.assertNotIn("autoplay", HTML)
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
        self.assertIn('id="stiffness41" type="range" min="20" '
                      'max="300" step="1" value="150"', HTML)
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
        self.assertIn(PREVIEW, SINGLE)
        self.assertIn('id="volume51"', SINGLE)


if __name__ == "__main__":
    unittest.main(verbosity=2)
