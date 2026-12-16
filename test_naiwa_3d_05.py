"""第 5 课测试：抽纯函数用 node 真跑 + 查页面结构。"""
import json
import re
import subprocess
from pathlib import Path

HERE = Path(__file__).parent
HTML = (HERE / "naiwa-3d-05.html").read_text(encoding="utf-8")


def run_pure(js_expr: str):
    pure = re.search(r"<script>\n(// ---- 纯函数.*?)</script>", HTML, re.S).group(1)
    out = subprocess.run(
        ["node", "-e", pure + f"\nconsole.log(JSON.stringify({js_expr}))"],
        capture_output=True, text=True, check=True,
    )
    return json.loads(out.stdout)


def test_pear_profile_widest_low_no_neck():
    # 最宽在下半身；从肚子往上半径单调收窄（无脖子凹陷再变宽的头）
    r = run_pure("[-0.4,0.1,0.55,0.9,1.2].map(pearRadius)")
    assert r[0] == max(r) and r == sorted(r, reverse=True), r
    assert run_pure("pearRadius(-0.4)") > run_pure("pearRadius(0.9)") * 1.5


def test_laugh_pose_endpoints_idle():
    for t in (0, 1):
        p = run_pure(f"laughPose({t})")
        assert p["tilt"] == 0 and p["mouth"] == 0 and p["squint"] == 0, p


def test_laugh_pose_mid_full_details():
    p = run_pure("laughPose(0.4)")
    assert p["tilt"] > 0.3 and p["squint"] > 0.9, p
    assert p["mouth"] > 0.9 and p["teeth"] == 1 and p["tongue"] > 0.7, p


def test_laugh_jitter_only_midway():
    samples = run_pure("Array.from({length:41},(_,i)=>laughPose(i/40).jitter)")
    assert max(abs(s) for s in samples) > 0.03          # 中段真抖
    assert abs(samples[0]) < 1e-9 and abs(samples[-1]) < 1e-9  # 两头停稳


def test_three_toes():
    assert run_pure("toeOffsets()") == [-0.16, 0, 0.16]


def test_page_structure():
    for needle in ["LatheGeometry", "toeOffsets()", "teeth", "tongue",
                   "squint", "Math.PI / 4", "roughness: 0.92"]:
        assert needle in HTML, needle
    assert "西装" not in HTML and "neck" not in HTML.lower()
