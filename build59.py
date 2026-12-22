import pathlib, re, shutil
here = pathlib.Path(__file__).parent
prev = here.parent / "lesson-20261222-naiwa-lesson-58"
# 第59版：子俊张 2026-12-22 16:54：帽子做得太大了，
# 白色毛边小球簇看得密集恐惧症。改：帽子整体缩小约22%，
# 毛边/毛球去掉小球簇，改光滑毛边带+光滑毛球
# （表面微起伏表现毛感，不再一颗颗小球）。
s = (prev / "naiwa-lesson-58.html").read_text(encoding="utf-8")
shutil.copyfile(prev / "naiwa_blender.py", here / "naiwa_blender.py")

start = s.index("// 第58版圣诞帽")
end = s.index("frog.add(hat55);") + len("frog.add(hat55);")
hat = """// 第59版圣诞帽：缩小+光滑毛边（去掉小球簇）
// 照参考图：圆顶罩头、长尖右侧折垂、毛球在垂尖、厚毛边。
const hat55 = new THREE.Group();
{
  const red59 = new THREE.MeshStandardMaterial({
    color: 0xd92323, roughness: 0.82, metalness: 0 });
  const fur59 = new THREE.MeshStandardMaterial({
    color: 0xf7f3ec, roughness: 1.0, metalness: 0 });

  // 帽身沿弯曲中心线扫掠（同第58版造型，整体再缩放）
  const curve59 = new THREE.CatmullRomCurve3([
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
  const radius59 = (t) => 0.365 * Math.pow(1 - t, 0.62) + 0.018;
  const SEG59 = 64, RING59 = 56;
  const pos59 = [], idx59 = [];
  let normal59 = new THREE.Vector3(0, 0, 1);
  for (let i = 0; i <= SEG59; i++) {
    const t = i / SEG59;
    const c = curve59.getPoint(t);
    const tan = curve59.getTangent(t).normalize();
    normal59 = normal59.clone()
      .addScaledVector(tan, -normal59.dot(tan)).normalize();
    const bin59 = new THREE.Vector3().crossVectors(tan, normal59);
    const r = radius59(t);
    for (let j = 0; j <= RING59; j++) {
      const a = j / RING59 * Math.PI * 2;
      const foldAmp = 0.035 * Math.exp(-Math.pow((t - 0.55) / 0.22, 2))
        + 0.012;
      const rr = r * (1 + foldAmp * Math.sin(a * 6 + t * 5));
      const off = normal59.clone().multiplyScalar(Math.cos(a) * rr)
        .addScaledVector(bin59, Math.sin(a) * rr);
      pos59.push(c.x + off.x, c.y + off.y, (c.z + off.z) * 1.04);
    }
  }
  for (let i = 0; i < SEG59; i++) for (let j = 0; j < RING59; j++) {
    const a = i * (RING59 + 1) + j, b = a + RING59 + 1;
    idx59.push(a, a + 1, b, b, a + 1, b + 1);
  }
  const crownGeo59 = new THREE.BufferGeometry();
  crownGeo59.setAttribute('position',
    new THREE.Float32BufferAttribute(pos59, 3));
  crownGeo59.setIndex(idx59);
  crownGeo59.computeVertexNormals();
  hat55.add(new THREE.Mesh(crownGeo59, red59));

  // 光滑厚毛边带：圆筒+上下圆边，表面只有细微起伏
  const cuffGeo59 = new THREE.CylinderGeometry(
    0.352, 0.372, 0.175, 72, 6, true);
  {
    const p = cuffGeo59.attributes.position;
    for (let i = 0; i < p.count; i++) {
      const x = p.getX(i), y = p.getY(i), z = p.getZ(i);
      const a = Math.atan2(z, x);
      const bump = 1 + 0.012 * Math.sin(a * 36 + y * 40)
        + 0.008 * Math.sin(a * 61 - y * 25);
      p.setX(i, x * bump);
      p.setZ(i, z * bump * 1.05);
    }
    cuffGeo59.computeVertexNormals();
  }
  const cuff59 = new THREE.Mesh(cuffGeo59, fur59);
  cuff59.position.y = 0.045;
  hat55.add(cuff59);
  for (const [ry, rr] of [[0.132, 0.352], [-0.042, 0.372]]) {
    const edge59 = new THREE.Mesh(
      new THREE.TorusGeometry(rr, 0.030, 18, 72), fur59);
    edge59.rotation.x = Math.PI / 2;
    edge59.scale.set(1, 1.05, 1);
    edge59.position.y = ry;
    hat55.add(edge59);
  }
  // 光滑毛球：单球微起伏
  const pomGeo59 = new THREE.SphereGeometry(0.118, 48, 36);
  {
    const p = pomGeo59.attributes.position;
    for (let i = 0; i < p.count; i++) {
      const v = new THREE.Vector3(p.getX(i), p.getY(i), p.getZ(i));
      const bump = 1 + 0.030 * Math.sin(v.x * 90)
        * Math.sin(v.y * 80) * Math.sin(v.z * 85);
      v.multiplyScalar(bump);
      p.setXYZ(i, v.x, v.y, v.z);
    }
    pomGeo59.computeVertexNormals();
  }
  const pom59 = new THREE.Mesh(pomGeo59, fur59);
  pom59.position.set(0.50, -0.155, 0);
  hat55.add(pom59);
}
hat55.scale.setScalar(0.78); // 第59版：整体缩小
hat55.position.set(0.02, 1.205, 0.180);
hat55.rotation.z = -0.045;
hat55.rotation.x = -0.035;
frog.add(hat55);"""
s = s[:start] + hat + s[end:]

(here / "naiwa-lesson-59.html").write_text(s, encoding="utf-8")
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
(here / "naiwa-3d-59.html").write_text(single, encoding="utf-8")
print("single built", len(single))
