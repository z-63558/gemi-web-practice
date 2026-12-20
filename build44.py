import pathlib, re, shutil
here = pathlib.Path(__file__).parent
prev = here.parent / "lesson-20261220-naiwa-lesson-43"
p = here / "naiwa-lesson-44.html"
# 从第43版源页面重建；子俊张 2026-12-20 23:43 反馈：
# 模型再变大10%（相对第43版）并往右一点；硬度/阻尼文字
# 改黑色；调节杆（滑杆轨道）改白色。其他不动：模型几何/
# 眼睛/颜色/圣诞背景/滑杆长度与蓝色圆圈/拖拽大笑旋转保留。
s = (prev / "naiwa-lesson-43.html").read_text(encoding="utf-8")

def rep(old, new, n=1):
    global s
    assert old in s, old[:200]
    s = s.replace(old, new, n)

shutil.copyfile(prev / "naiwa_blender.py", here / "naiwa_blender.py")

# --- 文字黑色 + 调节杆白色（圆圈保持蓝色）---
rep("/* 第41课滑杆竖着放模型左边；第43版：做短、配硬度/阻尼\n"
    "     文字、圆圈改蓝色（子俊张 2026-12-20 17:00） */",
    "/* 第41课滑杆竖着放模型左边；第43版做短、配文字、圆圈\n"
    "     蓝色；第44版文字黑色、调节杆白色（2026-12-20 23:43） */")
# 轨道：webkit/moz 两套都改白色，旧半透明棕轨道全去掉
assert s.count("background:rgba(138,122,92,.35)") == 2
s = s.replace("background:rgba(138,122,92,.35)", "background:#ffffff")
# 硬度/阻尼文字：深蓝灰 -> 黑色（白色光晕保留，背景上看得清）
rep(".lab{font-size:14px;font-weight:700;color:#2e4a73;line-height:1;",
    ".lab{font-size:14px;font-weight:700;color:#000000;line-height:1;")
assert "background:#2478e0;border:2px solid #155aab" in s  # 蓝圆圈不动

# --- 模型变大10% + 往右一点（纯函数 frame44 供测试真跑）---
# 第43版画面大小是第42版的65%，变大10%就是 0.65*1.10=0.715。
# 做法仍不动模型几何：相机距离按新比例，注视点同法上移，
# 脚底在画面里的高度和第43版一样，变大的部分往上长，
# 上方仍留写字空间。往右：相机和注视点一起沿画面左方向
# 平移（等价于模型在画面里右移），右移量=画面宽的6%，
# 按当前朝向算，拖空白旋转时模型也一直靠右一点。
rep("// ---- 第 19 课体检（纯函数，测试真跑）----",
    "// ---- 第 44 版：模型变大10%、往右一点（纯函数）----\n"
    "// 子俊张 2026-12-20 23:43：模型再变大10%（相对第43版）\n"
    "// 并往右一点。大小 0.65*1.10=0.715（相对第42版）；脚底\n"
    "// 高度不变、上方仍留写字空间；右移画面宽的6%，相机与\n"
    "// 注视点一起沿画面左方向平移，旋转时也保持靠右。\n"
    "const VIEW44 = { scale: VIEW43.scale * 1.10, rightFrac: 0.06 };\n"
    "function frame44(aspect, yawNow) {\n"
    "  const dist = fitDistance17(aspect) / VIEW44.scale;\n"
    "  const targetY = MODEL17.bottom\n"
    "    - (MODEL17.bottom - VIEW17_NEW.targetY) / VIEW44.scale;\n"
    "  const t = Math.tan(VIEW17_NEW.fov * Math.PI / 360);\n"
    "  const shift = VIEW44.rightFrac * 2 * dist * t * aspect;\n"
    "  // 画面右方向（世界坐标水平单位向量）；相机往左挪 shift，\n"
    "  // 模型就在画面里往右 shift\n"
    "  const right = [Math.cos(yawNow), 0, Math.sin(yawNow)];\n"
    "  const offset = right.map((v) => -v * shift);\n"
    "  return { dist, targetY, shift, right, offset };\n"
    "}\n"
    "function frame44Metrics() {\n"
    "  const t = Math.tan(VIEW17_NEW.fov * Math.PI / 360);\n"
    "  const at = (aspect) => {\n"
    "    const f43 = frame43(aspect);\n"
    "    const f44 = frame44(aspect, VIEW17_NEW.yaw);\n"
    "    const fill = (d) => MODEL17.height / (2 * d * t);\n"
    "    const bot = (f) => 0.5 + (MODEL17.bottom - f.targetY)\n"
    "      / (2 * f.dist * t);\n"
    "    const topMargin = 0.5 - (MODEL17.top - f44.targetY)\n"
    "      / (2 * f44.dist * t);\n"
    "    // 相机偏移在画面右方向上的投影：负=往左挪，模型右移\n"
    "    const offRight = f44.offset[0] * f44.right[0]\n"
    "      + f44.offset[2] * f44.right[2];\n"
    "    const visibleW = 2 * f44.dist * t * aspect;\n"
    "    return { sizeRatioVs43: fill(f44.dist) / fill(f43.dist),\n"
    "             bottomMargin44: bot(f44), bottomMargin43: bot(f43),\n"
    "             topMargin, centerXFrac: 0.5 - offRight / visibleW,\n"
    "             shiftFrac: f44.shift / visibleW,\n"
    "             heightFill44: fill(f44.dist) };\n"
    "  };\n"
    "  return { scale: VIEW44.scale, rightFrac: VIEW44.rightFrac,\n"
    "           portrait: at(0.5), desktop: at(1.7) };\n"
    "}\n"
    "// ---- 第 19 课体检（纯函数，测试真跑）----")

# 渲染循环用第44版构图（旧视角对比分支不动）
rep("  const frame43Now = frame43(aspect); // 第43版：小35%、上方留白\n"
    "  const dist = (view17 === VIEW17_NEW ? frame43Now.dist : VIEW17_OLD.dist) * zoom17;\n"
    "  const pose17 = cameraPose17({ yaw, pitch,\n"
    "    targetY: view17 === VIEW17_NEW ? frame43Now.targetY : view17.targetY }, dist);\n"
    "  camera.position.set(...pose17.pos);\n"
    "  camera.lookAt(...pose17.target);",
    "  const frame44Now = frame44(aspect, yaw); // 第44版：大10%、靠右\n"
    "  const dist = (view17 === VIEW17_NEW ? frame44Now.dist : VIEW17_OLD.dist) * zoom17;\n"
    "  const pose17 = cameraPose17({ yaw, pitch,\n"
    "    targetY: view17 === VIEW17_NEW ? frame44Now.targetY : view17.targetY }, dist);\n"
    "  const off44 = view17 === VIEW17_NEW ? frame44Now.offset : [0, 0, 0];\n"
    "  camera.position.set(pose17.pos[0] + off44[0],\n"
    "    pose17.pos[1] + off44[1], pose17.pos[2] + off44[2]);\n"
    "  camera.lookAt(pose17.target[0] + off44[0],\n"
    "    pose17.target[1] + off44[1], pose17.target[2] + off44[2]);")

# 拖拽跟手换算同步新大小比例
rep("? dragTarget29(dx, dy, stage.clientHeight, zoom17 / VIEW43.scale)",
    "? dragTarget29(dx, dy, stage.clientHeight, zoom17 / VIEW44.scale)")

p.write_text(s, encoding="utf-8")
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
assert "data:image/jpeg;base64," in single
(here / "naiwa-3d-44.html").write_text(single, encoding="utf-8")
print("single built", len(single))
