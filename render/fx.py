"""Zap's lightning, and other things that are painted over the rendered pictures."""
import math, random
from PIL import Image, ImageDraw, ImageFilter
K = 3
VIOLET, BLUE, CYAN, CORE = (88, 40, 215), (52, 92, 255), (120, 232, 255), (255, 255, 238)


def jag(points, amount, seed, rounds=3):
    """Break a path into the zigzag of a lightning bolt."""
    rnd = random.Random(seed)
    for _ in range(rounds):
        out = [points[0]]
        for (ax, ay), (bx, by) in zip(points, points[1:]):
            d = math.dist((ax, ay), (bx, by))
            k = rnd.uniform(-1, 1) * amount * d
            out += [((ax + bx) / 2 - (by - ay) / max(d, 1e-6) * k, (ay + by) / 2 + (bx - ax) / max(d, 1e-6) * k), (bx, by)]
        points = out
    return points


class Paint:
    """A see-through sheet the size of the picture, drawn three times too large."""
    def __init__(self, size):
        self.size = size
        self.img = Image.new("RGBA", (size[0] * K, size[1] * K), (*BLUE, 0))
        self.halo = Image.new("L", size, 0)

    def line(self, d, pts, w, fill, taper):
        n = len(pts) - 1
        for i, (a, b) in enumerate(zip(pts, pts[1:])):
            k = w * (1 - .75 * i / n if taper else 1)
            d.line([(a[0] * K, a[1] * K), (b[0] * K, b[1] * K)], fill=fill, width=max(1, round(k * K)))
            for x, y in (a, b):
                r = k * K / 2
                d.ellipse([x * K - r, y * K - r, x * K + r, y * K + r], fill=fill)

    def bolt(self, pts, w, taper=True, alpha=1.0):
        d = ImageDraw.Draw(self.img)
        for k, c in ((2.3, VIOLET), (1.7, BLUE), (1.0, CYAN), (.45, CORE)):
            self.line(d, pts, w * k, (*c, round(255 * alpha)), taper)
        ImageDraw.Draw(self.halo).line(pts, fill=round(200 * alpha), width=max(1, round(w * 3)), joint="curve")

    def done(self):
        out = Image.new("RGBA", self.size, (*VIOLET, 0))
        out.putalpha(self.halo.filter(ImageFilter.GaussianBlur(self.size[0] / 60)).point(lambda v: int(v * .75)))
        top = self.img.convert("RGBa").resize(self.size, Image.LANCZOS).convert("RGBA")
        return Image.alpha_composite(out, top)


def orbit(size, at, r, i, frames=24, strength=1.0):
    """Bolts that circle around him: (behind, in front)."""
    back, front = Paint(size), Paint(size)
    for k, (lean, high, wide, way) in enumerate(((-14, -.62, .74, 1), (16, .34, 1.08, -1), (-8, .74, .84, 1))):
        lean, turn = math.radians(lean), math.tau * (way * i / frames + k * .29)
        for part in range(2):
            ring = []
            for j in range(15):
                a = turn + math.pi * part + way * 2.1 * j / 14
                x, y = r * wide * math.cos(a), r * .30 * math.sin(a) + r * high
                ring.append(((at[0] + x * math.cos(lean) - y * math.sin(lean), at[1] + x * math.sin(lean) + y * math.cos(lean)), math.sin(a)))
            rough = jag([p for p, _ in ring], .20, (i // 2) * 31 + k * 7 + part, 1)
            deep = [d for (_, d), n in zip(ring, range(15)) for _ in (0, 1)][:len(rough)]
            for sheet, side in ((back, -1), (front, 1)):
                run = []
                for q, d in zip(rough + [None], deep + [None]):
                    if q and d * side >= 0:
                        run.append(q)
                    else:
                        if len(run) > 2:
                            sheet.bolt(run, size[0] / 118 * strength)
                        run = []
    return back.done(), front.done()


def strike(size, top, ground, i):
    p = Paint(size)
    way = jag([top, ((top[0] * .4 + ground[0] * .6) + size[0] * .04, (top[1] + ground[1]) / 2), ground], .16, i + 5, 4)
    rnd = random.Random(i)
    for n in (5, 9, 14, 20):
        x, y = way[min(n, len(way) - 1)]
        s = rnd.choice((-1, 1))
        p.bolt(jag([(x, y), (x + s * size[0] * .07, y + size[1] * .06), (x + s * size[0] * .10, y + size[1] * .13)], .2, n + i, 2), size[0] / 170)
    p.bolt(way, size[0] / 62, taper=False)
    for k in range(9):
        a = math.pi * (k + .5) / 9
        q = size[0] * rnd.uniform(.05, .12)
        p.bolt(jag([ground, (ground[0] + q * math.cos(a), ground[1] - q * .7 * math.sin(a))], .2, k + i, 2), size[0] / 150)
    return p.done()


def zball(size, at, r, i, frames=48):
    """A comic bubble with lightning for Zs."""
    img = Image.new("RGBA", (size[0] * K, size[1] * K), (255, 255, 255, 0))
    d = ImageDraw.Draw(img)
    X, Y, R = at[0] * K, at[1] * K, r * K
    ink = (34, 30, 74, 255)
    for grow, c in ((R * .075, ink), (0, (238, 246, 255, 255))):
        for k in range(9):
            a = math.tau * k / 9
            q = R * .36 + grow
            x, y = X + R * .72 * math.cos(a), Y + R * .66 * math.sin(a)
            d.ellipse([x - q, y - q, x + q, y + q], fill=c)
        d.ellipse([X - R * .75, Y - R * .7, X + R * .75, Y + R * .7], fill=c)
        for x, y, q in ((-.80, 1.15, .15), (-1.0, 1.45, .09)):
            d.ellipse([X + R * x - R * q - grow, Y + R * y - R * q - grow, X + R * x + R * q + grow, Y + R * y + R * q + grow], fill=c)
    t = math.tau * i / frames
    for k, (x, y, s) in enumerate(((-.50, .34, .30), (-.02, .02, .42), (.50, -.36, .54))):
        y += .05 * math.sin(t + k * 1.6)
        # Each Z is a bolt: a slanted stroke with sharp ends.
        z = [(-.50, -.50), (.55, -.62), (.02, .16), (.62, .06), (.30, .52), (-.62, .62), (-.06, -.14), (-.58, -.06)]
        pts = [(X + R * (x + s * a), Y + R * (y + s * b)) for a, b in z]
        d.line(pts + pts[:2], fill=ink, width=round(R * .11), joint="curve")
        d.polygon(pts, fill=(255, 205, 30, 255))
        mid = [(X + R * (x + s * a * .55), Y + R * (y + s * b * .55)) for a, b in z]
    return img.convert("RGBa").resize(size, Image.LANCZOS).convert("RGBA")
