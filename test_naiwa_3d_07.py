"""奶蛙建模第 7 课测试：轮廓曲线 / 车削成型。

抽出页面里的纯函数段用 node 真跑，验证第二轮精细化的硬指标：
饱满梨形（最宽在中下、矮胖）、圆弧头顶（收口越来越陡，不是锥面
匀速收窄）、无折角（相邻段转角小）、采样够密无低多边形折面；
再查页面结构与已有功能回归（单侧拉伸/大笑/拖空白旋转/三分之四朝左）。
"""
import pathlib
import re
import subprocess
import tempfile

HERE = pathlib.Path(__file__).parent
HTML = (HERE / "naiwa-3d-07.html").read_text(encoding="utf-8")
PURE = re.search(r"<script>(.*?)</script>", HTML, re.S).group(1)


def run_js(checks: str) -> str:
    with tempfile.NamedTemporaryFile(
        "w", suffix=".js", delete=False, encoding="utf-8"
    ) as f:
        f.write(PURE + "\n" + checks)
        path = f.name
    r = subprocess.run(["node", path], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    return r.stdout.strip()


def test_profile_is_plump_pear_widest_low():
    out = run_js("""
const p = PEAR_PROFILE;
let maxR = 0, maxY = 0;
for (const [y, r] of p) if (r > maxR) { maxR = r; maxY = y; }
const h = p[p.length - 1][0] - p[0][0];
console.log([p.length, h.toFixed(3), (2 * maxR).toFixed(3),
             (h / (2 * maxR)).toFixed(3), maxY.toFixed(3)].join(' '));
""")
    n, h, w, ratio, widest_y = out.split()
    assert int(n) >= 96                      # 采样够密，不是低多边形
    assert float(ratio) < 0.92               # 纵向缩短、横向加厚，矮胖
    assert float(widest_y) < 0               # 最宽在中下部，重心偏低
    assert float(w) > float(h)               # 宽大于高


def test_dome_top_not_cone():
    # 锥面 = 收口斜率恒定；圆弧穹顶 = 越靠头顶收得越陡
    out = run_js("""
const slope = (a, b) => (pearRadius(b) - pearRadius(a)) / (b - a);
console.log([slope(0.25, 0.48), slope(0.68, 0.85), slope(0.97, 1.05)]
  .map(v => v.toFixed(3)).join(' '));
""")
    mid, upper, dome = (float(v) for v in out.split())
    assert mid < 0 and upper < mid and dome < upper
    assert abs(dome) > 3 * abs(mid)          # 头顶明显是圆弧收口


def test_no_sharp_corners_or_neck():
    out = run_js("""
const p = PEAR_PROFILE;
let maxTurn = 0, mono = true, peakSeen = false, neckDip = false;
for (let i = 1; i < p.length; i++) if (p[i][0] <= p[i - 1][0]) mono = false;
for (let i = 1; i < p.length - 1; i++) {
  const a = Math.atan2(p[i][1] - p[i - 1][1], p[i][0] - p[i - 1][0]);
  const b = Math.atan2(p[i + 1][1] - p[i][1], p[i + 1][0] - p[i][0]);
  maxTurn = Math.max(maxTurn, Math.abs(b - a) * 180 / Math.PI);
  // 过了最宽处半径只能一路变小：中途再变大就是脖子/拼接感
  if (p[i][1] < p[i - 1][1] - 1e-9) peakSeen = true;
  if (peakSeen && p[i][1] > p[i - 1][1] + 1e-9) neckDip = true;
}
console.log([maxTurn.toFixed(2), mono, neckDip,
             Math.min(...p.map(q => q[1])).toFixed(3)].join(' '));
""")
    max_turn, mono, neck_dip, min_r = out.split()
    assert float(max_turn) < 8               # 无折角/多边形折面
    assert mono == "true" and neck_dip == "false"
    assert float(min_r) >= 0                 # 半径不为负，车削不自交


def test_surface_placement_hugs_body():
    out = run_js("""
console.log([pearRadius(0.80), surfaceZ(0.80, 0.26), surfaceZ(0.80, 0),
             pearRadius(-0.32)].map(v => v.toFixed(3)).join(' '));
""")
    r_eye, z_eye, z_center, r_belly = (float(v) for v in out.split())
    assert 0.6 < r_eye < 0.9                 # 眼高处身体饱满不尖细
    assert 0 < z_eye < z_center              # 偏离中心表面自然后退
    assert r_belly > 1.1                     # 腹部高度接近最宽


def test_page_structure_and_regressions():
    assert "LatheGeometry(pts, 128)" in HTML       # 高精度车削
    assert "computeVertexNormals" in HTML          # 平滑着色消折线
    assert "samplePearProfile(96)" in HTML
    assert "let yaw = -0.68" in HTML               # 侧前方三分之四朝左
    # 已有功能不许丢：第 5、6 课曾漏带拖拽拉伸
    assert "stretch.tx" in HTML and "applyStretch" in HTML   # 单侧拉伸
    assert "laughPose" in HTML and "laughStart = performance.now()" in HTML
    assert "yaw = down.yaw" in HTML                # 拖空白旋转
    assert "btnClay" in HTML                       # 哑光黏土开关保留
    assert "西装" not in HTML and "围巾" not in HTML


if __name__ == "__main__":
    for name, fn in sorted(globals().items()):
        if name.startswith("test_"):
            fn()
            print("ok", name)
    print("all tests passed")
