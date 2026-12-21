import pathlib, re, shutil
here = pathlib.Path(__file__).parent
prev = here.parent / "lesson-20261221-naiwa-lesson-48"
# 第49版：子俊张 2026-12-21 23:05
# 1) 奶蛙再往上移动一点（画面上移5%，大小/靠右不变）；
# 2) 次数到24后不再增加数字（封顶24，笑照常）；
# 3) 次数旁表情依次换他给的24个：🤣😂😆😁😄😃😀😊☺️🙂
#    😌🙃🙁😞😣😖🥹🥲😢😡🥵🖕🏻🖕🏻🖕🏻（0次还是🐸）；
# 4) 头顶/屁股洞没了但封口凸起，优化：封口高度按截面
#    轮廓外推收平（头顶0.02->0.0016、屁股0.018->0.0004，
#    收拢曲线改抛物面式 sqrt(1-u)，和原轮廓斜率接上）。
# 其他不动：标题/进度条/笑完才计数/背景/滑杆/拖拽旋转。
s = (prev / "naiwa-lesson-48.html").read_text(encoding="utf-8")
shutil.copyfile(prev / "naiwa_blender.py", here / "naiwa_blender.py")

# --- 纯函数：计数封顶+表情序列+上移构图（测试真跑）---
pure = """
// ---- 第49版：计数封顶24 + 表情序列 + 奶蛙上移（纯函数）----
const EMOJI49 = ['🤣','😂','😆','😁','😄','😃','😀','😊','☺️','🙂',
  '😌','🙃','🙁','😞','😣','😖','🥹','🥲','😢','😡','🥵',
  '🖕🏻','🖕🏻','🖕🏻'];
function click49Next(count) { return Math.min(24, count + 1); }
function click49Emoji(count) {
  return count <= 0 ? '🐸' : EMOJI49[Math.min(24, count) - 1];
}
// 奶蛙往上移动一点：注视点下移画面高5%，模型在画面里
// 上移5%；大小（0.715）和靠右（中心56%）不变
const VIEW49 = { upFrac: 0.05 };
function frame49(aspect, yawNow) {
  const f = frame44(aspect, yawNow);
  const t = Math.tan(VIEW17_NEW.fov * Math.PI / 360);
  return { ...f, targetY: f.targetY - VIEW49.upFrac * 2 * f.dist * t };
}
function frame49Metrics() {
  const m44 = frame44Metrics();
  const at = (v) => ({ bottomMargin: v.bottomMargin44 + VIEW49.upFrac,
    topMargin: v.topMargin - VIEW49.upFrac,
    centerXFrac: v.centerXFrac, heightFill: v.heightFill44 });
  return { upFrac: VIEW49.upFrac, scale: m44.scale,
           portrait: at(m44.portrait), desktop: at(m44.desktop) };
}
"""
anchor = "// ---- 纯函数（测试会把这一段抽出来真跑）----"
assert s.count(anchor) == 1
s = s.replace(anchor, anchor + pure, 1)

# --- 封口凸起优化：cap48Metrics 极点高度改外推值 ---
s = s.replace("const topPole = [0, top[0] + 0.02, top[4]];",
              "const topPole = [0, top[0] + 0.0016, top[4]];", 1)
s = s.replace("const botPole = [0, bot[0] - 0.018, bot[4]];",
              "const botPole = [0, bot[0] - 0.0004, bot[4]];", 1)

# --- loft 封口：收拢曲线改抛物面式，高度收平 ---
old_cap = """  // 第48版封口：头顶和屁股底原来各有一个洞（端截面半径
  // 约0.03不是0）。两端各加两圈收拢环（四分之一椭圆：
  // 半径乘cos、高度加capH*sin）再收成极点扇面；法线从
  // 端层法线向极点法线（纯上/纯下）渐变，接缝不折光。
  function cap48(endY, ringStart, dir, capH, cz) {
    let prevStart = ringStart;
    for (const th of [Math.PI / 6, Math.PI / 3]) {
      const scale = Math.cos(th), y = endY + dir * capH * Math.sin(th);"""
new_cap = """  // 第48版封口、第49版去凸起：头顶/屁股底原来各有一个洞，
  // 第48版封口高0.02/0.018太高，收拢曲线起点斜率又是0，
  // 封口处鼓出一个小凸起。按截面轮廓外推：头顶最后两层
  // 半径平方随高度线性收（抛物面），极点只高出端层约
  // 0.0016，屁股底只低约0.0004。收拢环改半径乘sqrt(1-u)、
  // 高度加capH*u，斜率和原轮廓接上，封口齐平不凸不凹；
  // 法线向极点法线（纯上/纯下）渐变，接缝不折光。
  function cap48(endY, ringStart, dir, capH, cz) {
    let prevStart = ringStart;
    for (const u of [0.35, 0.65, 0.88]) {
      const scale = Math.sqrt(1 - u), y = endY + dir * capH * u;"""
assert s.count(old_cap) == 1
s = s.replace(old_cap, new_cap, 1)
s = s.replace("        const mix = Math.sin(th);",
              "        const mix = Math.sqrt(u);", 1)
old_calls = """  cap48(y1, layers * (segments + 1), 1, 0.02,
        sections[sections.length - 1][4]); // 头顶封口
  cap48(y0, 0, -1, 0.018, sections[0][4]); // 屁股底封口"""
new_calls = """  cap48(y1, layers * (segments + 1), 1, 0.0016,
        sections[sections.length - 1][4]); // 头顶封口（齐平）
  cap48(y0, 0, -1, 0.0004, sections[0][4]); // 屁股底封口（齐平）"""
assert s.count(old_calls) == 1
s = s.replace(old_calls, new_calls, 1)

# --- 计数：封顶24 + 表情依次换 ---
old_count = """function countClick47() {
  clickCount47 = click47Next(clickCount47);
  document.getElementById('countNum47').textContent =
    click47Label(clickCount47);"""
new_count = """function countClick47() {
  clickCount47 = click49Next(clickCount47); // 第49版：到24封顶
  document.getElementById('countNum47').textContent =
    click47Label(clickCount47);
  document.querySelector('.countFrog47').textContent =
    click49Emoji(clickCount47); // 表情依次换他给的24个"""
assert s.count(old_count) == 1
s = s.replace(old_count, new_count, 1)

# --- 构图：奶蛙上移5% ---
old_frame = """  const frame44Now = frame44(aspect, yaw); // 第44版：大10%、靠右
  const dist = (view17 === VIEW17_NEW ? frame44Now.dist : VIEW17_OLD.dist) * zoom17;
  const pose17 = cameraPose17({ yaw, pitch,
    targetY: view17 === VIEW17_NEW ? frame44Now.targetY : view17.targetY }, dist);
  const off44 = view17 === VIEW17_NEW ? frame44Now.offset : [0, 0, 0];"""
new_frame = """  const frame44Now = frame49(aspect, yaw); // 第49版：上移5%（大小靠右同44版）
  const dist = (view17 === VIEW17_NEW ? frame44Now.dist : VIEW17_OLD.dist) * zoom17;
  const pose17 = cameraPose17({ yaw, pitch,
    targetY: view17 === VIEW17_NEW ? frame44Now.targetY : view17.targetY }, dist);
  const off44 = view17 === VIEW17_NEW ? frame44Now.offset : [0, 0, 0];"""
assert s.count(old_frame) == 1
s = s.replace(old_frame, new_frame, 1)

(here / "naiwa-lesson-49.html").write_text(s, encoding="utf-8")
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
(here / "naiwa-3d-49.html").write_text(single, encoding="utf-8")
print("single built", len(single))
