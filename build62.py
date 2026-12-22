import pathlib, re, shutil
here = pathlib.Path(__file__).parent
prev = here.parent / "lesson-20261222-naiwa-lesson-61"
# 第62版：61版截图自查不过（帽尖短钝、帽口窄坐得高、
# 毛边薄、塑料感），不交付，继续改：
# 帽口加宽压低包头、毛边加厚、帽尖拉长垂细、
# 毛球加大下垂、布料/绒毛程序纹理去塑料感。
s = (prev / "naiwa-lesson-61.html").read_text(encoding="utf-8")
shutil.copyfile(prev / "naiwa_blender.py", here / "naiwa_blender.py")

start = s.index("// 第61版圣诞帽")
end = s.index("frog.add(hat55);") + len("frog.add(hat55);")
hat = """// 第62版圣诞帽（61版自查不过后重做）：宽帽口包头、
// 长细垂尖、厚毛边、布料/绒毛纹理。
const hat55 = new THREE.Group();
{
  // 程序纹理：红布细织纹 + 白绒毛噪点（去塑料感）
  function fabricTex62(base, fleck, n, size) {
    const cv = document.createElement('canvas');
    cv.width = cv.height = 256;
    const cx = cv.getContext('2d');
    cx.fillStyle = base; cx.fillRect(0, 0, 256, 256);
    cx.fillStyle = fleck;
    for (let i = 0; i < n; i++) {
      cx.globalAlpha = 0.05 + Math.random() * 0.16;
      cx.fillRect(Math.random() * 256, Math.random() * 256,
        size * (0.5 + Math.random()), size * 0.35);
    }
    cx.globalAlpha = 1;
    const tex = new THREE.CanvasTexture(cv);
    tex.wrapS = tex.wrapT = THREE.RepeatWrapping;
    tex.repeat.set(6, 3);
    return tex;
  }
  const redTex62 = fabricTex62('#d92323', '#8f0f18', 5200, 3);
  const furTex62 = fabricTex62('#f7f3ec', '#cfc8ba', 9000, 2.4);
  const red62 = new THREE.MeshPhysicalMaterial({
    map: redTex62, bumpMap: redTex62, bumpScale: 0.6,
    roughness: 0.86, metalness: 0,
    sheen: 0.7, sheenRoughness: 0.65,
    sheenColor: new THREE.Color(0xff8a7a) });
  const fur62 = new THREE.MeshPhysicalMaterial({
    map: furTex62, bumpMap: furTex62, bumpScale: 1.4,
    roughness: 1.0, metalness: 0,
    sheen: 1.0, sheenRoughness: 0.5,
    sheenColor: new THREE.Color(0xffffff) });

  // 帽身：宽帽口圆顶，长尖右折细垂到毛边下方
  const curve62 = new THREE.CatmullRomCurve3([
    new THREE.Vector3(0.00, 0.00, 0),
    new THREE.Vector3(0.00, 0.18, 0),
    new THREE.Vector3(0.02, 0.32, 0),
    new THREE.Vector3(0.09, 0.43, 0),
    new THREE.Vector3(0.21, 0.50, 0),
    new THREE.Vector3(0.35, 0.50, 0),
    new THREE.Vector3(0.46, 0.42, 0),
    new THREE.Vector3(0.53, 0.27, 0),
    new THREE.Vector3(0.56, 0.10, 0),
    new THREE.Vector3(0.57, -0.04, 0),
  ]);
  const radius62 = (t) =>
    0.465 * Math.pow(1 - t, 0.72) + 0.012;
  const SEG62 = 88, RING62 = 64;
  const pos62 = [], uv62 = [], idx62 = [];
  let normal62 = new THREE.Vector3(0, 0, 1);
  for (let i = 0; i <= SEG62; i++) {
    const t = i / SEG62;
    const c = curve62.getPoint(t);
    const tan = curve62.getTangent(t).normalize();
    normal62 = normal62.clone()
      .addScaledVector(tan, -normal62.dot(tan)).normalize();
    const bin62 = new THREE.Vector3().crossVectors(tan, normal62);
    const r = radius62(t);
    for (let j = 0; j <= RING62; j++) {
      const a = j / RING62 * Math.PI * 2;
      const foldAmp = 0.055 * Math.exp(-Math.pow((t - 0.60) / 0.18, 2))
        + 0.016;
      const rr = r * (1 + foldAmp * Math.sin(a * 7 + t * 6));
      const off = normal62.clone().multiplyScalar(Math.cos(a) * rr)
        .addScaledVector(bin62, Math.sin(a) * rr);
      pos62.push(c.x + off.x, c.y + off.y, (c.z + off.z) * 1.05);
      uv62.push(j / RING62, t);
    }
  }
  for (let i = 0; i < SEG62; i++) for (let j = 0; j < RING62; j++) {
    const a = i * (RING62 + 1) + j, b = a + RING62 + 1;
    idx62.push(a, a + 1, b, b, a + 1, b + 1);
  }
  const crownGeo62 = new THREE.BufferGeometry();
  crownGeo62.setAttribute('position',
    new THREE.Float32BufferAttribute(pos62, 3));
  crownGeo62.setAttribute('uv',
    new THREE.Float32BufferAttribute(uv62, 2));
  crownGeo62.setIndex(idx62);
  crownGeo62.computeVertexNormals();
  hat55.add(new THREE.Mesh(crownGeo62, red62));

  // 厚毛边带：宽口圆润剖面，整圈包住头顶
  const cuffPts62 = [
    [0.395, -0.150], [0.465, -0.125], [0.500, -0.060],
    [0.508, 0.020], [0.492, 0.095], [0.450, 0.145],
    [0.400, 0.175],
  ].map(([r, y]) => new THREE.Vector2(r, y));
  const cuffGeo62 = new THREE.LatheGeometry(cuffPts62, 80);
  {
    const p = cuffGeo62.attributes.position;
    for (let i = 0; i < p.count; i++) {
      const x = p.getX(i), y = p.getY(i), z = p.getZ(i);
      const a = Math.atan2(z, x);
      const bump = 1 + 0.014 * Math.sin(a * 44 + y * 52)
        + 0.009 * Math.sin(a * 73 - y * 34);
      p.setX(i, x * bump);
      p.setZ(i, z * bump * 1.06);
    }
    cuffGeo62.computeVertexNormals();
  }
  hat55.add(new THREE.Mesh(cuffGeo62, fur62));

  // 大毛球：垂尖末端，毛边下方
  const pomGeo62 = new THREE.SphereGeometry(0.125, 48, 36);
  {
    const p = pomGeo62.attributes.position;
    for (let i = 0; i < p.count; i++) {
      const v = new THREE.Vector3(p.getX(i), p.getY(i), p.getZ(i));
      const bump = 1 + 0.045 * Math.sin(v.x * 95)
        * Math.sin(v.y * 85) * Math.sin(v.z * 90);
      v.multiplyScalar(bump);
      p.setXYZ(i, v.x, v.y, v.z);
    }
    pomGeo62.computeVertexNormals();
  }
  const pom62 = new THREE.Mesh(pomGeo62, fur62);
  pom62.position.set(0.575, -0.145, 0);
  hat55.add(pom62);
}
hat55.scale.setScalar(0.92);
hat55.position.set(-0.02, 1.125, 0.180);
hat55.rotation.z = -0.035;
hat55.rotation.x = -0.03;
frog.add(hat55);"""
s = s[:start] + hat + s[end:]

(here / "naiwa-lesson-62.html").write_text(s, encoding="utf-8")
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
(here / "naiwa-3d-62.html").write_text(single, encoding="utf-8")
print("single built", len(single))
