# 奶蛙建模第 38 课：眼睛嵌入回调、绿色眼球露出约70%（Blender 脚本同步）
#
# Blender 是免费的专业 3D 软件，它自带 Python，可以用代码
# 建模：不用鼠标一点点捏，写一段脚本，Blender 里运行一下，
# 模型就按参数长出来。这一课把前面网页版奶蛙的同一套参数
# （第35课身体截面、第28课黄色、腹部贴面、环抱手臂、眼位）
# 搬进 Blender 脚本，以后想在 Blender 里继续雕刻/渲染/导出
# 打印文件，就从这个脚本生成的模型开始。
#
# 怎么用：在 Blender 里打开 Scripting 工作区，Open 打开这个
# 文件，点 Run Script。场景里会出现 Naiwa 开头的部件、一个
# 相机和一盏太阳光。重复运行会先删掉旧的 Naiwa 部件再重建，
# 不会越堆越多。
#
# 结构分两层，方便没装 Blender 也能测：
# 1) 纯几何层（不依赖 bpy）：截面放样、腹部贴面、曲线扫掠
#    手臂、椭球部件，全部返回 (顶点, 面)。测试真跑这一层，
#    查面绕序朝外（有向体积为正）、尺寸和网页版一致。
# 2) Blender 层（build_scene）：把纯几何变成 Blender 物体，
#    建材质（Principled BSDF，哑光黏土粗糙度 0.92）、平滑
#    着色、细分修改器、相机和灯光。
#
# 坐标：网页版 Three.js 是 y 朝上、z 朝前；Blender 是 z 朝上、
# -y 朝前。to_blender 做 (x, y, z) -> (x, -z, y) 的旋转映射，
# 朝向不变、面绕序不变（行列式为 +1）。
import math

try:
    import bpy
except ImportError:  # 没装 Blender 时纯几何层照样能跑/能测
    bpy = None

# ---- 与网页版同一套参数（第37课截面 / 第28课颜色 / 眼位）----
# 每行：[高度 y, 半宽 rx, 前半径, 后半径, 中心 z 偏移]
SECTIONS = [
    [-1.28, 0.03, 0.03, 0.03, -0.04],
    [-1.26, 0.24, 0.22, 0.25, -0.04],
    [-1.2, 0.44, 0.4, 0.46, -0.03],
    [-1.02, 0.74, 0.66, 0.74, 0.0],
    [-0.72, 0.94, 0.9, 0.82, 0.02],
    [-0.36, 0.98, 0.99, 0.8, 0.04],
    [0.0, 0.92, 0.94, 0.76, 0.04],
    [0.34, 0.8, 0.77, 0.7, 0.04],
    [0.46, 0.705, 0.645, 0.625, 0.055],
    [0.5819, 0.5661, 0.5316, 0.5513, 0.0624],
    [0.6614, 0.4844, 0.4825, 0.5163, 0.0784],
    [0.7379, 0.4435, 0.4624, 0.4975, 0.1071],
    [0.8128, 0.4305, 0.4653, 0.4907, 0.1445],
    [0.888, 0.4155, 0.4681, 0.4813, 0.1708],
    [0.9632, 0.4023, 0.4587, 0.4606, 0.1859],
    [1.0384, 0.3835, 0.4418, 0.4362, 0.1915],
    [1.1136, 0.3591, 0.4192, 0.4117, 0.1915],
    [1.1888, 0.3252, 0.3873, 0.3816, 0.1887],
    [1.264, 0.2801, 0.344, 0.3403, 0.184],
    [1.3298, 0.2237, 0.2895, 0.2876, 0.1793],
    [1.3721, 0.1579, 0.2237, 0.2237, 0.1755],
    [1.3956, 0.0893, 0.141, 0.1429, 0.1727],
    [1.4097, 0.0282, 0.0423, 0.047, 0.1718],
]
PALETTE = {  # sRGB 十六进制，和网页版 PALETTE 一致
    "body": 0xDFA83F, "belly": 0xF0DBAB, "brown": 0x6E5626,
    "beak": 0xE6AC45, "iris": 0x8AA583, "pupil": 0x1A1A1A,
}
EYE = {"x": 0.2021, "y": 0.9726, "iris_r": 0.128, "pupil_r": 0.076}
BELLY = {"cy": -0.34, "a": 0.56, "b": 0.66,
         "max_lift": 0.028, "edge_lift": 0.003}
ROUGHNESS = 0.92  # 第16课哑光黏土


def srgb_to_linear(hex_color):
    """十六进制 sRGB -> Blender 材质要的线性 RGB。"""
    out = []
    for shift in (16, 8, 0):
        c = ((hex_color >> shift) & 255) / 255.0
        out.append(c / 12.92 if c <= 0.04045
                   else ((c + 0.055) / 1.055) ** 2.4)
    return tuple(out)


