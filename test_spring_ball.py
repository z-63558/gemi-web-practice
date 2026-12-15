"""弹簧小球测试：把 HTML 里的 JS 抽出来，用 node 真跑物理函数验证行为。"""
import re
import subprocess
import tempfile
from pathlib import Path

HTML = Path(__file__).with_name("spring-ball.html").read_text(encoding="utf-8")
JS = re.search(r"<script>(.*?)</script>", HTML, re.S).group(1)


def run_node(check: str) -> str:
    with tempfile.TemporaryDirectory() as tmp:
        script = Path(tmp) / "spring.js"
        script.write_text(JS, encoding="utf-8")
        runner = Path(tmp) / "run.js"
        runner.write_text(
            f'const {{stepSpring, isSettled}} = require("./spring.js");\n{check}\n',
            encoding="utf-8",
        )
        out = subprocess.run(
            ["node", str(runner)], capture_output=True, text=True, timeout=30
        )
        assert out.returncode == 0, out.stderr
        return out.stdout.strip()


def test_spring_converges_to_center():
    out = run_node("""
let s = {x: 180, y: -90, vx: 0, vy: 0};
for (let i = 0; i < 60 * 6; i++) stepSpring(s, 1/60, 90, 7);
console.log(isSettled(s), Math.abs(s.x) < 1, Math.abs(s.y) < 1);
""")
    assert out == "true true true"


def test_underdamped_spring_overshoots():
    # 阻尼小的时候应该冲过中心到另一边（过冲），这正是弹性的来源
    out = run_node("""
let s = {x: 180, y: 0, vx: 0, vy: 0};
let minX = 0;
for (let i = 0; i < 60 * 3; i++) { stepSpring(s, 1/60, 90, 3); minX = Math.min(minX, s.x); }
console.log(minX < -20);
""")
    assert out == "true"


def test_huge_dt_does_not_explode():
    # 切后台回来一帧 dt 很大，也不能算出 NaN 或飞到天外
    out = run_node("""
let s = {x: 180, y: 0, vx: 500, vy: 0};
for (let i = 0; i < 30; i++) stepSpring(s, 2.0, 300, 1);
console.log(Number.isFinite(s.x), Math.abs(s.x) < 10000);
""")
    assert out == "true true"


def test_page_has_accessibility_hooks():
    assert 'prefers-reduced-motion' in HTML
    assert 'tabindex="0"' in HTML
    assert 'requestAnimationFrame' in HTML


if __name__ == "__main__":
    test_spring_converges_to_center()
    test_underdamped_spring_overshoots()
    test_huge_dt_does_not_explode()
    test_page_has_accessibility_hooks()
    print("4 tests passed")
