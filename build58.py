import pathlib, re, shutil
here = pathlib.Path(__file__).parent
prev = here.parent / "lesson-20261222-naiwa-lesson-57"
# 第58版：子俊张 2026-12-22 16:49 要求推倒重做圣诞帽，
# 照网上3D圣诞帽图片的样子做（参考图 santa-hat-reference.jpg，
# Superhive 3D Santa hat 渲染图）。参考图特征：
# 圆顶帽身像帽子一样罩住头、长帽尖在右侧折下来垂到
# 毛边下方、大毛球在垂下的尖端、厚宽的毛边带。
s = (prev / "naiwa-lesson-57.html").read_text(encoding="utf-8")
shutil.copyfile(prev / "naiwa_blender.py", here / "naiwa_blender.py")

start = s.index("// 第57版圣诞帽")
end = s.index("frog.add(hat55);") + len("frog.add(hat55);")
hat = """// 第58版圣诞帽（照3D参考图重做）：圆顶罩头+长尖右侧
// 折垂+大毛球+厚毛边带。头顶 y=1.41，帽檐压 y≈1.17。
const hat55 = new THREE.Group();
{
  const red58 = new THREE.MeshStandardMaterial({
    color: 0xd92323, roughness: 0.82, metalness: 0 });
  const fur58 = new THREE.MeshStandardMaterial({
    color: 0xf5f1ea, roughness: 1.0, metalness: 0 });

  // 帽身：沿弯曲中心线扫掠，半径从帽口到帽尖收细。
  // 中心线先圆顶上升，再向右折下垂（参考图长尖垂落）。
  const curve58 = new THREE.CatmullRomCurve3([
    new THREE.Vector3(0.00, 0.02, 0),
    new THREE.Vector3(0.00, 0.20, 0),
    new THREE.Vector3(0.03, 0.36, 0),
    new THREE.Vector3(0.13, 0.47, 0),
    new THREE.Vector3(0.28, 0.50, 0),
    new THREE.Vector3(0.41, 0.43, 0),
    new THREE.Vector3(0.48, 0.28, 0),
    new THREE.Vector3(0.50, 0.10, 0),
    new THREE.Vector3(0.50, -0.06, 0),
  ]);
  const radius58 = (t) =>
    0.365 * Math.pow(1 - t, 0.62) + 0.018;
  const SEG58 = 64, RING58 = 56;
  const pos58 = [], idx58 = [];
  let normal58 = new THREE.Vector3(0, 0, 1);
  for (let i = 0; i <= SEG58; i++) {
    const t = i / SEG58;
    const c = curve58.getPoint(t);
    const tan = curve58.getTangent(t).normalize();
    normal58 = normal58.clone()
      .addScaledVector(tan, -normal58.dot(tan)).normalize();
    const bin58 = new THREE.Vector3().crossVectors(tan, normal58);
    const r = radius58(t);
    for (let j = 0; j <= RING58; j++) {
      const a = j / RING58 * Math.PI * 2;
      // 布料褶皱：折弯处（t≈0.55）褶皱最深
      const foldAmp = 0.035 * Math.exp(-Math.pow((t - 0.55) / 0.22, 2))
        + 0.012;
      const rr = r * (1 + foldAmp * Math.sin(a * 6 + t * 5));
      const off = normal58.clone().multiplyScalar(Math.cos(a) * rr)
        .addScaledVector(bin58, Math.sin(a) * rr);
      pos58.push(c.x + off.x, c.y + off.y,
        (c.z + off.z) * 1.04);
    }
  }
  for (let i = 0; i < SEG58; i++) for (let j = 0; j < RING58; j++) {
    const a = i * (RING58 + 1) + j, b = a + RING58 + 1;
    idx58.push(a, a + 1, b, b, a + 1, b + 1);
  }
  const crownGeo58 = new THREE.BufferGeometry();
  crownGeo58.setAttribute('position',
    new THREE.Float32BufferAttribute(pos58, 3));
  crownGeo58.setIndex(idx58);
  crownGeo58.computeVertexNormals();
  hat55.add(new THREE.Mesh(crownGeo58, red58));

  // 厚毛边带：宽带圆筒（参考图毛边很厚）+ 一圈毛球簇
  const cuff58 = new THREE.Mesh(
    new THREE.CylinderGeometry(0.355, 0.375, 0.185, 64, 1, true),
    fur58);
  cuff58.position.y = 0.045;
  cuff58.scale.set(1, 1, 1.05);
  hat55.add(cuff58);
  for (let ring = 0; ring < 3; ring++) {
    const yy = -0.035 + ring * 0.075;
    const baseR = 0.368 - ring * 0.010;
    const n = 44;
    for (let i = 0; i < n; i++) {
      const a = (i + ring * 0.5) / n * Math.PI * 2;
      const puff = new THREE.Mesh(
        new THREE.SphereGeometry(
          0.052 + 0.018 * Math.abs(Math.sin(i * 7.31 + ring)), 12, 9),
        fur58);
      puff.position.set(Math.cos(a) * baseR,
        yy + 0.016 * Math.sin(i * 5.77 + ring * 2),
        Math.sin(a) * baseR * 1.05);
      hat55.add(puff);
    }
  }
  // 大毛球：垂下帽尖的末端（参考图毛球在毛边下方）
  const pomC58 = new THREE.Vector3(0.50, -0.16, 0);
  const pomCore58 = new THREE.Mesh(
    new THREE.SphereGeometry(0.095, 28, 20), fur58);
  pomCore58.position.copy(pomC58);
  hat55.add(pomCore58);
  for (let i = 0; i < 26; i++) {
    const th = i * 2.39996, ph = Math.acos(1 - 2 * (i + 0.5) / 26);
    const puff = new THREE.Mesh(
      new THREE.SphereGeometry(0.062, 12, 9), fur58);
    puff.position.set(
      pomC58.x + 0.070 * Math.sin(ph) * Math.cos(th),
      pomC58.y + 0.070 * Math.cos(ph),
      pomC58.z + 0.070 * Math.sin(ph) * Math.sin(th));
    hat55.add(puff);
  }
}
hat55.position.set(-0.02, 1.175, 0.180);
hat55.rotation.z = -0.045;
hat55.rotation.x = -0.035;
frog.add(hat55);"""
s = s[:start] + hat + s[end:]

(here / "naiwa-lesson-58.html").write_text(s, encoding="utf-8")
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
(here / "naiwa-3d-58.html").write_text(single, encoding="utf-8")
print("single built", len(single))
