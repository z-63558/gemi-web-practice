import pathlib, re, shutil
here = pathlib.Path(__file__).parent
prev = here.parent / "lesson-20261222-naiwa-lesson-54"
# 第55版：子俊张 2026-12-22 16:22，第一个页面奶蛙头上
# 加圣诞帽。红帽身（弯尖）+白毛边+白毛球，斜戴头顶，
# 跟着奶蛙一起笑/拉伸/旋转。含第54版第一次点任何
# 地方放音乐。其他全不动。
s = (prev / "naiwa-lesson-54.html").read_text(encoding="utf-8")
shutil.copyfile(prev / "naiwa_blender.py", here / "naiwa_blender.py")

hat = """
// 第55版圣诞帽：红帽身弯尖+白毛边+白毛球，斜戴头顶
// 头顶约 y=1.41、中心 z≈0.17，帽檐压在 y≈1.24 处
const hat55 = new THREE.Group();
{
  const red55 = new THREE.MeshStandardMaterial({
    color: 0xd7263d, roughness: 0.92, metalness: 0 });
  const white55 = new THREE.MeshStandardMaterial({
    color: 0xffffff, roughness: 0.98, metalness: 0 });
  // 帽身：弯曲的锥（lathe 轮廓，尖往一侧倒）
  const pts55 = [];
  for (let i = 0; i <= 20; i++) {
    const t = i / 20;
    pts55.push(new THREE.Vector2(
      Math.max(0.012, 0.37 * Math.pow(1 - t, 0.82)),
      t * 0.66));
  }
  const cone55 = new THREE.Mesh(
    new THREE.LatheGeometry(pts55, 48), red55);
  cone55.position.y = 0.02;
  cone55.rotation.z = -0.30; // 帽尖往右倒
  hat55.add(cone55);
  // 白毛边
  const brim55 = new THREE.Mesh(
    new THREE.TorusGeometry(0.345, 0.088, 24, 56), white55);
  brim55.rotation.x = Math.PI / 2;
  brim55.scale.set(1, 1, 0.72);
  hat55.add(brim55);
  // 白毛球（帽尖处）
  const pom55 = new THREE.Mesh(
    new THREE.SphereGeometry(0.115, 32, 24), white55);
  pom55.position.set(0.20, 0.65, 0);
  hat55.add(pom55);
}
hat55.position.set(0.06, 1.235, 0.165);
hat55.rotation.z = -0.16; // 斜戴
hat55.rotation.x = -0.06;
frog.add(hat55);
"""
old = "frog.add(mouth);"
assert s.count(old) == 1
s = s.replace(old, old + "\n" + hat, 1)

(here / "naiwa-lesson-55.html").write_text(s, encoding="utf-8")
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
(here / "naiwa-3d-55.html").write_text(single, encoding="utf-8")
print("single built", len(single))
