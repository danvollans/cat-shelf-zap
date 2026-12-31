"""Zap's moves: a list of poses for each clip, 24 a second. Every move starts and ends in the idle pose."""
import math
from zap_rig import REST
S = math.sin
TAU = math.tau

UP = .33                 # he lives on his cloud, this high above the shelf
FLY = dict(cloud=0, lift=.36, yaw=36, pitch=12, wing=30, left=(.36, -.12, .42), right=(-.34, -.14, .40), footl=(.12, .06, .02, 40, 0, 10), footr=(-.12, .10, .04, 40, 0, -10), head=(-8, 0, 0))
SLEEP = dict(yaw=100, pitch=-84, twist=-34, lift=UP - .125, wing=30, fold=.55, tuck=.5, tail=(0, 0, 60), head=(0, 0, -8), left=(.25, -.20, .26), right=(-.16, -.27, .30), footl=(.13, -.12, .02), footr=(-.13, -.16, .05))
SIT = dict(squash=.90, lift=UP - .02, pitch=-24, yaw=60, footl=(.14, -.20, .05), footr=(-.14, -.20, .05), left=(.27, -.14, .22), right=(-.27, -.14, .22))
HUG = dict(heart=.20, left=(.15, -.43, .25), right=(-.15, -.43, .25), head=(10, 8, 0))
EXTRA = dict(twist=0, fold=1, tuck=1, tail=(0, 0, 0), x=0, heart_at=(0, -.33, .29))
BASE = {**REST, **EXTRA, "lift": UP, "cloud": 1, "bob": 0, "footl": (.13, -.05, .05, 0, 0, 12), "footr": (-.13, -.05, .05, 0, 0, -12)}


def ease(t):
    t = max(0, min(1, t))
    return t * t * (3 - 2 * t)


def full(p):
    out = {**BASE, **p}
    for k, s in (("footl", 12), ("footr", -12)):
        if len(out[k]) == 3:
            out[k] = (*out[k], 0, 0, s)
    return out


def blend(a, b, t):
    a, b, t, out = full(a), full(b), ease(t), {}
    for k in a:
        if isinstance(a[k], str):
            out[k] = a[k] if t < .5 else b[k]
        elif isinstance(a[k], tuple):
            out[k] = tuple(x + (y - x) * t for x, y in zip(a[k], b[k]))
        else:
            out[k] = a[k] + (b[k] - a[k]) * t
    return out


def plus(p, **d):
    p = full(p)
    for k, v in d.items():
        p[k] = tuple(x + y for x, y in zip(p[k], (*v, 0, 0, 0))) if isinstance(v, tuple) else v if isinstance(v, str) else p[k] + v
    return p


def breathe(i, n=48):
    a = TAU * i / n
    p = plus({}, bob=.030 * S(a), roll=1.6 * S(a + .9) - 1.6 * S(.9), squash=.014 * S(a), head=(1.5 * S(a - .6), 2.5 * S(a), 0), wing=5 * S(2 * a), left=(0, 0, .012 * S(a)), right=(0, 0, .012 * S(a)), tail=(6 * S(a), 0, 8 * S(a)))
    return p


