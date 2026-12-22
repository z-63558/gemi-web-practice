"""第 53 版测试：惊喜场景加雪花/恭喜文字/四叶草。

跑法：python3 test_naiwa_lesson_53.py（需 node）
子俊张 2026-12-22 16:17。24下之前同第52版。
"""
import base64
import hashlib
import json
import pathlib
import re
import subprocess
import unittest

HERE = pathlib.Path(__file__).parent
PREV = HERE.parent / "lesson-20261222-naiwa-lesson-52"
HTML = (HERE / "naiwa-lesson-53.html").read_text(encoding="utf-8")
SINGLE = (HERE / "naiwa-3d-53.html").read_text(encoding="utf-8")
AUDIO = (PREV / "shihou.m4a").read_bytes()
PURE = HTML.split("<script>")[1].split("</script>")[0]
AB64 = re.compile(r"data:audio/mp4;base64,([A-Za-z0-9+/=]+)")


def run_js(expr):
    out = subprocess.run(
        ["node"], input=PURE + f"\nconsole.log(JSON.stringify({expr}))",
        capture_output=True, text=True, timeout=30)
    assert out.returncode == 0, out.stderr
    return json.loads(out.stdout)


class Test53(unittest.TestCase):
    def test_gift_text_verbatim(self):
        self.assertIn('<div id="gift53">恭喜你仲佳怡，你完成了挑战，'
                      '你的圣诞礼物惊喜已放在：</div>', HTML)
        self.assertIn("body.surprise52 #gift53{display:block}", HTML)
        self.assertIn("color:#1e6b3a", HTML)  # 圣诞深绿+白描边

    def test_snow_top_to_bottom_loop(self):
        self.assertIn('<canvas id="snow53"></canvas>', HTML)
        self.assertIn("startSnow53();", HTML)
        self.assertIn("if (f.y > 1.02) { f.y = -0.02;", HTML)  # 循环
        self.assertIn("requestAnimationFrame(tick)", HTML)
        self.assertIn("body.surprise52 #snow53{display:block}", HTML)

    def test_clovers(self):
        self.assertIn("clover53", HTML)
        self.assertIn('fill="#2e9e4f"', HTML)
        self.assertIn("body.surprise52 .clover53{display:block}", HTML)

    def test_surprise_and_before_kept(self):
        self.assertIn("if (clickCount47 === 24 && window.__surprise52)",
                      HTML)
        found = AB64.findall(HTML)
        self.assertEqual(len(found), 1)
        self.assertEqual(
            hashlib.sha256(base64.b64decode(found[0])).hexdigest(),
            hashlib.sha256(AUDIO).hexdigest())
        self.assertIn("点击奶蛙24下有惊喜哦🙄💅🏼", HTML)
        r = run_js("(() => ({ cap: click49Next(24),"
                   " e24: click49Emoji(24) }))()")
        self.assertEqual(r, {"cap": 24, "e24": "🖕🏻"})

    def test_single_file(self):
        self.assertNotIn("importmap", SINGLE)
        self.assertIsNone(re.search(r'<script[^>]+src="https?://', SINGLE))
        self.assertIn('id="gift53"', SINGLE)
        self.assertIn('id="snow53"', SINGLE)


if __name__ == "__main__":
    unittest.main(verbosity=2)
