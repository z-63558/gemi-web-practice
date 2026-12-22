import pathlib, re, shutil
here = pathlib.Path(__file__).parent
prev = here.parent / "lesson-20261222-naiwa-lesson-60"
# 第61版：用户2026-12-22 17:02批评帽子不用心，要求去
# GitHub学习建模再做、不着急。学习笔记 hat-study-notes.md。
# 重做：圆顶剖面扫掠+折垂、lathe圆润毛边带、sheen绒毛
# 材质、毛球垂到毛边下方。交付前截图自查。
s = (prev / "naiwa-lesson-60.html").read_text(encoding="utf-8")
shutil.copyfile(prev / "naiwa_blender.py", here / "naiwa_blender.py")

start = s.index("// 第59版圣诞帽")
end = s.index("frog.add(hat55);") + len("frog.add(hat55);")
hat = """// 第61版圣诞帽（学习后重做，照3D参考图）：
// 圆顶帽身、长尖右折垂下、厚圆润毛边带、大毛球垂尖。
const hat55 = new THREE.Group();
{
  const red61 = new THREE.MeshPhysicalMaterial({
    color: 0xd92323, roughness: 0.78, metalness: 0,
    sheen: 0.6, sheenRoughness: 0.7,
    sheenColor: new THREE.Color(0xff8a7a) });
  const fur61 = new THREE.MeshPhysicalMaterial({
    color: 0xf7f3ec, roughness: 0.95, metalness: 0,
    sheen: 1.0, sheenRoughness: 0.55,
    sheenColor: new THREE.Color(0xffffff) });

  // 帽身：中心线圆顶上升后向右折垂，半径剖面先饱满后收细
  const curve61 = new THREE.CatmullRomCurve3([
    new THREE.Vector3(0.00, 0.04, 0),
    new THREE.Vector3(0.00, 0.20, 0),
    new THREE.Vector3(0.02, 0.34, 0),
    new THREE.Vector3(0.08, 0.45, 0),
    new THREE.Vector3(0.19, 0.52, 0),
    new THREE.Vector3(0.32, 0.53, 0),
    new THREE.Vector3(0.43, 0.46, 0),
    new THREE.Vector3(0.50, 0.33, 0),
    new THREE.Vector3(0.53, 0.19, 0),
    new THREE.Vector3(0.54, 0.09, 0),
  ]);
  const radius61 = (t) =>
    0.405 * Math.pow(1 - t, 0.55) + 0.014;
  const SEG61 = 80, RING61 = 64;
  const pos61 = [], idx61 = [];
  let normal61 = new THREE.Vector3(0, 0, 1);
  for (let i = 0; i <= SEG61; i++) {
    const t = i / SEG61;
    const c = curve61.getPoint(t);
    const tan = curve61.getTangent(t).normalize();
    normal61 = normal61.clone()
      .addScaledVector(tan, -normal61.dot(tan)).normalize();
    const bin61 = new THREE.Vector3().crossVectors(tan, normal61);
    const r = radius61(t);
    for (let j = 0; j <= RING61; j++) {
      const a = j / RING61 * Math.PI * 2;
      const foldAmp = 0.040 * Math.exp(-Math.pow((t - 0.58) / 0.20, 2))
        + 0.010;
      const rr = r * (1 + foldAmp * Math.sin(a * 6 + t * 5));
      const off = normal61.clone().multiplyScalar(Math.cos(a) * rr)
        .addScaledVector(bin61, Math.sin(a) * rr);
      pos61.push(c.x + off.x, c.y + off.y, (c.z + off.z) * 1.04);
    }
  }
  for (let i = 0; i < SEG61; i++) for (let j = 0; j < RING61; j++) {
    const a = i * (RING61 + 1) + j, b = a + RING61 + 1;
    idx61.push(a, a + 1, b, b, a + 1, b + 1);
  }
  const crownGeo61 = new THREE.BufferGeometry();
  crownGeo61.setAttribute('position',
    new THREE.Float32BufferAttribute(pos61, 3));
  crownGeo61.setIndex(idx61);
  crownGeo61.computeVertexNormals();
  hat55.add(new THREE.Mesh(crownGeo61, red61));

  // 毛边带：lathe 圆润剖面，上下收圆，厚实贴头
  const cuffPts61 = [
    [0.360, -0.115], [0.415, -0.095], [0.445, -0.045],
    [0.452, 0.015], [0.440, 0.075], [0.410, 0.120],
    [0.365, 0.150],
  ].map(([r, y]) => new THREE.Vector2(r, y));
  const cuffGeo61 = new THREE.LatheGeometry(cuffPts61, 72);
  {
    const p = cuffGeo61.attributes.position;
    for (let i = 0; i < p.count; i++) {
      const x = p.getX(i), y = p.getY(i), z = p.getZ(i);
      const a = Math.atan2(z, x);
      const bump = 1 + 0.010 * Math.sin(a * 40 + y * 46)
        + 0.007 * Math.sin(a * 67 - y * 30);
      p.setX(i, x * bump);
      p.setZ(i, z * bump * 1.05);
    }
    cuffGeo61.computeVertexNormals();
  }
  hat55.add(new THREE.Mesh(cuffGeo61, fur61));

  // 毛球：垂尖末端，光滑微起伏+sheen
  const pomGeo61 = new THREE.SphereGeometry(0.105, 48, 36);
  {
    const p = pomGeo61.attributes.position;
    for (let i = 0; i < p.count; i++) {
      const v = new THREE.Vector3(p.getX(i), p.getY(i), p.getZ(i));
      const bump = 1 + 0.035 * Math.sin(v.x * 95)
        * Math.sin(v.y * 85) * Math.sin(v.z * 90);
      v.multiplyScalar(bump);
      p.setXYZ(i, v.x, v.y, v.z);
    }
    pomGeo61.computeVertexNormals();
  }
  const pom61 = new THREE.Mesh(pomGeo61, fur61);
  pom61.position.set(0.545, 0.005, 0);
  hat55.add(pom61);
}
hat55.scale.setScalar(0.90);
hat55.position.set(0.00, 1.155, 0.180);
hat55.rotation.z = -0.04;
hat55.rotation.x = -0.03;
frog.add(hat55);"""
s = s[:start] + hat + s[end:]

(here / "naiwa-lesson-61.html").write_text(s, encoding="utf-8")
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
(here / "naiwa-3d-61.html").write_text(single, encoding="utf-8")
print("single built", len(single))
