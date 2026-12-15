"""检查 flip-card-3d.html 的关键结构是否齐全（不用浏览器也能跑）。"""
import pathlib
import unittest

HTML = (pathlib.Path(__file__).parent / "flip-card-3d.html").read_text(encoding="utf-8")


class FlipCardTest(unittest.TestCase):
    def test_3d_essentials(self):
        for token in ("perspective", "preserve-3d", "backface-visibility",
                      "rotateY(180deg)", "translateZ"):
            self.assertIn(token, HTML)

    def test_interaction_hooks(self):
        for token in ('id="scene"', 'id="tilt"', 'id="card"', 'id="flipBtn"',
                      "pointermove", "aria-pressed", "prefers-reduced-motion"):
            self.assertIn(token, HTML)

    def test_no_external_resources(self):
        # 单文件练习：不引外部脚本/样式，断网也能打开
        self.assertNotIn("http://", HTML)
        self.assertNotIn("https://", HTML)


if __name__ == "__main__":
    unittest.main()
