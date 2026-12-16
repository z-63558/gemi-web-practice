"""奶蛙建模第 4 课测试：抽纯函数用 node 真跑 + 检查页面结构。"""
import json
import pathlib
import re
import subprocess

HTML = pathlib.Path(__file__).with_name("naiwa-3d-04.html").read_text(encoding="utf-8")


def run_pure(js_expr):
    m = re.search(r"// ---- 纯函数.*?// ---- 纯函数结束 ----", HTML, re.S)
    assert m, "找不到纯函数段"
    out = subprocess.run(
        ["node", "-e", m.group(0) + f"\nconsole.log(JSON.stringify({js_expr}))"],
        capture_output=True, text=True, timeout=30,
    )
    assert out.returncode == 0, out.stderr
    return json.loads(out.stdout)


def test_fixed_edge_never_moves():
    # 单侧拉伸的核心：不管拉多长、往哪个方向，反方向的边钉在原地
    cases = run_pure(
        "[0, 0.7, 1.57, 3.1, -2.2].flatMap(th => [1, 1.2, 1.55].map(s => {"
        "  const r = ellipseRadius(th, 1.05, 1.50);"
        "  const e = stretchEdges(s, r);"
        "  return {r: r, fixed: e.fixed, leading: e.leading}; }))")
    for c in cases:
        assert abs(c["fixed"] + c["r"]) < 1e-9, c          # 反方向边不动
        assert c["leading"] >= c["r"] - 1e-9, c             # 拖动边只往外伸


def test_leading_edge_follows_drag_and_caps():
    # 拖动方向的边移动量 = 拖动距离（跟手）；拖再远也不超过上限
    r = 1.05
    for dist in (0, 0.3, 0.8):
        s = run_pure(f"stretchScaleForDrag({dist}, {r})")
        leading = run_pure(f"stretchEdges({s}, {r}).leading")
        assert abs((leading - r) - dist) < 1e-9, (dist, s, leading)
    assert run_pure("stretchScaleForDrag(99, 1.05)") == run_pure("STRETCH_MAX")
    assert run_pure("stretchScaleForDrag(-1, 1.05)") == 1   # 负距离不缩


def test_ellipse_radius_by_direction():
    # 横着拖半径=横半径，竖着拖半径=竖半径，斜着在两者之间
    vals = run_pure("[ellipseRadius(0,1.05,1.5), ellipseRadius(Math.PI/2,1.05,1.5),"
                    " ellipseRadius(Math.PI/4,1.05,1.5)]")
    assert abs(vals[0] - 1.05) < 1e-9
    assert abs(vals[1] - 1.50) < 1e-9
    assert 1.05 < vals[2] < 1.50


def test_spring_overshoots_and_settles():
    # 松手弹簧：从拉长 1.4 弹回，要过冲到 1 以下（抖），最后停在 1
    trace = run_pure(
        "(() => { let st = {s: 1.4, v: 0}; const out = [];"
        " for (let i = 0; i < 180; i++) { st = springStep(st, 1/60); out.push(st.s); }"
        " return {min: Math.min(...out), last: out[out.length-1],"
        "         settled: springSettled(st)}; })()")
    assert trace["min"] < 0.95, trace        # 过冲 = 果冻抖动
    assert abs(trace["last"] - 1) < 0.01, trace
    assert trace["settled"], trace
    # 大帧间隔（卡顿 0.2 秒）靠子步进也不爆炸
    big = run_pure("springStep({s: 1.55, v: 3}, 0.2)")
    assert 0.5 < big["s"] < 1.8, big


def test_laugh_kept_and_page_structure():
    # 上一课的大笑还在；这一课的拉伸结构齐全
    pose = run_pure("laughPose(0.4)")
    assert pose["headTilt"] < -0.4 and pose["mouthOpen"] > 0.85
    for needle in ("stretchPos", "stretchRot", "stretchScale", "stretchCounter",
                   "applyStretch", "springStep", "stretchEdges",
                   "dragMode = hitFrog(e) ? 'stretch' : 'rotate'",
                   "worldPerPixel",
                   "frog.rotation.y = -Math.PI / 4",    # 初始侧身 45 度
                   "fallback"):
        assert needle in HTML, needle
    assert "autoRotate" not in HTML  # 不点不拖就不动


if __name__ == "__main__":
    for name, fn in sorted(globals().items()):
        if name.startswith("test_"):
            fn()
            print("PASS", name)
    print("全部通过")
