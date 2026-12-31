"""Zap: a yellow storm critter, built from simple shapes. No model file needed, only bpy.

He faces -Y; the root is turned so that he looks to the right of the picture. Heights are in units: he is about 1 tall.
"""
import math
import bpy
from mathutils import Matrix, Vector, Euler

GOLD, AMBER, CREAM = (1.0, .60, .045), (.95, .36, .02), (1.0, .86, .55)
STORM, MIST, NIGHT = (.050, .068, .185), (.50, .64, .90), (.012, .016, .05)
CYAN, RED = (.10, .75, 1.0), (.80, .012, .03)
NECK = Vector((0, 0, .44))

REST = dict(yaw=28, pitch=0, roll=0, lift=0, squash=1.0, head=(0, 0, 0), eyes="open", mouth="smile", look=(0, 0),
            left=(.30, -.13, .26), right=(-.30, -.13, .26), footl=(.13, -.05, .05), footr=(-.13, -.05, .05),
            wing=15, heart=0, glow=1.0)


def mat(name, color, rough=.55, glow=0, coat=0, attr=False):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    n = m.node_tree.nodes
    b = n["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Coat Weight"].default_value = coat
    b.inputs["Sheen Weight"].default_value = .25 if not coat else 0
    if glow:
        b.inputs["Emission Color"].default_value = (*color, 1)
        b.inputs["Emission Strength"].default_value = glow
    if attr:
        a = n.new("ShaderNodeVertexColor")
        a.layer_name = "Col"
        m.node_tree.links.new(a.outputs[0], b.inputs["Base Color"])
    return m


def mix(a, b, t):
    t = max(0, min(1, t))
    t = t * t * (3 - 2 * t)
    return tuple(x + (y - x) * t for x, y in zip(a, b))


