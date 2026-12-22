import pathlib, re, shutil
here = pathlib.Path(__file__).parent
prev = here.parent / "lesson-20261222-naiwa-lesson-63"
# 第64版：用户2026-12-22 22:51：帽子已经很好了，
# 没做到位的继续优化；拖拽感优化：模型固定原地、
# 可左右转动、拖哪哪变形、拖时模型不移动。
# 学习笔记 drag-study-notes.md（raycast抓取点+距离
# falloff局部顶点位移+弹簧弹回）。
s = (prev / "naiwa-lesson-63.html").read_text(encoding="utf-8")
shutil.copyfile(prev / "naiwa_blender.py", here / "naiwa_blender.py")

# ---- 帽子继续优化：帽尖更长、毛球离脸、绒毛更明显 ----
hat_repls = [
    ("new THREE.Vector3(0.59, 0.03, 0),\n    new THREE.Vector3(0.60, -0.13, 0),",
     "new THREE.Vector3(0.60, 0.01, 0),\n    new THREE.Vector3(0.62, -0.17, 0),"),
    ("pom63.position.set(0.615, -0.235, 0);",
     "pom63.position.set(0.645, -0.285, 0);"),
    ("opacity: 0.55 - shell * 0.055, alphaMap: furAlpha,\n      alphaTest: 0.18, depthWrite: false }));\n    const sc = 1 + shell * 0.011;",
     "opacity: 0.68 - shell * 0.065, alphaMap: furAlpha,\n      alphaTest: 0.14, depthWrite: false }));\n    const sc = 1 + shell * 0.014;"),
    ("map: redTex63, bumpMap: redTex63, bumpScale: 1.1,",
     "map: redTex63, bumpMap: redTex63, bumpScale: 1.8,"),
]
for old, new in hat_repls:
    assert s.count(old) == 1, old
    s = s.replace(old, new, 1)

# ---- 局部拖拽变形 ----
old_hit = """function hitBody(e) {
  const r = renderer.domElement.getBoundingClientRect();
  const ndc = new THREE.Vector2(
    ((e.clientX - r.left) / r.width) * 2 - 1,
    -((e.clientY - r.top) / r.height) * 2 + 1);
  raycaster.setFromCamera(ndc, camera);
  return raycaster.intersectObject(frog, true).length > 0;
}"""
new_hit = """function hitBody(e) {
  const r = renderer.domElement.getBoundingClientRect();
  const ndc = new THREE.Vector2(
    ((e.clientX - r.left) / r.width) * 2 - 1,
    -((e.clientY - r.top) / r.height) * 2 + 1);
  raycaster.setFromCamera(ndc, camera);
  const hits = raycaster.intersectObject(frog, true);
  return hits.length > 0 ? hits[0].point : null;
}
// 第64版局部软体拖拽：模型固定原地，拖哪哪变形。
// 抓取点周围顶点按距离 falloff 位移，远处不动；
// 松手弹簧弹回（硬度/阻尼滑杆控制）。
const deform64 = {
  meshes: [], grab: null, disp: new THREE.Vector3(),
  vel: new THREE.Vector3(), target: new THREE.Vector3(),
  active: false, dirty: false, R: 0.62,
};
{
  frog.updateMatrixWorld(true);
  const frogInv = new THREE.Matrix4().copy(frog.matrixWorld).invert();
  const seenGeo = new Set();
  frog.traverse((obj) => {
    if (!obj.isMesh || !obj.geometry.attributes.position) return;
    if (seenGeo.has(obj.geometry)) obj.geometry = obj.geometry.clone();
    seenGeo.add(obj.geometry);
    const rel = new THREE.Matrix4().multiplyMatrices(
      frogInv, obj.matrixWorld);
    const pos = obj.geometry.attributes.position;
    const orig = new Float32Array(pos.array);
    const local = new Float32Array(pos.count * 3);
    const v = new THREE.Vector3();
    for (let i = 0; i < pos.count; i++) {
      v.fromBufferAttribute(pos, i).applyMatrix4(rel);
      local[i * 3] = v.x; local[i * 3 + 1] = v.y; local[i * 3 + 2] = v.z;
    }
    deform64.meshes.push({
      mesh: obj, orig, local,
      invRel: new THREE.Matrix4().copy(rel).invert(),
    });
  });
}
const _v64 = new THREE.Vector3();
function applyDeform64() {
  const mag = deform64.disp.length();
  if (mag < 0.0004 && !deform64.dirty) return;
  deform64.dirty = mag >= 0.0004;
  const R = deform64.R, grab = deform64.grab;
  for (const item of deform64.meshes) {
    const pos = item.mesh.geometry.attributes.position;
    let touched = false;
    for (let i = 0; i < pos.count; i++) {
      const lx = item.local[i * 3], ly = item.local[i * 3 + 1],
        lz = item.local[i * 3 + 2];
      let w = 0;
      if (grab && mag >= 0.0004) {
        const d = Math.hypot(lx - grab.x, ly - grab.y, lz - grab.z);
        if (d < R) { const u = 1 - (d / R) * (d / R); w = u * u; }
      }
      if (w > 0) {
        _v64.set(lx + deform64.disp.x * w,
                 ly + deform64.disp.y * w,
                 lz + deform64.disp.z * w).applyMatrix4(item.invRel);
        pos.setXYZ(i, _v64.x, _v64.y, _v64.z);
        touched = true;
      } else {
        pos.setXYZ(i, item.orig[i * 3], item.orig[i * 3 + 1],
                   item.orig[i * 3 + 2]);
      }
    }
    pos.needsUpdate = true;
    if (touched || mag < 0.0004)
      item.mesh.geometry.computeVertexNormals();
  }
}"""
assert s.count(old_hit) == 1
s = s.replace(old_hit, new_hit, 1)

