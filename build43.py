import pathlib, re, shutil
here = pathlib.Path(__file__).parent
prev = here.parent / "lesson-20261220-naiwa-lesson-42"
p = here / "naiwa-lesson-43.html"
# 从第42版源页面重建；子俊张 2026-12-20 17:00 反馈：
# 模型缩小35%左右（上面留写字空间）、滑杆做短一点并配
# 硬度/阻尼文字、滑杆圆圈变蓝色。其他不动：模型几何/
# 眼睛/颜色/圣诞背景/拖拽大笑旋转全保留。
s = (prev / "naiwa-lesson-42.html").read_text(encoding="utf-8")

def rep(old, new, n=1):
    global s
    assert old in s, old[:200]
    s = s.replace(old, new, n)

shutil.copyfile(prev / "naiwa_blender.py", here / "naiwa_blender.py")

# --- 滑杆：做短（42dvh/340px -> 26dvh/220px，约短35%），
# 圆圈（滑块拇指）改蓝色，webkit/moz 两套都改 ---
rep("/* 第41课：硬度/阻尼滑杆竖着放模型左边，无任何文字 */",
    "/* 第41课滑杆竖着放模型左边；第43版：做短、配硬度/阻尼\n"
    "     文字、圆圈改蓝色（子俊张 2026-12-20 17:00） */")
rep(".vwrap{position:relative;width:30px;height:min(42dvh,340px)}",
    ".vwrap{position:relative;width:30px;height:min(26dvh,220px)}")
rep("width:min(42dvh,340px);height:30px;cursor:pointer;",
    "width:min(26dvh,220px);height:30px;cursor:pointer;")
assert s.count("background:#dfa83f;border:2px solid #8a7a5c") == 2
s = s.replace("background:#dfa83f;border:2px solid #8a7a5c",
              "background:#2478e0;border:2px solid #155aab")
# 文字标签样式：深蓝灰字+白色光晕，圣诞背景上也看得清
rep("  .vwrap input::-moz-range-thumb{width:22px;height:22px;border-radius:50%;\n"
    "    background:#2478e0;border:2px solid #155aab;\n"
    "    box-shadow:0 1px 4px rgba(0,0,0,.25)}",
    "  .vwrap input::-moz-range-thumb{width:22px;height:22px;border-radius:50%;\n"
    "    background:#2478e0;border:2px solid #155aab;\n"
    "    box-shadow:0 1px 4px rgba(0,0,0,.25)}\n"
    "  .lab{font-size:14px;font-weight:700;color:#2e4a73;line-height:1;\n"
    "    letter-spacing:2px;text-indent:2px;\n"
    "    text-shadow:0 1px 0 rgba(255,255,255,.9),"
    "0 0 7px rgba(255,255,255,.75)}")

# --- 滑杆文字：图标下面加「硬度」「阻尼」 ---
rep('aria-hidden="true"><polyline points="12,2 6,6 18,10 6,14 18,18 12,22"/></svg>',
    'aria-hidden="true"><polyline points="12,2 6,6 18,10 6,14 18,18 12,22"/></svg>'
    '<div class="lab">硬度</div>')
rep('opacity=".45"/></svg>',
    'opacity=".45"/></svg><div class="lab">阻尼</div>')

# --- 模型缩小35%：不动模型本身，相机拉远到 1/0.65 倍距离，
# 注视点上移让脚底还停在原来高度，多出来的空间全留上方
# （后续写字）。纯函数 frame43/frame43Metrics 供测试真跑 ---
rep("// ---- 第 19 课体检（纯函数，测试真跑）----",
    "// ---- 第 43 版：模型缩小35%、上方留写字空间（纯函数）----\n"
    "// 子俊张 2026-12-20 17:00：模型缩小35%左右，上面还要\n"
    "// 写字留出上方空间。做法不动模型几何：相机距离拉远到\n"
    "// 第42版的 1/0.65 倍（画面里正好小35%），注视点按同一\n"
    "// 比例上移，脚底在画面里的高度和第42版一样，多出来的\n"
    "// 空间全在头顶上方。拖拽换算同步除以0.65，手指拖同样\n"
    "// 距离、模型边缘跟手的比例不变。\n"
    "const VIEW43 = { scale: 0.65 };\n"
    "function frame43(aspect) {\n"
    "  const dist = fitDistance17(aspect) / VIEW43.scale;\n"
    "  const targetY = MODEL17.bottom\n"
    "    - (MODEL17.bottom - VIEW17_NEW.targetY) / VIEW43.scale;\n"
    "  return { dist, targetY };\n"
    "}\n"
    "function frame43Metrics() {\n"
    "  const t = Math.tan(VIEW17_NEW.fov * Math.PI / 360);\n"
    "  const at = (aspect) => {\n"
    "    const d42 = fitDistance17(aspect), f43 = frame43(aspect);\n"
    "    const fill = (d) => MODEL17.height / (2 * d * t);\n"
    "    const topMargin = 0.5 - (MODEL17.top - f43.targetY)\n"
    "      / (2 * f43.dist * t);\n"
    "    const bot43 = 0.5 + (MODEL17.bottom - f43.targetY)\n"
    "      / (2 * f43.dist * t);\n"
    "    const bot42 = 0.5 + (MODEL17.bottom - VIEW17_NEW.targetY)\n"
    "      / (2 * d42 * t);\n"
    "    return { sizeRatio: fill(f43.dist) / fill(d42), topMargin,\n"
    "             bottomMargin43: bot43, bottomMargin42: bot42,\n"
    "             heightFill43: fill(f43.dist), targetY: f43.targetY };\n"
    "  };\n"
    "  return { scale: VIEW43.scale, portrait: at(0.5),\n"
    "           desktop: at(1.7) };\n"
    "}\n"
    "// ---- 第 19 课体检（纯函数，测试真跑）----")

# 渲染循环用新构图（旧视角对比分支不动）
rep("  const dist = (view17 === VIEW17_NEW ? fitDistance17(aspect) : VIEW17_OLD.dist) * zoom17;\n"
    "  const pose17 = cameraPose17({ yaw, pitch, targetY: view17.targetY }, dist);",
    "  const frame43Now = frame43(aspect); // 第43版：小35%、上方留白\n"
    "  const dist = (view17 === VIEW17_NEW ? frame43Now.dist : VIEW17_OLD.dist) * zoom17;\n"
    "  const pose17 = cameraPose17({ yaw, pitch,\n"
    "    targetY: view17 === VIEW17_NEW ? frame43Now.targetY : view17.targetY }, dist);")

# 拖拽跟手换算同步缩小比例（模型小了，同样手指距离对应
# 更大的相对拉伸，边缘才跟得上手；相对形变手感不变）
rep("? dragTarget29(dx, dy, stage.clientHeight, zoom17)",
    "? dragTarget29(dx, dy, stage.clientHeight, zoom17 / VIEW43.scale)")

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
(here / "naiwa-3d-43.html").write_text(single, encoding="utf-8")
print("single built", len(single))
