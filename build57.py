import pathlib, re, shutil
here = pathlib.Path(__file__).parent
prev = here.parent / "lesson-20261222-naiwa-lesson-56"
# 第57版：子俊张 2026-12-22 16:43-16:44：
# 1) 圣诞帽左边有很大的空隙，花时间认真做：帽子压低、
#    减小倾斜、毛边加大加厚贴合头型、加内衬帽筒填缝，
#    左右都不留空隙。
# 2) 前面页面点一下奶蛙就有彩带飘落特效。
s = (prev / "naiwa-lesson-56.html").read_text(encoding="utf-8")
shutil.copyfile(prev / "naiwa_blender.py", here / "naiwa_blender.py")

# --- 1) 帽子重做贴合 ---
start = s.index("// 第56版圣诞帽")
end = s.index("frog.add(hat55);") + len("frog.add(hat55);")
hat = """// 第57版圣诞帽：贴合头型不留空隙（左边空隙修复）
// 头顶 y=1.41，y=1.19 处头半宽0.325、y=1.26 处0.280，
// 头中心 z≈0.185。帽檐压到 y=1.185、半径0.36加厚毛边，
// 内衬帽筒从帽檐往上收，整圈贴住头，倾斜只留一点点。
const hat55 = new THREE.Group();
{
  const red55 = new THREE.MeshStandardMaterial({
    color: 0xc81e2b, roughness: 0.96, metalness: 0 });
  const white55 = new THREE.MeshStandardMaterial({
    color: 0xfdfbf7, roughness: 1.0, metalness: 0 });
  // 内衬帽筒：贴头一圈，填掉帽檐和头之间的缝
  const liner55 = new THREE.Mesh(
    new THREE.CylinderGeometry(0.295, 0.345, 0.20, 56, 1, true),
    red55);
  liner55.position.y = 0.085;
  liner55.scale.set(1, 1, 1.06);
  hat55.add(liner55);
  // 帽身：弯尖轮廓 + 纵向布料褶皱，底口加大罩住头顶
  const pts55 = [];
  for (let i = 0; i <= 24; i++) {
    const t = i / 24;
    pts55.push(new THREE.Vector2(
      Math.max(0.012, 0.385 * Math.pow(1 - t, 0.78)
        * (1 + 0.045 * Math.sin(t * 9.0))),
      t * 0.66));
  }
  const coneGeo55 = new THREE.LatheGeometry(pts55, 72);
  {
    const p = coneGeo55.attributes.position;
    for (let i = 0; i < p.count; i++) {
      const x = p.getX(i), y = p.getY(i), z = p.getZ(i);
      const ang = Math.atan2(z, x);
      const t = Math.min(1, y / 0.66);
      const fold = 1 + 0.05 * Math.sin(ang * 7 + t * 2.2)
        * (1 - t * 0.75);
      p.setX(i, x * fold);
      p.setZ(i, z * fold * 1.05);
    }
    coneGeo55.computeVertexNormals();
  }
  const cone55 = new THREE.Mesh(coneGeo55, red55);
  cone55.position.y = 0.03;
  cone55.rotation.z = -0.30; // 帽尖往右倒
  hat55.add(cone55);
  // 毛边：加厚一圈毛球簇，整圈压贴头面
  const brimCore55 = new THREE.Mesh(
    new THREE.TorusGeometry(0.345, 0.085, 22, 60), white55);
  brimCore55.rotation.x = Math.PI / 2;
  brimCore55.scale.set(1, 1.06, 0.78);
  hat55.add(brimCore55);
  for (let i = 0; i < 48; i++) {
    const a = i / 48 * Math.PI * 2;
    const r = 0.345 + 0.030 * Math.sin(i * 12.9898);
    const puff = new THREE.Mesh(
      new THREE.SphereGeometry(
        0.058 + 0.020 * Math.abs(Math.sin(i * 7.31)), 14, 10),
      white55);
    puff.position.set(Math.cos(a) * r,
      0.024 * Math.sin(i * 5.77), Math.sin(a) * r * 1.02);
    hat55.add(puff);
  }
  // 毛球蓬松簇
  const pomC = new THREE.Vector3(0.205, 0.635, 0);
  for (let i = 0; i < 16; i++) {
    const th = i * 2.39996, ph = Math.acos(1 - 2 * (i + 0.5) / 16);
    const puff = new THREE.Mesh(
      new THREE.SphereGeometry(0.058, 14, 10), white55);
    puff.position.set(
      pomC.x + 0.055 * Math.sin(ph) * Math.cos(th),
      pomC.y + 0.055 * Math.cos(ph),
      pomC.z + 0.055 * Math.sin(ph) * Math.sin(th));
    hat55.add(puff);
  }
  const pomCore55 = new THREE.Mesh(
    new THREE.SphereGeometry(0.085, 24, 18), white55);
  pomCore55.position.copy(pomC);
  hat55.add(pomCore55);
}
hat55.position.set(0.015, 1.185, 0.180);
hat55.rotation.z = -0.055; // 只微微斜，不再翘起左边
hat55.rotation.x = -0.04;
frog.add(hat55);"""
s = s[:start] + hat + s[end:]