def to_blender(p):
    """网页坐标 (x 右, y 上, z 前) -> Blender (x 右, y 后, z 上)。"""
    return (p[0], -p[2], p[1])


# ---- 纯几何层 ----
def section_at(y, sections=SECTIONS):
    """切线连续 Hermite 插值取任意高度截面（与网页版同公式）。

    第35课修正：旧 Catmull-Rom 写法在控制层间距变化处斜率
    跳变（头顶一带转角约12度），明暗在每层控制截面处断一圈，
    就是横向环状分界。新写法切线用相邻控制点差分除以高度差，
    斜率在控制层两侧连续，曲率一路渐变。
    """
    s = sections
    if y <= s[0][0]:
        return list(s[0])
    if y >= s[-1][0]:
        return list(s[-1])
    i = 0
    while y > s[i + 1][0]:
        i += 1
    p0, p1 = s[max(0, i - 1)], s[i]
    p2, p3 = s[min(len(s) - 1, i + 1)], s[min(len(s) - 1, i + 2)]
    h = p2[0] - p1[0]
    u = (y - p1[0]) / h
    out = [y]
    for k in range(1, 5):
        m1 = (p2[k] - p0[k]) / (p2[0] - p0[0])
        m2 = (p3[k] - p1[k]) / (p3[0] - p1[0])
        v = ((2 * u ** 3 - 3 * u ** 2 + 1) * p1[k]
             + (u ** 3 - 2 * u ** 2 + u) * h * m1
             + (-2 * u ** 3 + 3 * u ** 2) * p2[k]
             + (u ** 3 - u ** 2) * h * m2)
        out.append(max(0.02, v) if k < 4 else v)
    return out


def section_point(y, phi):
    """一层截面绕一圈的点：phi=0 正前、phi=pi 正后。"""
    _, rx, front, back, cz = section_at(y)
    c = math.cos(phi)
    rz = (front + back) / 2 + (front - back) / 2 * c
    return (rx * math.sin(phi), y, cz + rz * c)


def surface_z(y, x):
    """身体正面表面在高度 y、横向 x 处的 z（腹部/五官贴放）。"""
    _, rx, front, _, cz = section_at(y)
    q = max(0.0, 1 - (x / max(rx, 0.02)) ** 2)
    return cz + front * math.sqrt(q)


def loft(rings):
    """把一圈圈点连成曲面。绕序 (a,a+1,b)(b,a+1,b+1)，
    与网页版同一约定，法线朝外、不空心（第11/12课的教训）。"""
    verts, faces = [], []
    for ring in rings:
        verts.extend(ring)
    seg = len(rings[0])
    for i in range(len(rings) - 1):
        for j in range(seg):
            a = i * seg + j
            b = (i + 1) * seg + j
            a1 = i * seg + (j + 1) % seg
            b1 = (i + 1) * seg + (j + 1) % seg
            faces.append((a, a1, b))
            faces.append((b, a1, b1))
    return verts, faces


def body_mesh(layers=56, segments=48):
    """梨形头身一体：截面从脚底到头顶放样（loft）。"""
    y0, y1 = SECTIONS[0][0], SECTIONS[-1][0]
    rings = []
    for i in range(layers + 1):
        y = y0 + (y1 - y0) * i / layers
        rings.append([section_point(y, 2 * math.pi * j / segments)
                      for j in range(segments)])
    return loft(rings)


def belly_mesh(rings_n=14, segments=40):
    """腹部贴面：椭圆域极坐标贴在身体表面，只抬高一点点，
    不是独立凸出的球（第三轮要求）。"""
    rings = []
    for i in range(rings_n + 1):
        r = i / rings_n
        q = 1 - r * r
        lift = BELLY["edge_lift"] + (BELLY["max_lift"]
                                     - BELLY["edge_lift"]) * q * q
        ring = []
        for j in range(segments):
            t = 2 * math.pi * j / segments
            x = BELLY["a"] * r * math.cos(t)
            y = BELLY["cy"] + BELLY["b"] * r * math.sin(t)
            ring.append((x, y, surface_z(y, x) + lift))
        rings.append(list(reversed(ring)))  # 法线朝前(+z)，不朝身体里
    return loft(rings)


def catmull_rom3(points, t):
    n = len(points) - 1
    u = min(0.999999, max(0.0, t)) * n
    i, f = int(u), u - int(u)
    p0 = points[max(0, i - 1)]
    p1, p2 = points[i], points[min(n, i + 1)]
    p3 = points[min(n, i + 2)]
    return tuple(0.5 * ((2 * p1[k]) + (-p0[k] + p2[k]) * f
                        + (2 * p0[k] - 5 * p1[k] + 4 * p2[k] - p3[k]) * f * f
                        + (-p0[k] + 3 * p1[k] - 3 * p2[k] + p3[k]) * f ** 3)
                 for k in range(3))