def clips():
    out = {}
    idle = [breathe(i) for i in range(48)]
    for i in (30, 31, 32):
        idle[i]["eyes"] = "closed"
    out["idle"] = idle
    rest = idle[0]

    def hover(i, wild=1):
        a = TAU * i / 24
        return plus(FLY, lift=.028 * S(a), wing=26 * S(4 * a), roll=4 * S(a + 1) * wild, left=(0, 0, .025 * S(a + 2)), right=(0, 0, .025 * S(a + 2.6)),
                    footl=(0, .02 * S(a), 0, 8 * S(a + 1)), footr=(0, .02 * S(a + 2), 0, 8 * S(a + 3)), tail=(12 * S(a), 0, 0), mouth="open")
    crouch = plus({}, squash=-.17, head=(8, 0, 0), wing=-15)
    out["takeoff"] = [blend(rest, crouch, i / 7) for i in range(8)] + [blend(crouch, hover(i + 8), i / 15) for i in range(16)]
    out["fly"] = [hover(i) for i in range(24)]
    out["touchdown"] = [blend(hover(i), crouch, i / 13) for i in range(14)] + [blend(crouch, rest, i / 9) for i in range(10)]

    out["turn"] = [blend(rest, {**rest, "yaw": -28}, i / 9) for i in range(10)]

    call = dict(yaw=44, left=(.17, -.20, .80), right=(-.30, -.10, .20), head=(-14, 0, 0), wing=38, squash=1.05, mouth="open")
    slam = dict(yaw=44, left=(.24, -.40, .30), right=(-.32, .02, .34), head=(10, 0, 0), wing=-5, squash=.90, mouth="open")
    st = [blend(rest, plus(crouch, yaw=10), i / 7) for i in range(8)]
    st += [blend(plus(crouch, yaw=10), call, i / 9) for i in range(10)]
    st += [plus(call, left=(.012 * S(i * 2.4), 0, .012 * S(i * 1.9)), roll=.8 * S(i * 2.1)) for i in range(16)]
    st += [blend(call, slam, i / 4) for i in range(5)]                      # 34..38, strikes from 38
    st += [plus(slam, roll=1.2 * S(i * 2.6) * (1 - i / 14)) for i in range(14)]
    cheer = dict(yaw=24, left=(.36, -.10, .54), right=(-.36, -.10, .54), eyes="happy", mouth="open", wing=36)
    st += [blend(slam, cheer, i / 9) for i in range(10)] + [plus(cheer, lift=.05 * abs(S(math.pi * i / 8))) for i in range(16)] + [blend(cheer, rest, i / 11) for i in range(12)]
    out["strike"] = st

    dance = []
    for i in range(96):                                                       # eight beats of half a second
        a, beat = TAU * i / 24, i // 48
        up = abs(S(a))
        s = S(a)
        p = dict(yaw=14 if beat == 0 else 14 + 360 * ease((i - 48) / 24) if i < 72 else 14, roll=10 * s, lift=UP + .05 * up, squash=.95 + .09 * up, eyes="happy", mouth="open",
                 left=(.34, -.12, .38 + .20 * s), right=(-.34, -.12, .38 - .20 * s), head=(4 * S(2 * a), -13 * s, 0), wing=20 + 18 * S(2 * a),
                 footl=(.14, -.06, .05 + .10 * max(0, -s), -22 * max(0, -s), 0, 14), footr=(-.14, -.06, .05 + .10 * max(0, s), -22 * max(0, s), 0, -14), tail=(0, 0, 22 * s))
        if i >= 72:
            p.update(left=(.32, -.14, .54 + .05 * S(2 * a)), right=(-.32, -.14, .54 + .05 * S(2 * a)))
        dance.append(full(p))
    for i in range(10):
        dance[i] = blend(rest, dance[i], (i + 1) / 10)
    out["dance"] = dance + [blend(dance[-1], rest, (i + 1) / 10) for i in range(10)]

    def snore(i):
        a = TAU * i / 48
        return plus(SLEEP, bob=.022 * S(a), squash=.022 * S(a), left=(0, -.012 * S(a), .010 * S(a)), right=(0, -.012 * S(a + .4), 0), footl=(0, .010 * S(a + 1), 0, 7 * S(a)), footr=(0, .010 * S(a + 2), 0, 7 * S(a + 1)), eyes="closed")
    yawn = dict(eyes="closed", mouth="open", head=(-12, 0, 0), left=(.33, -.10, .50), right=(-.33, -.10, .50), squash=1.05)
    down = [blend(rest, yawn, i / 9) for i in range(10)] + [full(yawn)] * 5 + [blend(yawn, SIT, i / 11) for i in range(12)]
    for p in down[-9:]:
        p["eyes"], p["mouth"] = "closed", "smile"
    sit = {**SIT, "eyes": "closed"}
    down += [blend(sit, snore(0), i / 13) for i in range(14)]
    for p in down[-14:]:
        p["eyes"] = "closed"
    out["lie_down"], out["sleep"] = down, [snore(i) for i in range(48)]

    hug = []
    reach = dict(left=(.26, -.34, .36), right=(-.26, -.34, .36), heart=.04, eyes="open", mouth="open", heart_at=(0, -.36, .52))
    big = dict(left=(.25, -.40, .30), right=(-.25, -.40, .30), heart=.235, mouth="open", heart_at=(0, -.40, .33))
    tight = {**HUG, "eyes": "happy"}
    hug += [blend({**rest, "heart_at": (0, -.36, .52)}, reach, i / 9) for i in range(10)]
    hug += [blend(reach, big, i / 9) for i in range(10)] + [blend(big, tight, i / 11) for i in range(12)]
    for i in range(72):
        a = TAU * i / 36
        k = min(1, i / 8, (71 - i) / 8)
        hug.append(plus(tight, roll=5 * S(a) * k, head=(0, 3 * S(a + .5) * k, 0), heart=.012 * k * max(0, S(TAU * i / 18)), wing=6 * S(2 * a) * k, squash=.012 * S(2 * a) * k))
    away = {**rest, "heart": .001, "heart_at": (0, -.36, .50), "eyes": "happy"}
    hug += [blend(tight, away, i / 13) for i in range(14)] + [rest] * 2
    out["hug"] = hug
    return {k: [full(p) for p in v] for k, v in out.items()}


if __name__ == "__main__":
    print({k: len(v) for k, v in clips().items()}, sum(len(v) for v in clips().values()))
