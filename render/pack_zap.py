"""Paint the lightning, the bubble and a soft shadow, crop, and write the module: python pack_zap.py RENDER_DIR MODULE_DIR"""
import json, sys, os
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fx
src, dst = Path(sys.argv[1]), Path(sys.argv[2])
about = json.loads((src / "spots.json").read_text())
n = about["size"]
ppu, k = n / about["wide"], n / 390
W, H, OX, OY = (round(v * k) for v in (590, 800, 100, 390))
FLOOR = OY + n / 2 + .62 * .99756 * ppu
AX = OX + n / 2
dst.mkdir(parents=True, exist_ok=True)
for f in dst.glob("*.webp"):
    f.unlink()
clips = {}


def over(sheet, *layers):
    for layer in layers:
        sheet.alpha_composite(layer)


def clip(job):
    name, spots = job
    done = []
    last = len(spots) - 1
    for i, (hand, mid, cloud, bob) in enumerate(spots):
        im = Image.new("RGBA", (W, H))
        im.paste(Image.open(src / f"{name}_{i:03d}.png").convert("RGBA"), (OX, OY))
        hand, mid = ((x + OX, y + OY) for x, y in (hand, mid))
        size, behind, front = (W, H), [], []
        power = {"fly": 1, "takeoff": max(0, (i - 9) / 14), "touchdown": max(0, 1 - i / 13)}.get(name, 0)
        if power > .05:
            j = {"takeoff": i + 1, "touchdown": i}.get(name, i)
            b, f = fx.orbit(size, mid, n * .40, j, strength=.35 + .65 * power)
            if power < 1:
                b, f = (Image.merge("RGBA", (*x.split()[:3], x.split()[3].point(lambda v: int(v * min(1, power * 1.6))))) for x in (b, f))
            behind.append(b); front.append(f)
        if cloud > .5 and name != "turn":                                 # small bolts crackle under the cloud
            for q in range(3):
                beat = (i + q * 8) // 3
                if (beat * 7 + q * 3) % 8 < 3:
                    x = AX + ((beat * 37 + q * 53) % 80 / 100 - .40) * ppu
                    y = FLOOR - (.14 + bob) * ppu
                    p = fx.Paint(size)
                    p.bolt(fx.jag([(x, y), (x + ((beat * 13) % 9 - 4) / 60 * ppu, y + (.09 + .02 * (beat % 3)) * ppu)], .3, beat * 5 + q, 3), n / 120)
                    front.append(p.done())
        if name == "strike" and 14 <= i <= 37:                          # it gathers in the raised hand
            p, r = fx.Paint(size), n * (.05 + .07 * (i - 14) / 23)
            for q in range(5):
                a = q * 1.257 + (i // 2) * 2.1
                p.bolt(fx.jag([hand, (hand[0] + r * fx.math.cos(a), hand[1] + r * fx.math.sin(a))], .28, i // 2 * 9 + q, 2), n / 150)
            front.append(p.done())
        if name == "strike" and 38 <= i <= 51:
            spot = (AX + .64 * ppu, FLOOR)
            if i <= 45 and i != 42:                                     # it flickers once, as the real thing does
                front.append(fx.strike(size, (AX + .50 * ppu, FLOOR - 3.14 * ppu), spot, i // 2))
            else:
                p = fx.Paint(size)
                for q in range(6):
                    a, r = 3.1416 * (q + .5) / 6, n * .13 * (52 - i) / 9
                    p.bolt(fx.jag([(spot[0] + r * .4 * fx.math.cos(a), spot[1] - r * .3 * fx.math.sin(a)), (spot[0] + r * fx.math.cos(a), spot[1] - r * .8 * fx.math.sin(a))], .25, i // 2 * 7 + q, 2), n / 170)
                front.append(p.done())
        if name == "sleep" or name == "lie_down" and i > last - 6:
            grow = 1 if name == "sleep" else (i - last + 9) / 10
            front.append(fx.zball(size, (AX + .02 * ppu, FLOOR - (1.25 + bob) * ppu), .22 * ppu * grow, i if name == "sleep" else 0))
        soft = im.split()[3].filter(ImageFilter.GaussianBlur(4.5 * k)).point(lambda v: int(v * .30))
        shade = Image.new("RGBA", size, (0, 0, 0, 0))
        shade.putalpha(soft)
        moved = Image.new("RGBA", size)
        moved.paste(shade.crop((0, 0, W, round(FLOOR - 6 * k))), (0, round(6 * k)))
        out = Image.new("RGBA", size)
        over(out, moved, *behind, im, *front)
        px = np.asarray(out).astype(np.float32)
        px = np.dstack([px[..., :3] * px[..., 3:] / 255, px[..., 3]]).round().astype(np.uint8)
        px[px[..., 3] < 3] = 0
        ys, xs = np.nonzero(px[..., 3])
        x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
        file = f"{name}_{i:03d}.webp"
        Image.fromarray(px[y0:y1, x0:x1]).save(dst / file, "WEBP", lossless=True, exact=True, method=2)
        done.append({"file": file, "x": round(float(AX - x0), 2), "y": round(float(FLOOR - y0), 2)})
    return name, done


from multiprocessing import Pool
with Pool(4) as pool:
    clips = dict(pool.map(clip, about["spots"].items(), chunksize=1))
(dst / "clips.json").write_text(json.dumps({"fps": 24, "units_per_px": 1 / ppu, "body": 1.12, "clips": clips}))
print({k: len(v) for k, v in clips.items()}, f"{sum(f.stat().st_size for f in dst.iterdir()) / 1e6:.1f} MB")
