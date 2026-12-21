import pathlib, re, shutil
here = pathlib.Path(__file__).parent
prev = here.parent / "lesson-20261221-naiwa-lesson-47"
# 第48版：子俊张 2026-12-21 22:20：下一版改建模，
# 现在头顶和屁股下面都有一个洞，下一版都优化掉。
# 原因：身体截面放样 loftGeometry 两端截面半径约0.03，
# 不是0，放样到端层就停了，头顶/屁股底各留一个椭圆开口。
# 修法：loft 两端各加两圈收拢环+极点扇面封口（四分之一
# 椭圆收拢，法线向极点渐变），形状只多约0.02高、其余不动。
# 第47版UI（标题/计数/笑完才计数）全保留，其他不动。
s = (prev / "naiwa-lesson-47.html").read_text(encoding="utf-8")
shutil.copyfile(prev / "naiwa_blender.py", here / "naiwa_blender.py")

# --- 纯函数：封口体检（测试真跑）---
pure = """
// ---- 第48版：头顶/屁股底封口体检（纯函数，测试真跑）----
// 旧版两端截面半径约0.03不是0，放样停在端层=两个洞。
// 新版 loftGeometry 两端加收拢环+极点封口；这里量洞口
// 大小、极点位置和扇面朝向（法线朝外才不空心）。
function cap48Metrics(sections = SECTIONS37) {
  const top = sections[sections.length - 1], bot = sections[0];
  const tri = (a, b, c) => {
    const u = b.map((v, i) => v - a[i]);
    const v = c.map((w, i) => w - a[i]);
    return [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2],
            u[0] * v[1] - u[1] * v[0]];
  };
  const topPole = [0, top[0] + 0.02, top[4]];
  const botPole = [0, bot[0] - 0.018, bot[4]];
  const t0 = sectionPoint(top[0], 0, sections);
  const t1 = sectionPoint(top[0], 0.1, sections);
  const b0 = sectionPoint(bot[0], 0, sections);
  const b1 = sectionPoint(bot[0], 0.1, sections);
  return {
    topHoleRx: top[1], topHoleFront: top[2], topHoleBack: top[3],
    botHoleRx: bot[1], botHoleFront: bot[2], botHoleBack: bot[3],
    topPoleY: topPole[1], botPoleY: botPole[1],
    topFanNormalY: tri(t0, t1, topPole)[1],   // >0 朝上=朝外
    botFanNormalY: tri(b0, botPole, b1)[1],   // <0 朝下=朝外
  };
}
"""
anchor = "// ---- 纯函数（测试会把这一段抽出来真跑）----"
assert s.count(anchor) == 1
s = s.replace(anchor, anchor + pure, 1)

# --- loftGeometry 两端封口 ---
old = """  for (let i = 0; i < layers; i++) for (let j = 0; j < segments; j++) {
    const a = i * (segments + 1) + j, b = a + segments + 1;
    idx.push(a, a + 1, b, b, a + 1, b + 1); // 绕序朝外，写反变空心
  }"""
new = """  for (let i = 0; i < layers; i++) for (let j = 0; j < segments; j++) {
    const a = i * (segments + 1) + j, b = a + segments + 1;
    idx.push(a, a + 1, b, b, a + 1, b + 1); // 绕序朝外，写反变空心
  }
  // 第48版封口：头顶和屁股底原来各有一个洞（端截面半径
  // 约0.03不是0）。两端各加两圈收拢环（四分之一椭圆：
  // 半径乘cos、高度加capH*sin）再收成极点扇面；法线从
  // 端层法线向极点法线（纯上/纯下）渐变，接缝不折光。
  function cap48(endY, ringStart, dir, capH, cz) {
    let prevStart = ringStart;
    for (const th of [Math.PI / 6, Math.PI / 3]) {
      const scale = Math.cos(th), y = endY + dir * capH * Math.sin(th);
      const start = pos.length / 3;
      for (let j = 0; j <= segments; j++) {
        const bi = (ringStart + j) * 3;
        pos.push(pos[bi] * scale, y, cz + (pos[bi + 2] - cz) * scale);
        const mix = Math.sin(th);
        let nx = nor[bi] * (1 - mix), ny = nor[bi + 1] * (1 - mix)
          + dir * mix, nz = nor[bi + 2] * (1 - mix);
        const nl = Math.hypot(nx, ny, nz) || 1;
        nor.push(nx / nl, ny / nl, nz / nl);
        uv.push(j / segments, dir > 0 ? 1 : 0);
      }
      for (let j = 0; j < segments; j++) {
        const a = prevStart + j, b = start + j;
        if (dir > 0) idx.push(a, a + 1, b, b, a + 1, b + 1);
        else idx.push(a, b, a + 1, b, b + 1, a + 1);
      }
      prevStart = start;
    }
    const pole = pos.length / 3;
    pos.push(0, endY + dir * capH, cz);
    nor.push(0, dir, 0);
    uv.push(0.5, dir > 0 ? 1 : 0);
    for (let j = 0; j < segments; j++) {
      if (dir > 0) idx.push(prevStart + j, prevStart + j + 1, pole);
      else idx.push(prevStart + j, pole, prevStart + j + 1);
    }
  }
  cap48(y1, layers * (segments + 1), 1, 0.02,
        sections[sections.length - 1][4]); // 头顶封口
  cap48(y0, 0, -1, 0.018, sections[0][4]); // 屁股底封口"""
# 同样的循环在手臂/腿等扫掠几何里也有，只改 loftGeometry 里那处
pat = re.compile(r"(function loftGeometry\(sections = SECTIONS.*?)"
                 + re.escape(old), re.S)
s, n = pat.subn(lambda m: m.group(1) + new, s, count=1)
assert n == 1, n

(here / "naiwa-lesson-48.html").write_text(s, encoding="utf-8")
print("source built", len(s))

three = (here.parent / "lesson-20261217-naiwa-lesson-12"
         / "three.module.js").read_text(encoding="utf-8")
three = three.replace("\nexport {", "\nconst THREE = {", 1)
assert "export {" not in three
single = s.replace(
    "import * as THREE from './three.module.js'; // 同仓库本地库，微信里不依赖外网CDN",
    "// three.js r160 内嵌（单文件版，零外网依赖，微信里能打开）\n" + three, 1)
assert "./three.module.js" not in single and "importmap" not in single
assert not re.search(r'src="https?://', single)
assert "cap48" in single
(here / "naiwa-3d-48.html").write_text(single, encoding="utf-8")
print("single built", len(single))
