"""奶蛙建模第 2 课测试：抽纯函数用 node 真跑 + 检查页面结构。"""
import json
import pathlib
import re
import subprocess

HTML = pathlib.Path(__file__).with_name("naiwa-3d-02.html").read_text(encoding="utf-8")


def run_pure(js_expr):
    m = re.search(r"// ---- 纯函数.*?// ---- 纯函数结束 ----", HTML, re.S)
    assert m, "找不到纯函数段"
    out = subprocess.run(
        ["node", "-e", m.group(0) + f"\nconsole.log(JSON.stringify({js_expr}))"],
        capture_output=True, text=True, timeout=30,
    )
    assert out.returncode == 0, out.stderr
    return json.loads(out.stdout)


def test_mirror_symmetry():
    # 左右零件 x 互为相反数，y/z 相同
    for name in ("eye", "hand", "foot"):
        pair = run_pure(f"[PARTS.{name}, mirrorX(PARTS.{name})]")
        assert pair[0]["x"] == -pair[1]["x"]
        assert pair[0]["y"] == pair[1]["y"] and pair[0]["z"] == pair[1]["z"]


def test_part_positions_sane():
    parts = run_pure("PARTS")
    # 眼睛在上半身正面，手在肚皮表面（z 比眼睛更靠前），脚在最底部
    assert parts["eye"]["y"] > 0.5 and parts["eye"]["z"] > 0
    assert parts["hand"]["z"] > parts["eye"]["z"]
    assert parts["foot"]["y"] < -1.0 < parts["hand"]["y"]


def test_pear_still_widest_low():
    # 上一课的梨形没被改坏：最宽处偏下、头比肚子窄
    vals = run_pure("[pearScale(0.3), pearScale(0.9), pearScale(0.05)]")
    assert vals[0] > vals[1] and vals[0] > vals[2]


def test_page_structure():
    for needle in ("makeEye", "makeArm", "makeFoot", "CapsuleGeometry",
                   "0x3d9b4f",            # 绿眼睛
                   "frog.rotation.y = -Math.PI / 4",  # 初始侧身 45 度
                   "fallback"):
        assert needle in HTML, needle
    # 不拖不动：没有自动旋转
    assert "autoRotate" not in HTML


if __name__ == "__main__":
    for name, fn in sorted(globals().items()):
        if name.startswith("test_"):
            fn()
            print("PASS", name)
    print("全部通过")
