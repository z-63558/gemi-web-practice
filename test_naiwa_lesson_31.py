"""第 31 课测试：Blender Python 脚本，纯几何真跑 + 模拟 bpy。

跑法：python3 test_naiwa_lesson_31.py（需 node）
本机没装 Blender：纯几何层直接真跑；Blender 层用假 bpy
模拟接口验证建物体/材质/修改器/相机/灯光的调用，真
Blender 里还没跑过（如实标注）。
"""
import json
import pathlib
import subprocess
import sys
import types
import unittest

HERE = pathlib.Path(__file__).parent
HTML = (HERE / "naiwa-lesson-31.html").read_text(encoding="utf-8")
PURE = HTML.split("<script>")[1].split("</script>")[0]
sys.path.insert(0, str(HERE))
import naiwa_blender as nb  # noqa: E402


def run_js(expr):
    out = subprocess.run(
        ["node", "-e", PURE + f"\nconsole.log(JSON.stringify({expr}))"],
        capture_output=True, text=True, timeout=30)
    assert out.returncode == 0, out.stderr
    return json.loads(out.stdout)


class TestBlenderGeometry31(unittest.TestCase):
    def test_parts_outward_and_sized_like_web(self):
        # 27 个部件全部面绕序朝外（有向体积为正，不空心）；
        # 身体尺寸与网页版一致：高 2.74、宽约 1.96（纵向梨形）
        m = nb.metrics()
        self.assertEqual(m["parts"], 27)
        self.assertTrue(m["all_outward"])
        self.assertGreater(m["body_volume"], 3.5)
        self.assertAlmostEqual(m["body_height"], 2.74, delta=0.01)
        self.assertTrue(1.90 < m["body_width"] < 2.02)
        self.assertEqual(m["body_color"], 0xDFA83F)  # 第28课黄色

    def test_same_params_as_web_page(self):
        # 脚本账和页面账对得上：身体顶点/面数、粗糙度、细分
        m, js = nb.metrics(), run_js("blender31Metrics()")
        self.assertEqual(m["parts"], js["parts"])
        self.assertEqual(m["body_verts"], js["bodyVerts"])
        self.assertEqual(m["body_faces"], js["bodyFaces"])
        self.assertAlmostEqual(m["body_width"], js["bodyWidth"], delta=0.02)
        self.assertEqual(js["roughness"], 0.92)
        self.assertEqual(js["subdivLevels"], 2)
        self.assertEqual(js["body"], 0xDFA83F)
        # 坐标映射是旋转：前(+z)变 Blender 的 -y，上(+y)变 +z
        self.assertEqual(nb.to_blender((0, 0, 1)), (0, -1, 0))
        self.assertEqual(nb.to_blender((0, 1, 0)), (0, 0, 1))
        # sRGB 转线性：白色还是 1，身体黄变暗（线性空间）
        self.assertEqual(nb.srgb_to_linear(0xFFFFFF), (1.0, 1.0, 1.0))
        self.assertLess(nb.srgb_to_linear(0xDFA83F)[0], 0.87)

    def test_embedded_script_is_the_real_file(self):
        # 页面里嵌的下载脚本就是 naiwa_blender.py 全文，没截断
        embedded = HTML.split('id="blender31src">\n')[1].split("</script>")[0]
        real = (HERE / "naiwa_blender.py").read_text(encoding="utf-8")
        self.assertEqual(embedded, real)
        for token in ["btnBlender31", "blender31src", "naiwa_blender.py",
                      "createObjectURL"]:
            self.assertIn(token, HTML)


class FakeInput:
    def __init__(self):
        self.default_value = None


class FakeNodeTree:
    def __init__(self):
        self.nodes = {"Principled BSDF": types.SimpleNamespace(
            inputs={"Base Color": FakeInput(), "Roughness": FakeInput()})}


class FakeMesh:
    def __init__(self, name):
        self.name, self.polygons, self.materials = name, [], []
        self.verts, self.faces = None, None

    def from_pydata(self, verts, edges, faces):
        self.verts, self.faces = verts, faces
        self.polygons = [types.SimpleNamespace(use_smooth=False)
                         for _ in faces]

    def update(self):
        pass


class FakeObject:
    def __init__(self, name, data):
        self.name, self.data = name, data
        self.location = self.rotation_euler = None
        self.modifiers = _Modifiers()


class _Modifiers:
    def __init__(self):
        self.made = []

    def new(self, name, type):
        mod = types.SimpleNamespace(name=name, type=type,
                                    levels=0, render_levels=0)
        self.made.append(mod)
        return mod