old_down = """stage.addEventListener('pointerdown', (e) => {
  down = { x: e.clientX, y: e.clientY, yaw, pitch, t: performance.now(),
           onBody: hitBody(e) };
  stage.setPointerCapture(e.pointerId);
});"""
new_down = """stage.addEventListener('pointerdown', (e) => {
  const hit = hitBody(e);
  down = { x: e.clientX, y: e.clientY, yaw, pitch, t: performance.now(),
           onBody: !!hit };
  if (hit) {
    frog.updateMatrixWorld(true);
    deform64.grab = frog.worldToLocal(hit.clone());
  }
  stage.setPointerCapture(e.pointerId);
});"""
assert s.count(old_down) == 1
s = s.replace(old_down, new_down, 1)

old_move = """  if (down.onBody && Math.hypot(dx, dy) > 6) {
    stretch.active = true;
    // 第29课：死区扣除+软上限+按舞台高度/缩放换算；旧版写死 240px 硬截断
    [stretch.tx, stretch.ty] = drag29On
      ? dragTarget29(dx, dy, stage.clientHeight, zoom17 / VIEW44.scale)
      : dragTarget28(dx, dy);
  } else if (!down.onBody) {"""
new_move = """  if (down.onBody && Math.hypot(dx, dy) > 6) {
    // 第64版：拖身体只局部变形，模型不移动不缩放。
    // 屏幕位移换算成世界位移，再转奶蛙本地坐标。
    deform64.active = true;
    const dist = camera.position.distanceTo(
      frog.getWorldPosition(new THREE.Vector3()));
    const wpp = 2 * dist * Math.tan(
      camera.fov * Math.PI / 360) / stage.clientHeight;
    const right = new THREE.Vector3().setFromMatrixColumn(
      camera.matrixWorld, 0);
    const up = new THREE.Vector3().setFromMatrixColumn(
      camera.matrixWorld, 1);
    const worldDelta = right.multiplyScalar(dx * wpp)
      .addScaledVector(up, -dy * wpp);
    frog.updateMatrixWorld(true);
    const grabWorld = frog.localToWorld(deform64.grab.clone());
    deform64.target.copy(
      frog.worldToLocal(grabWorld.clone().add(worldDelta)))
      .sub(deform64.grab);
    const cap = 0.85, len = deform64.target.length();
    if (len > cap) deform64.target.multiplyScalar(cap / len);
  } else if (!down.onBody) {"""
assert s.count(old_move) == 1
s = s.replace(old_move, new_move, 1)

old_end = """  stretch.active = false; stretch.tx = 0; stretch.ty = 0;
  down = null;"""
new_end = """  deform64.active = false;
  deform64.target.set(0, 0, 0);
  down = null;"""
assert s.count(old_end) == 1
s = s.replace(old_end, new_end, 1)

old_apply = """  const steps = drag29On ? Math.max(1, Math.ceil(dt / (1 / 240))) : 1;
  for (let i = 0; i < steps; i++)
    dragSpringStep29(stretch, stretch.tx, stretch.ty,
                     stretch.active, dt / steps, drag29On, spring41);
  const tr = drag29On ? dragTransform29(stretch.x, stretch.y)
                      : dragTransform28(stretch.x, stretch.y);
  stretchGroup.scale.set(tr.sx, tr.sy, 1);
  stretchGroup.position.x = tr.px;
  stretchGroup.position.y = tr.py;
  frog.position.y = poseY;"""
new_apply = """  // 第64版：整体拉伸取消，模型固定原地；局部变形弹簧：
  // 拖时跟手（硬），松手按硬度/阻尼滑杆弹回过冲。
  stretchGroup.scale.set(1, 1, 1);
  stretchGroup.position.set(0, 0, 0);
  const k = deform64.active ? 260 : spring41.k;
  const dmp = deform64.active ? 26 : spring41.d;
  const steps = Math.max(1, Math.ceil(dt / (1 / 240)));
  const h = dt / steps;
  for (let i = 0; i < steps; i++) {
    _v64.copy(deform64.target).sub(deform64.disp)
      .multiplyScalar(k).addScaledVector(deform64.vel, -dmp);
    deform64.vel.addScaledVector(_v64, h);
    deform64.disp.addScaledVector(deform64.vel, h);
  }
  applyDeform64();
  frog.position.y = poseY;"""
assert s.count(old_apply) == 1
s = s.replace(old_apply, new_apply, 1)

(here / "naiwa-lesson-64.html").write_text(s, encoding="utf-8")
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
(here / "naiwa-3d-64.html").write_text(single, encoding="utf-8")
print("single built", len(single))
