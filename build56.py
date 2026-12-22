import pathlib, re, shutil
here = pathlib.Path(__file__).parent
prev = here.parent / "lesson-20261222-naiwa-lesson-55"
# 第56版：子俊张 2026-12-22 16:29 反馈三处：
# 1) 圣诞帽再真实一点；2) 加帽后模型变高，往下移一点
# 让奶蛙刚好在点击次数下面；3) 音乐没有声音，优化。
s = (prev / "naiwa-lesson-55.html").read_text(encoding="utf-8")
shutil.copyfile(prev / "naiwa_blender.py", here / "naiwa_blender.py")

# --- 2) 整体下移：upFrac 0.05 -> -0.01（下移6%屏高）---
old = "const VIEW49 = { upFrac: 0.05 };"
assert s.count(old) == 1
s = s.replace(old, "const VIEW49 = { upFrac: -0.01 }; // 第56版加帽后下移", 1)

# --- 1) 圣诞帽做真实：布料褶皱帽身+毛茸茸毛边毛球 ---
start = s.index("// 第55版圣诞帽")
end = s.index("frog.add(hat55);") + len("frog.add(hat55);")
hat = """// 第56版圣诞帽（真实化）：布料褶皱帽身+毛茸毛边/毛球
// 头顶约 y=1.41、中心 z≈0.17，帽檐压在 y≈1.24 处
const hat55 = new THREE.Group();
{
  const red55 = new THREE.MeshStandardMaterial({
    color: 0xc81e2b, roughness: 0.96, metalness: 0 });
  const white55 = new THREE.MeshStandardMaterial({
    color: 0xfdfbf7, roughness: 1.0, metalness: 0 });
  // 帽身：弯尖轮廓 + 绕圈褶皱起伏（布料感）
  const pts55 = [];
  for (let i = 0; i <= 24; i++) {
    const t = i / 24;
    pts55.push(new THREE.Vector2(
      Math.max(0.012, 0.375 * Math.pow(1 - t, 0.80)
        * (1 + 0.05 * Math.sin(t * 9.0))),
      t * 0.68));
  }
  const coneGeo55 = new THREE.LatheGeometry(pts55, 72);
  {
    const p = coneGeo55.attributes.position;
    for (let i = 0; i < p.count; i++) {
      const x = p.getX(i), y = p.getY(i), z = p.getZ(i);
      const ang = Math.atan2(z, x);
      const t = Math.min(1, y / 0.68);
      // 纵向褶皱：越靠帽檐越明显，帽尖收拢
      const fold = 1 + 0.055 * Math.sin(ang * 7 + t * 2.2)
        * (1 - t * 0.75);
      p.setX(i, x * fold);
      p.setZ(i, z * fold);
    }
    coneGeo55.computeVertexNormals();
  }
  const cone55 = new THREE.Mesh(coneGeo55, red55);
  cone55.position.y = 0.01;
  cone55.rotation.z = -0.34; // 帽尖往右倒
  hat55.add(cone55);
  // 毛边：一圈小毛球簇，毛茸茸不光滑
  const brimCore55 = new THREE.Mesh(
    new THREE.TorusGeometry(0.335, 0.072, 20, 56), white55);
  brimCore55.rotation.x = Math.PI / 2;
  brimCore55.scale.set(1, 1, 0.75);
  hat55.add(brimCore55);
  for (let i = 0; i < 42; i++) {
    const a = i / 42 * Math.PI * 2;
    const r = 0.335 + 0.035 * Math.sin(i * 12.9898);
    const puff = new THREE.Mesh(
      new THREE.SphereGeometry(
        0.052 + 0.020 * Math.abs(Math.sin(i * 7.31)), 14, 10),
      white55);
    puff.position.set(Math.cos(a) * r,
      0.028 * Math.sin(i * 5.77), Math.sin(a) * r * 0.92);
    hat55.add(puff);
  }
  // 毛球：一簇小球蓬松
  const pomC = new THREE.Vector3(0.215, 0.655, 0);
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
hat55.position.set(0.06, 1.235, 0.165);
hat55.rotation.z = -0.16; // 斜戴
hat55.rotation.x = -0.06;
frog.add(hat55);"""
s = s[:start] + hat + s[end:]

# --- 3) 音乐没声音优化 ---
# a) 试听预加载，点下就能响（不用等联网缓冲）
old = 'loop preload="none"></audio>\n<audio id="audio52"'
assert s.count(old) == 1
s = s.replace(old, 'loop preload="auto"></audio>\n<audio id="audio52"', 1)
# b) 首点改在 pointerup+click 双保险（iOS 对 pointerdown
#    放行不稳），且先唤醒 AudioContext 再播；
#    播放被拒时不消耗首点，下一次点再试。
old = """  // 第54版：第一次点页面任何地方就开始放音乐（只一次）
  var firstTap54 = false;
  document.addEventListener('pointerdown', function () {
    if (firstTap54) return;
    firstTap54 = true;
    if (active.paused) {
      ensureGain51(active);
      var p = active.play();
      if (p && p.catch) p.catch(function () { setPlaying(false); });
    }
  });"""
assert s.count(old) == 1
s = s.replace(old, """  // 第54/56版：第一次点页面任何地方就开始放音乐。
  // pointerup/click 双保险，先唤醒音频再播；被拒下次再试。
  var firstTap54 = false;
  function firstPlay56() {
    if (firstTap54 || !active.paused) return;
    ensureGain51(active);
    var go = function () {
      var p = active.play();
      if (p && p.then) p.then(function () { firstTap54 = true; })
        .catch(function () { setPlaying(false); });
      else firstTap54 = true;
    };
    if (ctx51 && ctx51.state === 'suspended')
      ctx51.resume().then(go).catch(go);
    else go();
  }
  document.addEventListener('pointerup', firstPlay56);
  document.addEventListener('click', firstPlay56);""", 1)
# c) 按钮点击同样先唤醒
old = """    if (active.paused) {
      ensureGain51(active);
      var p = active.play();
      if (p && p.catch) p.catch(function () { setPlaying(false); });
    } else {"""
assert s.count(old) == 1
s = s.replace(old, """    if (active.paused) {
      firstTap54 = true;
      ensureGain51(active);
      var goBtn = function () {
        var p = active.play();
        if (p && p.catch) p.catch(function () { setPlaying(false); });
      };
      if (ctx51 && ctx51.state === 'suspended')
        ctx51.resume().then(goBtn).catch(goBtn);
      else goBtn();
    } else {""", 1)

(here / "naiwa-lesson-56.html").write_text(s, encoding="utf-8")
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
(here / "naiwa-3d-56.html").write_text(single, encoding="utf-8")
print("single built", len(single))