def arm_control_points(side):
    """第22课环抱手臂中心线：肩埋进身体、前臂绕腹、末端进掌。"""
    return [(0.55 * side, 0.34, 0.10), (0.74 * side, 0.22, 0.26),
            (0.84 * side, -0.02, 0.44), (0.82 * side, -0.26, 0.68),
            (0.70 * side, -0.34, 0.90), (0.58 * side, -0.36, 0.99),
            (0.52 * side, -0.368, 1.005), (0.49 * side, -0.37, 0.975)]


def _sub(a, b):
    return tuple(a[k] - b[k] for k in range(3))


def _cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2],
            a[0] * b[1] - a[1] * b[0])


def _norm(v):
    length = math.sqrt(sum(c * c for c in v)) or 1.0
    return tuple(c / length for c in v)


def tube_mesh(points, radius_fn, steps=36, segments=20):
    """曲线扫掠：圆截面沿中心线移动、半径渐变（手臂/手指）。"""
    rings = []
    for i in range(steps + 1):
        t = i / steps
        center = catmull_rom3(points, t)
        ahead = catmull_rom3(points, min(1.0, t + 0.02))
        behind = catmull_rom3(points, max(0.0, t - 0.02))
        tangent = _norm(_sub(ahead, behind))
        up = (0.0, 0.0, 1.0)
        d = sum(up[k] * tangent[k] for k in range(3))
        normal = _norm(tuple(up[k] - d * tangent[k] for k in range(3)))
        binormal = _cross(tangent, normal)
        r = radius_fn(t)
        ring = []
        for j in range(segments):
            ang = 2 * math.pi * j / segments
            ring.append(tuple(center[k] + (normal[k] * math.cos(ang)
                                           + binormal[k] * math.sin(ang)) * r
                              for k in range(3)))
        rings.append(ring)
    return loft(rings)


def arm_mesh(side):
    # 肩粗 0.22、腕细、进掌末端 0.072（第22课半径表近似）
    return tube_mesh(arm_control_points(side),
                     lambda t: 0.22 - 0.148 * (t * t * (3 - 2 * t)))


def ellipsoid_mesh(center, radii, segments=28, rings_n=18):
    """椭球部件（手掌/脚/脚趾/眼睛/喙都用它缩放）。"""
    rings = []
    for i in range(rings_n + 1):
        phi = math.pi * i / rings_n  # 0=顶, pi=底
        ring = []
        for j in range(segments):
            theta = 2 * math.pi * j / segments
            ring.append((center[0] + radii[0] * math.sin(phi) * math.cos(theta),
                         center[1] + radii[1] * math.cos(phi),
                         center[2] + radii[2] * math.sin(phi) * math.sin(theta)))
        rings.append(ring)
    return loft(rings)


def hand_mesh(side):
    x, y = 0.43 * side, -0.37
    center = (x, y, surface_z(y, x) + 0.082)
    return ellipsoid_mesh(center, (0.16, 0.19, 0.085))


def finger_mesh(side, index):
    """短粗弯曲手指贴腹（第25课方向的简化版：三指 + 弯曲）。"""
    y0 = -0.28 - index * 0.095
    points = []
    for i in range(5):
        x = side * (0.50 - i * 0.075)
        y = y0 - i * 0.02 - 0.012 * i * i  # 指尖向下扣，弯曲感
        points.append((x, y, surface_z(y, x) + 0.085 - i * 0.006))
    return tube_mesh(points, lambda t: 0.055 - 0.02 * t,
                     steps=20, segments=14)


def leg_mesh(side):
    points = [(0.33 * side, -0.90, 0.0), (0.38 * side, -1.26, 0.04),
              (0.42 * side, -1.56, 0.08), (0.42 * side, -1.76, 0.11)]
    return tube_mesh(points, lambda t: 0.26 - 0.16 * t,
                     steps=24, segments=20)


def foot_mesh(side):
    """宽厚扁平脚掌（深棕），三趾另作椭球与脚掌相融。"""
    return ellipsoid_mesh((0.42 * side, -1.82, 0.28), (0.315, 0.10, 0.40))


def toe_mesh(side, index):
    x = 0.42 * side + (index - 1) * 0.19
    return ellipsoid_mesh((x, -1.84, 0.60), (0.105, 0.085, 0.16))


def eye_meshes(side):
    """大圆眼：绿虹膜椭球沉入头侧 + 黑瞳孔（第24课眼位）。"""
    x, y = EYE["x"] * side, EYE["y"]
    z = surface_z(y, x)
    iris = ellipsoid_mesh((x, y, z + 0.005),
                          (EYE["iris_r"], EYE["iris_r"], 0.038))
    pupil = ellipsoid_mesh((x, y, z + 0.031),
                           (EYE["pupil_r"], EYE["pupil_r"], 0.022))
    return iris, pupil


