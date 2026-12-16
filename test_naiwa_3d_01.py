"""奶蛙建模第 1 课测试：抽出梨形轮廓函数用 node 真跑，再检查页面关键结构。"""
import re
import subprocess
import tempfile
from pathlib import Path

HTML = Path(__file__).with_name("naiwa-3d-01.html").read_text(encoding="utf-8")
PURE = re.search(r"// ---- 纯函数.*?// ---- 纯函数结束 ----", HTML, re.S).group(0)


def run_node(check: str) -> str:
    with tempfile.TemporaryDirectory() as tmp:
        script = Path(tmp) / "pear.js"
        script.write_text(PURE + "\nmodule.exports = { pearScale };\n", encoding="utf-8")
        runner = Path(tmp) / "run.js"
        runner.write_text(
            'const { pearScale } = require("./pear.js");\n' + check + "\n",
            encoding="utf-8",
        )
        out = subprocess.run(
            ["node", str(runner)], capture_output=True, text=True, timeout=30
        )
        assert out.returncode == 0, out.stderr
        return out.stdout.strip()


def test_lower_body_is_widest():
    # 最宽处应在偏下（t 约 0.3），比底部和顶部都宽 —— 头小身胖
    out = run_node("""
let bestT = 0, bestV = -1;
for (let t = 0; t <= 1.0001; t += 0.01) {
  const v = pearScale(t);
  if (v > bestV) { bestV = v; bestT = t; }
}
console.log(bestT > 0.15 && bestT < 0.45, pearScale(0.3) > pearScale(0), pearScale(0.3) > pearScale(1));
""")
    assert out == "true true true"


def test_head_is_much_narrower_than_belly():
    # 顶部宽度不到最宽处的一大半，才有小头的感觉
    out = run_node("console.log(pearScale(1) / pearScale(0.3) < 0.62);")
    assert out == "true"


def test_scale_is_smooth_and_positive():
    # 相邻高度宽度变化要平滑（不能有台阶），且处处为正
    out = run_node("""
let ok = true, prev = pearScale(0);
for (let t = 0.01; t <= 1.0001; t += 0.01) {
  const v = pearScale(t);
  if (!(v > 0) || Math.abs(v - prev) > 0.05) ok = false;
  prev = v;
}
console.log(ok);
""")
    assert out == "true"


def test_page_structure():
    # Three.js 三件套、标准材质、三盏灯、45 度初始侧身、拖动旋转都在
    for needle in [
        "WebGLRenderer", "PerspectiveCamera", "MeshStandardMaterial",
        "HemisphereLight", "DirectionalLight", "computeVertexNormals",
        "frog.rotation.y = -Math.PI / 4", "pointerdown",
        'tabindex="0"', "three@0.160.0",
    ]:
        assert needle in HTML, needle


if __name__ == "__main__":
    test_lower_body_is_widest()
    test_head_is_much_narrower_than_belly()
    test_scale_is_smooth_and_positive()
    test_page_structure()
    print("4 tests passed")
