"""Render Zap: python make_zap.py OUT [--part i/n] [--only fly,hug] [--every N] [--full]"""
import argparse, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from zap_rig import Zap
from zap_clips import clips
ap = argparse.ArgumentParser()
ap.add_argument("out"); ap.add_argument("--part", default="0/1"); ap.add_argument("--only"); ap.add_argument("--every", type=int, default=1); ap.add_argument("--full", action="store_true"); ap.add_argument("--threads", type=int)
a = ap.parse_args()
n, k = (780, 16) if a.full else (390, 12)
z = Zap(size=(n, n), wide=1.9, samples=k)
i, parts = map(int, a.part.split("/"))
z.scene.render.threads_mode, z.scene.render.threads = "FIXED", a.threads or max(1, (os.cpu_count() or 4) // parts)
os.makedirs(a.out, exist_ok=True)
jobs = [(c, j, p) for c, v in clips().items() if not a.only or c in a.only.split(",") for j, p in enumerate(v) if j % a.every == 0]
if i == 0:                              # where the raised hand and his middle are, for the lightning
    import json
    spots = {}
    for c, v in clips().items():
        spots[c] = []
        for p in v:
            z.pose(**p)
            spots[c].append([[round(q, 1) for q in z.where(at)] for at in (p["left"], (0, 0, .42))] + [p["cloud"], p["bob"]])
    json.dump({"size": n, "wide": 1.9, "spots": spots}, open(f"{a.out}/spots.json", "w"))
for c, j, p in jobs[i::parts]:
    f = f"{a.out}/{c}_{j:03d}.png"
    if not os.path.exists(f):
        z.pose(**p); z.render(f)
