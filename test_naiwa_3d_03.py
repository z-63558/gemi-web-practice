"""奶蛙建模第 3 课测试：抽纯函数用 node 真跑 + 检查页面结构。"""
import json
import pathlib
import re
import subprocess

HTML = pathlib.Path(__file__).with_name("naiwa-3d-03.html").read_text(encoding="utf-8")


def run_pure(js_expr):
    m = re.search(r"// ---- 纯函数.*?// ---- 纯函数结束 ----", HTML, re.S)
    assert m, "找不到纯函数段"
    out = subprocess.run(
        ["node", "-e", m.group(0) + f"\nconsole.log(JSON.stringify({js_expr}))"],
        capture_output=True, text=True, timeout=30,
    )
    assert out.returncode == 0, out.stderr
    return json.loads(out.stdout)


def test_laugh_starts_and_ends_idle():
    # 大笑开始和结束都必须是待机姿势：不仰头、不张嘴、不眯眼、不抖
    for t in (0, 1):
        pose = run_pure(f"laughPose({t})")
        assert pose == {"headTilt": 0, "mouthOpen": 0, "eyeSquint": 0,
                        "bodySquash": 0, "shake": 0}, (t, pose)


def test_laugh_peak_head_back_mouth_open():
    # 大笑中段：头明显后仰（负角度）、嘴张大、眼睛眯起来
    pose = run_pure("laughPose(0.4)")
    assert pose["headTilt"] < -0.4
    assert pose["mouthOpen"] > 0.85
    assert pose["eyeSquint"] > 0.8
    assert pose["bodySquash"] > 0


def test_laugh_shake_only_in_middle():
    # 抱肚抖动只在大笑中段出现，且方向来回变（不是一直往一边偏）
    shakes = run_pure("[0.2,0.3,0.4,0.5,0.6].map(t => laughPose(t).shake)")
    assert max(shakes) > 0.005 and min(shakes) < -0.005
    # 起步和收尾不抖
    edge = run_pure("[laughPose(0.05).shake, laughPose(0.9).shake]")
    assert edge == [0, 0]


def test_laugh_pose_clamped_and_smooth():
    # 进度超界钳制到待机；相邻采样不跳变（动作连贯）
    over = run_pure("[laughPose(-1), laughPose(2)]")
    assert over[0]["mouthOpen"] == 0 and over[1]["mouthOpen"] == 0
    tilts = run_pure("Array.from({length:51},(_,i)=>laughPose(i/50).headTilt)")
    steps = [abs(b - a) for a, b in zip(tilts, tilts[1:])]
    assert max(steps) < 0.2


def test_mouth_position_and_page_structure():
    parts = run_pure("PARTS")
    # 嘴巴在眼睛下方、正面居中
    assert parts["mouth"]["x"] == 0
    assert parts["eye"]["y"] > parts["mouth"]["y"] > parts["hand"]["y"]
    # 按虚拟形象修的比例：头明显比肚子窄（顶层宽度不到最宽处六成）
    ratio = run_pure("pearScale(0.95) / pearScale(0.27)")
    assert ratio < 0.6, ratio
    for needle in ("makeMouth", "TorusGeometry",      # 微笑弧线
                   "laughPose", "LAUGH_KEYS",           # 关键帧时刻表
                   "faceGroup", "NECK_Y",               # 头绕脖子转
                   "Raycaster",                         # 点在身上才笑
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
