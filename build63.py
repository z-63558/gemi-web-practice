import pathlib, re, shutil
here = pathlib.Path(__file__).parent
prev = here.parent / "lesson-20261222-naiwa-lesson-62"
# 第63版：62自查剩余问题：帽尖粗短钝、毛球小贴头、
# 毛边无毛绒质感、帽身黏土感、帽口下沿过低擦眼。
# 改：帽子抬高一点、帽尖拉长收细、毛球加大外移、
# 毛边/毛球 shell 毛发层（多层半透明噪点壳）做绒毛边。
s = (prev / "naiwa-lesson-62.html").read_text(encoding="utf-8")
shutil.copyfile(prev / "naiwa_blender.py", here / "naiwa_blender.py")

start = s.index("// 第62版圣诞帽")
end = s.index("frog.add(hat55);") + len("frog.add(hat55);")
hat = """// 第63版圣诞帽：长细垂尖+shell绒毛+大毛球
const hat55 = new THREE.Group();
{
  function fabricTex63(base, fleck, n, size) {
    const cv = document.createElement('canvas');
    cv.width = cv.height = 256;
    const cx = cv.getContext('2d');
    cx.fillStyle = base; cx.fillRect(0, 0, 256, 256);
    cx.fillStyle = fleck;
    for (let i = 0; i < n; i++) {
      cx.globalAlpha = 0.06 + Math.random() * 0.20;
      cx.fillRect(Math.random() * 256, Math.random() * 256,
        size * (0.5 + Math.random()), size * 0.35);
    }
    cx.globalAlpha = 1;
    const tex = new THREE.CanvasTexture(cv);
    tex.wrapS = tex.wrapT = THREE.RepeatWrapping;
    tex.repeat.set(7, 3);
    return tex;
  }
  // shell 毛发 alpha 噪点图
  function furAlpha63() {
    const cv = document.createElement('canvas');
    cv.width = cv.height = 256;
    const cx = cv.getContext('2d');
    cx.fillStyle = '#000'; cx.fillRect(0, 0, 256, 256);
    cx.fillStyle = '#fff';
    for (let i = 0; i < 26000; i++) {
      cx.globalAlpha = 0.25 + Math.random() * 0.75;
      cx.fillRect(Math.random() * 256, Math.random() * 256,
        1.4, 2.6 + Math.random() * 3);
    }
    const tex = new THREE.CanvasTexture(cv);
    tex.wrapS = tex.wrapT = THREE.RepeatWrapping;
    tex.repeat.set(10, 4);
    return tex;
  }
  const redTex63 = fabricTex63('#d92323', '#8f0f18', 7000, 3);
  const furTex63 = fabricTex63('#f7f3ec', '#cfc8ba', 11000, 2.4);
  const furAlpha = furAlpha63();
  const red63 = new THREE.MeshPhysicalMaterial({
    map: redTex63, bumpMap: redTex63, bumpScale: 1.1,
    roughness: 0.88, metalness: 0,
    sheen: 0.8, sheenRoughness: 0.6,
    sheenColor: new THREE.Color(0xff8a7a) });
  const fur63 = new THREE.MeshPhysicalMaterial({
    map: furTex63, bumpMap: furTex63, bumpScale: 2.0,
    roughness: 1.0, metalness: 0,
    sheen: 1.0, sheenRoughness: 0.5,
    sheenColor: new THREE.Color(0xffffff) });

  // 帽身：帽尖拉长收细，垂到毛边下方更远
  const curve63 = new THREE.CatmullRomCurve3([
    new THREE.Vector3(0.00, 0.00, 0),
    new THREE.Vector3(0.00, 0.17, 0),
    new THREE.Vector3(0.02, 0.30, 0),
    new THREE.Vector3(0.09, 0.40, 0),
    new THREE.Vector3(0.21, 0.46, 0),
    new THREE.Vector3(0.35, 0.46, 0),
    new THREE.Vector3(0.47, 0.38, 0),
    new THREE.Vector3(0.55, 0.22, 0),
    new THREE.Vector3(0.59, 0.03, 0),
    new THREE.Vector3(0.60, -0.13, 0),
  ]);
  const radius63 = (t) =>
    0.460 * Math.pow(1 - t, 0.85) + 0.010;
  const SEG63 = 96, RING63 = 64;
  const pos63 = [], uv63 = [], idx63 = [];
  let normal63 = new THREE.Vector3(0, 0, 1);
  for (let i = 0; i <= SEG63; i++) {
    const t = i / SEG63;
    const c = curve63.getPoint(t);
    const tan = curve63.getTangent(t).normalize();
    normal63 = normal63.clone()
      .addScaledVector(tan, -normal63.dot(tan)).normalize();
    const bin63 = new THREE.Vector3().crossVectors(tan, normal63);
    const r = radius63(t);
    for (let j = 0; j <= RING63; j++) {
      const a = j / RING63 * Math.PI * 2;
      const foldAmp = 0.065 * Math.exp(-Math.pow((t - 0.62) / 0.16, 2))
        + 0.020;
      const rr = r * (1 + foldAmp * Math.sin(a * 7 + t * 7));
      const off = normal63.clone().multiplyScalar(Math.cos(a) * rr)
        .addScaledVector(bin63, Math.sin(a) * rr);
      pos63.push(c.x + off.x, c.y + off.y, (c.z + off.z) * 1.05);
      uv63.push(j / RING63, t);
    }
  }
  for (let i = 0; i < SEG63; i++) for (let j = 0; j < RING63; j++) {
    const a = i * (RING63 + 1) + j, b = a + RING63 + 1;
    idx63.push(a, a + 1, b, b, a + 1, b + 1);
  }
  const crownGeo63 = new THREE.BufferGeometry();
  crownGeo63.setAttribute('position',
    new THREE.Float32BufferAttribute(pos63, 3));
  crownGeo63.setAttribute('uv',
    new THREE.Float32BufferAttribute(uv63, 2));
  crownGeo63.setIndex(idx63);
  crownGeo63.computeVertexNormals();
  hat55.add(new THREE.Mesh(crownGeo63, red63));

  // 厚毛边带 + shell 毛发层（绒毛边缘）
  const cuffPts63 = [
    [0.395, -0.145], [0.462, -0.120], [0.496, -0.055],
    [0.504, 0.020], [0.490, 0.090], [0.448, 0.140],
    [0.398, 0.170],
  ].map(([r, y]) => new THREE.Vector2(r, y));
  const cuffGeo63 = new THREE.LatheGeometry(cuffPts63, 80);
  {
    const p = cuffGeo63.attributes.position;
    for (let i = 0; i < p.count; i++) {
      const x = p.getX(i), y = p.getY(i), z = p.getZ(i);
      const a = Math.atan2(z, x);
      const bump = 1 + 0.016 * Math.sin(a * 44 + y * 52)
        + 0.010 * Math.sin(a * 73 - y * 34);
      p.setX(i, x * bump);
      p.setZ(i, z * bump * 1.06);
    }
    cuffGeo63.computeVertexNormals();
  }
  hat55.add(new THREE.Mesh(cuffGeo63, fur63));
  for (let shell = 1; shell <= 7; shell++) {
    const m = new THREE.Mesh(cuffGeo63, new THREE.MeshStandardMaterial({
      color: 0xfbf8f2, roughness: 1, transparent: true,
      opacity: 0.55 - shell * 0.055, alphaMap: furAlpha,
      alphaTest: 0.18, depthWrite: false }));
    const sc = 1 + shell * 0.011;
    m.scale.set(sc, 1 + shell * 0.010, sc);
    hat55.add(m);
  }

  // 大毛球 + shell 毛发
  const pomGeo63 = new THREE.SphereGeometry(0.145, 48, 36);
  {
    const p = pomGeo63.attributes.position;
    for (let i = 0; i < p.count; i++) {
      const v = new THREE.Vector3(p.getX(i), p.getY(i), p.getZ(i));
      const bump = 1 + 0.05 * Math.sin(v.x * 95)
        * Math.sin(v.y * 85) * Math.sin(v.z * 90);
      v.multiplyScalar(bump);
      p.setXYZ(i, v.x, v.y, v.z);
    }
    pomGeo63.computeVertexNormals();
  }
  const pom63 = new THREE.Mesh(pomGeo63, fur63);
  pom63.position.set(0.615, -0.235, 0);
  hat55.add(pom63);
  for (let shell = 1; shell <= 7; shell++) {
    const m = new THREE.Mesh(pomGeo63, new THREE.MeshStandardMaterial({
      color: 0xfbf8f2, roughness: 1, transparent: true,
      opacity: 0.55 - shell * 0.055, alphaMap: furAlpha,
      alphaTest: 0.18, depthWrite: false }));
    m.position.copy(pom63.position);
    m.scale.setScalar(1 + shell * 0.035);
    hat55.add(m);
  }
}
hat55.scale.setScalar(0.90);
hat55.position.set(-0.02, 1.175, 0.180);
hat55.rotation.z = -0.035;
hat55.rotation.x = -0.03;
frog.add(hat55);"""
s = s[:start] + hat + s[end:]

(here / "naiwa-lesson-63.html").write_text(s, encoding="utf-8")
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
(here / "naiwa-3d-63.html").write_text(single, encoding="utf-8")
print("single built", len(single))
