"""第 50 版测试：右下角音乐开关 + 官方30秒试听循环，其他不动。

跑法：python3 test_naiwa_lesson_50.py（需 node）
子俊张 2026-12-22：添加《All I Want For Christmas Is You》
音频，右下角音乐开关；抖音链接拿不到音频，他选官方30秒
试听片段循环（Apple previewUrl，trackId 1480780254）。
"""
import base64
import hashlib
import json
import pathlib
import re
import subprocess
import unittest

HERE = pathlib.Path(__file__).parent
HTML = (HERE / "naiwa-lesson-50.html").read_text(encoding="utf-8")
SINGLE = (HERE / "naiwa-3d-50.html").read_text(encoding="utf-8")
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


class Test50(unittest.TestCase):
    def test_music_switch_bottom_right(self):
        self.assertIn('<button id="music50" type="button" '
                      'aria-label="音乐开关" aria-pressed="false">🎵</button>',
                      HTML)
        # 右下角定位（含安全区），圆形
        self.assertIn("right:calc(env(safe-area-inset-right,0px) + 18px)",
                      HTML)
        self.assertIn("bottom:calc(env(safe-area-inset-bottom,0px) + 18px)",
                      HTML)
        self.assertIn("#music50.playing50", HTML)

    def test_official_preview_loop_default_silent(self):
        self.assertIn(f'<audio id="audio50" src="{PREVIEW}" '
                      'loop preload="none"></audio>', HTML)
        self.assertNotIn("autoplay", HTML)  # 默认不出声
        self.assertIn("audio.play()", HTML)
        self.assertIn("audio.pause()", HTML)
        self.assertIn("e.stopPropagation(); // 不触发拖拽/旋转", HTML)

    def test_everything_else_kept(self):
        self.assertIn("点击奶蛙24下有惊喜哦🙄💅🏼", HTML)
        r = run_js("(() => ({ cap: click49Next(24),"
                   " e1: click49Emoji(1), e24: click49Emoji(24),"
                   " up: frame49Metrics().upFrac }))()")
        self.assertEqual(r, {"cap": 24, "e1": "🤣", "e24": "🖕🏻",
                             "up": 0.05})
        for bad in ("surprise46", "confetti46", "奶蛙祝你圣诞快乐"):
            self.assertNotIn(bad, HTML)
        found = B64.findall(HTML)
        self.assertEqual(len(found), 1)
        self.assertEqual(
            hashlib.sha256(base64.b64decode(found[0])).hexdigest(),
            hashlib.sha256(GREEN).hexdigest())
        self.assertIn('id="stiffness41" type="range" min="20" '
                      'max="300" step="1" value="150"', HTML)
        self.assertIn("cap48(y1, layers * (segments + 1), 1, 0.0016,",
                      HTML)
        eye = run_js("eye40Metrics()")
        self.assertEqual(eye["exposedGreen40"], 1.0)
        drag = run_js("drag29Metrics()")
        self.assertLess(abs(drag["oppEdgeNew"]), 0.001)
        laugh = run_js("[laughPose(0), laughPose(0.5)]")
        self.assertGreater(laugh[1]["tilt"], 0.3)
        self.assertIn("yaw = down.yaw + dx * 0.008", HTML)

    def test_single_file_scripts_inlined(self):
        self.assertNotIn("importmap", SINGLE)
        self.assertNotIn("./three.module.js", SINGLE)
        # 脚本零外链；唯一外链是点了开关才加载的官方试听音频
        self.assertIsNone(re.search(r'<script[^>]+src="https?://', SINGLE))
        self.assertIn(PREVIEW, SINGLE)
        found = B64.findall(SINGLE)
        self.assertEqual(len(found), 1)
        self.assertEqual(base64.b64decode(found[0]), GREEN)


if __name__ == "__main__":
    unittest.main(verbosity=2)