def beak_mesh():
    """弱化的小喙：扁平小椭球，只剩细窄嘴缝感（第24课）。"""
    y = 0.8363
    return ellipsoid_mesh((0.0, y, surface_z(y, 0) - 0.008),
                          (0.052, 0.020, 0.020))


def all_parts():
    """全部部件清单：(名字, 材质键, (顶点, 面))，网页坐标。"""
    parts = [("NaiwaBody", "body", body_mesh()),
             ("NaiwaBelly", "belly", belly_mesh()),
             ("NaiwaBeak", "beak", beak_mesh())]
    for side, tag in ((-1, "L"), (1, "R")):
        iris, pupil = eye_meshes(side)
        parts += [(f"NaiwaArm{tag}", "body", arm_mesh(side)),
                  (f"NaiwaHand{tag}", "brown", hand_mesh(side)),
                  (f"NaiwaLeg{tag}", "body", leg_mesh(side)),
                  (f"NaiwaFoot{tag}", "brown", foot_mesh(side)),
                  (f"NaiwaIris{tag}", "iris", iris),
                  (f"NaiwaPupil{tag}", "pupil", pupil)]
        for i in range(3):
            parts.append((f"NaiwaFinger{tag}{i}", "brown",
                          finger_mesh(side, i)))
            parts.append((f"NaiwaToe{tag}{i}", "brown",
                          toe_mesh(side, i)))
    return parts


def signed_volume(verts, faces):
    """有向体积：为正说明面绕序朝外（实心），为负就是空心 bug。"""
    total = 0.0
    for a, b, c in faces:
        va, vb, vc = verts[a], verts[b], verts[c]
        total += sum(va[k] * _cross(vb, vc)[k] for k in range(3)) / 6.0
    return total


def metrics():
    parts = all_parts()
    body_v, body_f = parts[0][2]
    xs = [v[0] for v in body_v]
    ys = [v[1] for v in body_v]
    return {
        "parts": len(parts),
        "body_verts": len(body_v), "body_faces": len(body_f),
        "body_volume": signed_volume(body_v, body_f),
        "body_width": max(xs) - min(xs), "body_height": max(ys) - min(ys),
        "all_outward": all(signed_volume(v, f) > 0
                           for _name, _key, (v, f) in parts),
        "body_color": PALETTE["body"],
    }


# ---- Blender 层（只在 Blender 里运行）----
def make_material(name, hex_color, roughness=ROUGHNESS):
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes["Principled BSDF"]
    r, g, b = srgb_to_linear(hex_color)
    bsdf.inputs["Base Color"].default_value = (r, g, b, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    return mat


def build_scene():
    if bpy is None:
        raise RuntimeError("这个函数要在 Blender 里运行（需要 bpy）")
    # 先清掉上次生成的 Naiwa 部件，重复运行不堆积
    for obj in list(bpy.data.objects):
        if obj.name.startswith("Naiwa"):
            bpy.data.objects.remove(obj, do_unlink=True)
    materials = {key: make_material(f"NaiwaMat_{key}", color,
                                    0.25 if key in ("iris", "pupil")
                                    else ROUGHNESS)
                 for key, color in PALETTE.items()}
    collection = bpy.context.scene.collection
    created = []
    for name, mat_key, (verts, faces) in all_parts():
        mesh = bpy.data.meshes.new(name + "Mesh")
        mesh.from_pydata([to_blender(v) for v in verts], [], faces)
        mesh.update()
        for polygon in mesh.polygons:
            polygon.use_smooth = True  # Smooth Shading，无折面
        obj = bpy.data.objects.new(name, mesh)
        collection.objects.link(obj)
        obj.data.materials.append(materials[mat_key])
        sub = obj.modifiers.new(name="Subdivision", type="SUBSURF")
        sub.levels = 2
        sub.render_levels = 2
        created.append(obj)
    # 相机：侧前方三分之四、角色朝左（与网页初始视角一致）
    cam_data = bpy.data.cameras.new("NaiwaCamera")
    cam = bpy.data.objects.new("NaiwaCamera", cam_data)
    collection.objects.link(cam)
    cam.location = (-4.2, -5.2, 0.4)
    cam.rotation_euler = (math.radians(86), 0, math.radians(-39))
    bpy.context.scene.camera = cam
    # 太阳光：柔和主光
    light_data = bpy.data.lights.new("NaiwaSun", type="SUN")
    light_data.energy = 3.0
    light = bpy.data.objects.new("NaiwaSun", light_data)
    collection.objects.link(light)
    light.rotation_euler = (math.radians(50), 0, math.radians(-35))
    return created


if __name__ == "__main__" and bpy is not None:
    build_scene()
    print("奶蛙 Blender 模型已生成：", len(all_parts()), "个部件")