# --- 2) 点奶蛙彩带飘落 ---
css = """
  /* 第57版彩带：点奶蛙飘落 */
  #confetti57{position:fixed;inset:0;z-index:6;
    pointer-events:none}
</style>"""
assert s.count("</style>") == 1
s = s.replace("</style>", css, 1)
old = '<canvas id="snow53"></canvas>'
assert s.count(old) == 1
s = s.replace(old, old + '\n<canvas id="confetti57"></canvas>', 1)

# 主脚本：点中奶蛙大笑时触发彩带（钩子在音乐脚本里实现）
old = """      if (clickCount47 === 23 && window.__prime52)"""
assert s.count(old) == 1
s = s.replace(old, """      if (window.__confetti57) window.__confetti57();
""" + old, 1)

confetti_js = """
  // 第57版彩带：点一下奶蛙，彩带从上方飘落
  var confettiCv = document.getElementById('confetti57');
  var confettiCx = confettiCv.getContext('2d');
  var confettiPieces = [], confettiRunning = false;
  var CONFETTI_COLORS = ['#e63946', '#f4a261', '#e9c46a',
    '#2a9d8f', '#4361ee', '#ef476f', '#ffffff'];
  function confettiTick57() {
    var W = confettiCv.width = window.innerWidth;
    var H = confettiCv.height = window.innerHeight;
    confettiCx.clearRect(0, 0, W, H);
    confettiPieces = confettiPieces.filter(function (p) {
      return p.y < H + 30;
    });
    confettiPieces.forEach(function (p) {
      p.y += p.vy;
      p.x += p.vx + Math.sin(p.sway += p.swayV) * 1.6;
      p.rot += p.rotV;
      p.flip += p.flipV;
      confettiCx.save();
      confettiCx.translate(p.x, p.y);
      confettiCx.rotate(p.rot);
      confettiCx.scale(1, Math.abs(Math.cos(p.flip)) * 0.9 + 0.1);
      confettiCx.globalAlpha = p.o;
      confettiCx.fillStyle = p.c;
      confettiCx.fillRect(-p.w / 2, -p.h / 2, p.w, p.h);
      confettiCx.restore();
    });
    if (confettiPieces.length) requestAnimationFrame(confettiTick57);
    else {
      confettiRunning = false;
      confettiCx.clearRect(0, 0, W, H);
    }
  }
  window.__confetti57 = function () {
    var W = window.innerWidth;
    for (var i = 0; i < 90; i++) {
      confettiPieces.push({
        x: Math.random() * W,
        y: -20 - Math.random() * window.innerHeight * 0.35,
        w: 6 + Math.random() * 7,
        h: 10 + Math.random() * 14,
        vy: 2.2 + Math.random() * 3.2,
        vx: -0.6 + Math.random() * 1.2,
        rot: Math.random() * Math.PI,
        rotV: -0.08 + Math.random() * 0.16,
        flip: Math.random() * Math.PI,
        flipV: 0.06 + Math.random() * 0.14,
        sway: Math.random() * Math.PI * 2,
        swayV: 0.02 + Math.random() * 0.05,
        o: 0.75 + Math.random() * 0.25,
        c: CONFETTI_COLORS[i % CONFETTI_COLORS.length]
      });
    }
    if (!confettiRunning) {
      confettiRunning = true;
      requestAnimationFrame(confettiTick57);
    }
  };
"""
idx = s.rindex("})();")
s = s[:idx] + confetti_js + s[idx:]

(here / "naiwa-lesson-57.html").write_text(s, encoding="utf-8")
print("source built", len(s))

three = (here.parent / "lesson-20261217-naiwa-lesson-12"
         / "three.module.js").read_text(encoding="utf-8")
three = three.replace("\nexport {", "\nconst THREE = {", 1)
assert "export {" not in three
single = s.replace(
    "import * as THREE from './three.module.js'; // 同仓库本地库，微信里不依赖外网CDN",
    "// three.js r160 内嵌（单文件版，零外网依赖，微信里能打开）\n" + three, 1)
assert "./three.module.js" not in single and "importmap" not in single
assert not re.search(r'<script[^>]+src="https?://', single)
(here / "naiwa-3d-57.html").write_text(single, encoding="utf-8")
print("single built", len(single))
