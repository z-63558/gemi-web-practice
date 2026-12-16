"""第 6 课测试：抽纯函数用 node 真跑 + 查页面结构。

重点验皮肤纹理：确定性（每次一样）、无缝（边缘拼得上）、
数值范围像哑光黏土而不是脏/反光；形状底座仍守最终要求。
"""
import json
import re
import subprocess
from pathlib import Path

HERE = Path(__file__).parent
HTML = (HERE / "naiwa-3d-06.html").read_text(encoding="utf-8")


def run_pure(js_expr: str):
    pure = re.search(r"<script>\n(// ---- 纯函数.*?)</script>", HTML, re.S).group(1)
    out = subprocess.run(
        ["node", "-e", pure + f"\nconsole.log(JSON.stringify({js_expr}))"],
        capture_output=True, text=True, check=True,
    )
    return json.loads(out.stdout)


def test_clay_sample_deterministic_and_in_range():
    a = run_pure("claySample(0.37, 0.62)")
    b = run_pure("claySample(0.37, 0.62)")
    assert a == b  # 同一点永远同值，纹理不随机变样
    grid = run_pure(
        "Array.from({length:64},(_,i)=>claySample((i%8)/8, Math.floor(i/8)/8))")
    for s in grid:
        assert 0.93 <= s["tone"] <= 1.05, s      # 颜色只轻微起伏，不脏
        assert 0.30 <= s["bump"] <= 0.70, s
        assert 0.82 <= s["rough"] <= 0.98, s     # 全程哑光，无反光斑


def test_clay_texture_seamless_edges():
    # 左右边缘、上下边缘采样必须相等，贴上身体才没有接缝线
    for v in (0.0, 0.31, 0.77):
        left = run_pure(f"claySample(0, {v})")
        right = run_pure(f"claySample(1, {v})")
        assert all(abs(left[k] - right[k]) < 1e-9 for k in left), (left, right)
    for u in (0.13, 0.58):
        top = run_pure(f"claySample({u}, 0)")
        bottom = run_pure(f"claySample({u}, 1)")
        assert all(abs(top[k] - bottom[k]) < 1e-9 for k in top), (top, bottom)


def test_clay_texture_actually_varies():
    # 不是一整块死颜色：明暗和凹凸都要有真实起伏
    tones = run_pure(
        "Array.from({length:100},(_,i)=>claySample((i%10)/10,Math.floor(i/10)/10).tone)")
    bumps = run_pure(
        "Array.from({length:100},(_,i)=>claySample((i%10)/10,Math.floor(i/10)/10).bump)")
    assert max(tones) - min(tones) > 0.02, tones
    assert max(bumps) - min(bumps) > 0.05, bumps


def test_presets_clay_vs_plastic():
    clay, plastic = run_pure("[CLAY_PRESET, PLASTIC_PRESET]")
    assert clay["roughness"] > 0.9 and clay["sheen"] > 0 and clay["bumpScale"] > 0
    assert clay["clearcoat"] == 0
    assert plastic["roughness"] < 0.3 and plastic["bumpScale"] == 0


def test_brown_gradient_darkens_to_tips():
    near, tip = run_pure("[brownGradient(0), brownGradient(1)]")
    assert all(t < n for t, n in zip(tip, near)), (near, tip)
    assert run_pure("brownGradient(5)") == tip  # 越界钳住不爆


def test_shape_base_still_final_spec():
    # 皮肤课不许把形状改回去：梨形最宽在下、无脖子、三趾、大笑还在
    r = run_pure("[-0.4,0.1,0.55,0.9,1.2].map(pearRadius)")
    assert r[0] == max(r) and r == sorted(r, reverse=True), r
    assert run_pure("toeOffsets()") == [-0.16, 0, 0.16]
    assert run_pure("laughPose(0.4).squint") > 0.9


def test_page_structure():
    for needle in ["CanvasTexture", "bumpMap", "roughnessMap", "sheen",
                   "PCFSoftShadowMap", "ShadowMaterial", "castShadow",
                   "btnClay", "btnPlastic", "LatheGeometry", "Math.PI / 4"]:
        assert needle in HTML, needle
    assert "西装" not in HTML and "neck" not in HTML.lower()