class Zap:
    def __init__(self, size=(700, 700), wide=1.75, samples=24):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        self.scene = s = bpy.context.scene
        self.root = self.empty("root")
        self.neck = self.empty("neck", self.root, NECK)
        self.m = dict(gold=mat("gold", GOLD, attr=True), hand=mat("hand", GOLD), storm=mat("storm", STORM, .8), mist=mat("mist", MIST, .7),
                      night=mat("night", NIGHT, .12, coat=1), white=mat("white", (1, 1, 1), .3, .6), cyan=mat("cyan", CYAN, .3, 1.2),
                      iris=mat("iris", (.02, .22, .42), .12, .15, coat=1), line=mat("line", (.10, .03, .03), .6), tongue=mat("tongue", (.75, .12, .14), .5),
                      red=mat("red", RED, .22, coat=1))
        self.build()
        self.light(size, wide, samples)

    # -- parts --
    def add(self, name, data, parent, material, at=(0, 0, 0), scale=(1, 1, 1), rot=(0, 0, 0)):
        o = bpy.data.objects.new(name, data)
        self.scene.collection.objects.link(o)
        o.parent, o.location, o.scale, o.rotation_euler = parent, at, scale, rot
        if material:
            data.materials.append(material)
        return o

    def empty(self, name, parent=None, at=(0, 0, 0)):
        o = bpy.data.objects.new(name, None)
        self.scene.collection.objects.link(o)
        o.parent, o.location, o.rotation_mode = parent, at, "XYZ"
        return o

    def ball(self, name, parent, material, at, scale, rot=(0, 0, 0), shape=None, paint=None, u=64, v=40):
        scale = (scale,) * 3 if isinstance(scale, (int, float)) else scale
        verts, faces = [], []
        for j in range(v + 1):
            for i in range(u):
                a, b = math.tau * i / u, math.pi * j / v
                p = Vector((math.sin(b) * math.cos(a), math.sin(b) * math.sin(a), math.cos(b)))
                verts.append(shape(p) if shape else p)
        for j in range(v):
            for i in range(u):
                k = (i + 1) % u
                faces.append((j * u + i, (j + 1) * u + i, (j + 1) * u + k, j * u + k))
        me = bpy.data.meshes.new(name)
        me.from_pydata(verts, [], faces)
        me.shade_smooth()
        if paint:
            c = me.color_attributes.new("Col", "FLOAT_COLOR", "POINT")
            for i, p in enumerate(me.vertices):
                c.data[i].color = (*paint(p.co), 1)
        return self.add(name, me, parent, material, at, scale, rot)

    def tube(self, name, parent, material, radius):
        cu = bpy.data.curves.new(name, "CURVE")
        cu.dimensions, cu.bevel_depth, cu.bevel_resolution, cu.use_fill_caps, cu.resolution_u = "3D", radius, 8, True, 24
        return self.add(name, cu, parent, material)

    @staticmethod
    def bend(o, points, radii=None):
        cu = o.data
        cu.splines.clear()
        s = cu.splines.new("BEZIER")
        s.bezier_points.add(len(points) - 1)
        for i, (b, p) in enumerate(zip(s.bezier_points, points)):
            b.co, b.handle_left_type, b.handle_right_type = p, "AUTO", "AUTO"
            b.radius = radii[i] if radii else 1

    HEAD = (.315, .285, .275)

    def face(self, az, el, out=1.0):
        """A spot on the head, and the turn that makes a flat thing lie on it."""
        a, e = math.radians(az), math.radians(el)
        d = Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
        r = 1 / math.sqrt(sum((d[i] / self.HEAD[i]) ** 2 for i in range(3)))
        p = d * r
        n = Vector([p[i] / self.HEAD[i] ** 2 for i in range(3)]).normalized()
        return p * out + Vector((0, 0, .22)), n.to_track_quat("Z", "Y").to_euler(), n

    def build(self):
        root, neck, m = self.root, self.neck, self.m
        def body(p):
            return Vector((p.x * (1 - .16 * p.z), p.y * (1 - .16 * p.z), p.z))
        def coat(p):
            c = mix(GOLD, AMBER, (-p.z - .1) / .9)
            r = math.hypot(p.x / .62, (p.z + .12) / .78)
            return mix(CREAM, c, (r - .82) / .3) if p.y < 0 else c
        self.ball("body", root, m["gold"], (0, 0, .27), (.235, .215, .235), shape=body, paint=coat, u=128, v=96)
        def top(p):                                         # a soft storm-blue cap that fades into the gold
            return mix(GOLD, AMBER, (-p.z - .35) / .9)
        def cheeks(p):
            return Vector((p.x * (1 + .10 * max(0, -p.z)), p.y, p.z))
        self.ball("head", neck, m["gold"], (0, 0, .22), self.HEAD, shape=cheeks, paint=top, u=128, v=96)
        # A storm cloud for a collar.
        for i in range(11):
            a = math.tau * i / 11 + .2
            r = .073 + .016 * math.sin(3.7 * i)
            self.ball(f"collar{i}", root, m["storm"], (.205 * math.cos(a), .185 * math.sin(a), .425 + .012 * math.sin(2.3 * i)), (r * 1.1, r * 1.1, r * .86), u=32, v=20)
        # And a tuft of cloud on top, swept back, like a wave.
        for x, y, z, r in ((0, -.05, .485, .085), (-.075, .0, .47, .07), (.075, .0, .47, .07), (.0, .05, .52, .082), (.035, .115, .54, .056), (.055, .155, .565, .036)):
            self.ball("tuft", neck, m["storm"], (x, y, z), r, u=32, v=20)
        # Short curled horns with glowing tips, and glowing freckles.
        for s in (-1, 1):
            h = self.tube(f"horn{s}", neck, m["storm"], .040)
            pts = [Vector((s * .17, .02, .40)), Vector((s * .265, .01, .485)), Vector((s * .345, -.02, .475)), Vector((s * .365, -.05, .405)), Vector((s * .325, -.07, .365))]
            self.bend(h, pts, [1.5, 1.3, 1.0, .7, .45])
            self.ball(f"tip{s}", neck, m["cyan"], pts[-1], .026, u=24, v=16)
            for az, el, d in ((45, -13, .013), (53, -7, .010), (52, -19, .009)):
                p, turn, _ = self.face(s * az, el, .995)
                self.ball("freckle", neck, m["cyan"], p, (d, d, d * .4), turn, u=20, v=12)
        # Eyes, open and shut.
        self.eyes = {"open": [], "closed": [], "happy": []}
        for s in (-1, 1):
            p, r, n = self.face(s * 25, 3, .985)
            e = self.empty(f"eye{s}", neck, p)
            e.rotation_euler = r
            self.eyes["open"] += [self.ball("eye", e, m["night"], (0, 0, 0), (.062, .079, .022), u=48, v=24),
                                  self.ball("iris", e, m["iris"], (0, -.020, .0075), (.046, .044, .017), u=32, v=16),
                                  self.ball("shine", e, m["white"], (-.017, .030, .018), (.019, .021, .008), u=24, v=12),
                                  self.ball("shine2", e, m["white"], (.020, -.030, .020), (.009, .010, .005), u=16, v=8)]
            for kind, bow in (("closed", -1), ("happy", 1)):
                t = self.tube(kind, neck, m["line"], .010)
                self.bend(t, [self.face(s * 25 + k * 11.5, 2 + bow * 6.5 * (1 - k * k) - bow * 2, 1.005)[0] for k in (-1, -.5, 0, .5, 1)], [.5, 1, 1.15, 1, .5])
                self.eyes[kind].append(t)
        self.ball("nose", neck, m["storm"], self.face(0, -8, 1.0)[0], (.020, .014, .013), u=24, v=16)
        self.mouths = {}
        t = self.tube("smile", neck, m["line"], .008)
        self.bend(t, [self.face(k * 10, -18 - 5 * (1 - k * k), 1.006)[0] for k in (-1, -.5, 0, .5, 1)], [.6, 1, 1, 1, .6])
        self.mouths["smile"] = [t]
        p, r, _ = self.face(0, -22, .985)
        e = self.empty("mouth", neck, p)
        e.rotation_euler = r
        def grin(q):
            return Vector((q.x, q.y if q.y < 0 else q.y * .25, q.z))
        self.mouths["open"] = [self.ball("grin", e, m["line"], (0, .018, 0), (.062, .072, .014), shape=grin, u=48, v=24),
                               self.ball("tongue", e, m["tongue"], (0, -.026, .008), (.034, .022, .010), u=32, v=16)]
        # Arms and feet.
        self.arms, self.hands, self.feet = {}, {}, {}
        for side, s in (("left", 1), ("right", -1)):
            self.arms[side] = self.tube(f"arm{side}", root, m["hand"], .046)
            self.hands[side] = self.ball(f"hand{side}", root, m["storm"], (0, 0, 0), .060, u=32, v=20)
            self.feet[side] = self.ball(f"foot{side}", root, m["storm"], (0, 0, 0), (.080, .110, .052), u=40, v=24)
        # Little wings made of mist.
        self.wings = {}
        for s in (-1, 1):
            w = self.wings[s] = self.empty(f"wing{s}", root, (s * .12, .17, .36))
            for x, z, r in ((.10, .02, .070), (.20, .06, .088), (.31, .12, .080), (.40, .19, .056), (.24, -.03, .060), (.33, .03, .050)):
                self.ball("mist", w, m["mist"], (s * x, 0, z), (r, r * .42, r), u=32, v=20)
        # A tail like a puff of smoke.
        self.tail = self.empty("tailroot", root, (0, .20, .17))
        for y, z, r in ((.235, .17, .060), (.31, .20, .078), (.385, .27, .060), (.42, .335, .038)):
            self.ball("tail", self.tail, m["storm"], (0, y - .20, z - .17), r, u=32, v=20)
        # The storm cloud he floats on. It stays level, whatever he does on it.
        self.cloud = self.empty("cloud")
        thunder = mat("thunder", (.20, .26, .56), .85)
        for x, y, z, r in ((0, .02, -.01, .17), (-.20, .06, .02, .17), (.21, .05, .015, .175), (-.36, .02, .015, .135), (.375, .02, .01, .14), (-.11, -.12, -.035, .13),
                           (.12, -.13, -.04, .135), (-.27, -.10, -.03, .115), (.29, -.09, -.035, .12), (-.485, .01, -.015, .08), (.50, .01, -.02, .085), (0, -.16, -.05, .10)):
            self.ball("cloud", self.cloud, thunder, (x, y, z), (r, r, r * .92), u=40, v=24)
        # The heart he hugs.
        def heart(p):
            a = math.atan2(p.x, p.z)
            h = Vector((p.x, p.y * .62, p.z))
            h.z += .42 * abs(p.x) ** .9 * (1 if p.z > -.6 else 1) - .18
            h.x *= 1.0 - .30 * max(0, -p.z) ** 1.4
            if p.z < 0:
                h.z *= .98
            return h
        self.heart = self.ball("heart", root, m["red"], (0, -.30, .30), .2, shape=heart, u=128, v=96)

    def light(self, size, wide, samples):
        s = self.scene
        cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
        s.collection.objects.link(cam)
        s.camera = cam
        cam.data.type, cam.data.ortho_scale = "ORTHO", wide
        cam.location, cam.rotation_euler = (0, -6, .62 + 6 * math.tan(math.radians(4))), (math.radians(86), 0, 0)
        for rot, power, color, soft in (((50, 0, -35), 3.0, (1, .97, .92), .5), ((65, 0, 60), 1.1, (.75, .85, 1), .8), ((-60, 0, 200), 2.2, (.8, .9, 1), .4)):
            o = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
            o.data.energy, o.data.color, o.data.angle = power * .82, color, soft
            o.rotation_euler = [math.radians(a) for a in rot]
            s.collection.objects.link(o)
        w = s.world = bpy.data.worlds.new("w")
        w.use_nodes = True
        w.node_tree.nodes["Background"].inputs[0].default_value = (.62, .68, .80, 1)
        w.node_tree.nodes["Background"].inputs[1].default_value = .75
        s.render.engine = "CYCLES"
        s.cycles.samples, s.cycles.use_denoising = samples, True
        s.cycles.max_bounces = 4
        s.render.film_transparent = True
        s.render.resolution_x, s.render.resolution_y = size
        s.render.image_settings.color_mode = "RGBA"
        s.view_settings.view_transform = "Standard"
        s.render.use_persistent_data = True

    # -- posing --
    def pose(self, **changes):
        p = {**REST, **changes}
        turn = Matrix.Rotation(math.radians(p["roll"]), 4, "Y") @ Matrix.Rotation(math.radians(p["yaw"]), 4, "Z") @ Matrix.Rotation(math.radians(p["pitch"]), 4, "X") @ Matrix.Rotation(math.radians(p.get("twist", 0)), 4, "Z")
        mid = Vector((0, 0, .45))                           # he turns around his middle
        q = p["squash"]
        self.root.matrix_world = Matrix.Translation(Vector((p.get("x", 0), 0, p["lift"] + p.get("bob", 0))) + mid * (1 if p["roll"] or p["pitch"] else q)) @ turn @ \
            Matrix.Diagonal((q ** -.5, q ** -.5, q, 1)) @ Matrix.Translation(-mid)
        self.neck.rotation_euler = [math.radians(a) for a in p["head"]]
        for kind, parts in self.eyes.items():
            for o in parts:
                o.hide_render = kind != p["eyes"]
        for kind, parts in self.mouths.items():
            for o in parts:
                o.hide_render = kind != p["mouth"]
        for side, s in (("left", 1), ("right", -1)):
            hand, root = Vector(p[side]), Vector((s * .17, -.03, .355))
            mid_ = (root + hand) / 2 + Vector((s * .045, .01, -.035))
            self.bend(self.arms[side], [root, mid_, hand], [1.15, 1, .9])
            self.hands[side].location = hand
            foot = p["footl" if s > 0 else "footr"]
            self.feet[side].location = foot[:3]
            self.feet[side].rotation_euler = [math.radians(a) for a in (foot[3:] or (0, 0, s * 12))]
            self.wings[s].rotation_euler = (0, math.radians(-s * p["wing"]), math.radians(s * 22))
        for w in self.wings.values():
            w.scale = (p.get("fold", 1),) * 3
        self.tail.rotation_euler = [math.radians(a) for a in p.get("tail", (0, 0, 0))]
        self.tail.scale = (p.get("tuck", 1),) * 3
        c = p.get("cloud", 0)
        self.cloud.location = (0, 0, .24 + p.get("bob", 0))
        self.cloud.scale = (max(c, .001),) * 3
        for o in self.cloud.children:
            o.hide_render = c < .03
        self.heart.hide_render = not p["heart"]
        self.heart.scale = [(p["heart"] or .001) * k for k in (1, 1, 1)]
        self.heart.location = p.get("heart_at", (0, -.33, .29))
        bpy.context.view_layer.update()
        return p

    def where(self, point, parent=None):
        """The pixel of a spot on him."""
        from bpy_extras.object_utils import world_to_camera_view
        c = world_to_camera_view(self.scene, self.scene.camera, (parent or self.root).matrix_world @ Vector(point))
        r = self.scene.render
        return c.x * r.resolution_x, (1 - c.y) * r.resolution_y

    def render(self, path):
        self.scene.render.filepath = str(path)
        bpy.ops.render.render(write_still=True)