def make_fake_bpy():
    bpy = types.SimpleNamespace()
    store = {"objects": [], "materials": {}}

    class Objects:
        def new(self, name, data):
            obj = FakeObject(name, data)
            store["objects"].append(obj)
            return obj

        def remove(self, obj, do_unlink=True):
            store["objects"].remove(obj)

        def __iter__(self):
            return iter(list(store["objects"]))

    class Materials:
        def get(self, name):
            return store["materials"].get(name)

        def new(self, name):
            mat = types.SimpleNamespace(name=name, use_nodes=False,
                                        node_tree=FakeNodeTree())
            store["materials"][name] = mat
            return mat

    bpy.data = types.SimpleNamespace(
        objects=Objects(), materials=Materials(),
        meshes=types.SimpleNamespace(new=lambda n: FakeMesh(n)),
        cameras=types.SimpleNamespace(new=lambda n: types.SimpleNamespace()),
        lights=types.SimpleNamespace(
            new=lambda n, type: types.SimpleNamespace(energy=0)))
    linked = []
    bpy.context = types.SimpleNamespace(scene=types.SimpleNamespace(
        collection=types.SimpleNamespace(
            objects=types.SimpleNamespace(link=linked.append)),
        camera=None))
    return bpy, store, linked


class TestBlenderLayer31(unittest.TestCase):
    def test_build_scene_with_fake_bpy(self):
        # 模拟 Blender 接口：27 部件全建、材质挂上、平滑着色、
        # 细分修改器 2 级、相机+太阳光、重复运行先清旧部件
        fake, store, linked = make_fake_bpy()
        old_bpy = nb.bpy
        nb.bpy = fake
        try:
            created = nb.build_scene()
            self.assertEqual(len(created), 27)
            names = [o.name for o in store["objects"]]
            self.assertIn("NaiwaBody", names)
            self.assertIn("NaiwaCamera", names)
            self.assertIn("NaiwaSun", names)
            body = next(o for o in created if o.name == "NaiwaBody")
            self.assertEqual(len(body.data.verts), 2736)
            self.assertTrue(all(p.use_smooth for p in body.data.polygons))
            self.assertEqual(body.data.materials[0].name, "NaiwaMat_body")
            self.assertEqual(body.modifiers.made[0].type, "SUBSURF")
            self.assertEqual(body.modifiers.made[0].levels, 2)
            mat = store["materials"]["NaiwaMat_body"]
            bsdf = mat.node_tree.nodes["Principled BSDF"]
            self.assertEqual(bsdf.inputs["Roughness"].default_value, 0.92)
            self.assertIsNotNone(fake.context.scene.camera)
            nb.build_scene()  # 第二次运行不堆积
            naiwa = [o for o in store["objects"]
                     if o.name.startswith("Naiwa")
                     and o.name not in ("NaiwaCamera", "NaiwaSun")]
            self.assertEqual(len(naiwa), 27)
        finally:
            nb.bpy = old_bpy


class TestRegression31(unittest.TestCase):
    def test_other_parts_untouched(self):
        # 只学 Blender 脚本：着色器/拖拽/黄色/眼眶嘴线/手指/
        # 脚/腹部/手臂/大笑/相机/头形回归
        self.assertEqual(run_js("shader30Metrics()")["edge"], 0.18)
        drag = run_js("drag29Metrics()")
        self.assertLess(drag["jumpNew"], 0.001)
        self.assertEqual(run_js("blender31Metrics()")["body"], 0xDFA83F)
        self.assertGreater(run_js("face27Metrics()")["newRingWidth"], 0.018)
        for f in run_js("finger25Metrics()")["fingers"]:
            self.assertGreater(f["curl"], 8.0)
        self.assertLessEqual(run_js("foot26Metrics()")["neu"]["extrema"], 1)
        self.assertLess(run_js("bellyMetrics()")["maxGap"], 0.04)
        self.assertGreater(run_js("laughPose(0.4)")["tilt"], 0.2)
        self.assertGreater(run_js("viewMetrics()")["yawDeg"], 48)
        self.assertTrue(run_js("armMetrics()")["shoulderInside"])
        self.assertTrue(run_js("head24Metrics()")["lowerBodySame"])

    def test_page_interactions_and_winding(self):
        for token in ["btnBlender31", "blender31Metrics",
                      "btnShader29", "btnShader30", "fresnel30",
                      "btnDrag28", "btnDrag29", "dragTarget29",
                      "btnBody27", "btnBody28", "applyBody28",
                      "btnFace26", "btnFace27", "applyFace27",
                      "btnFoot25", "btnFoot26", "applyFoot26",
                      "btnFinger24", "btnFinger25", "applyFinger25",
                      "btnHead23", "btnHead24", "applyHead24",
                      "btnArm21", "btnArm22", "applyArm22",
                      "btnFoot19", "btnFoot20", "applyFoot20",
                      "btnOldView", "btnNewView", "applyView17",
                      "stretchGroup.position.x",
                      "laughStart = performance.now()",
                      "from './three.module.js'"]:
            self.assertIn(token, HTML)
        self.assertNotIn("importmap", HTML)
        self.assertEqual(
            HTML.count("idx.push(a, a + 1, b, b, a + 1, b + 1)"), 4)


if __name__ == "__main__":
    unittest.main(verbosity=2)
