"""Plays every animation frame by frame and lists joints that jump, sink into the floor, or planted ones that slip."""
import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import rig
from specs import load


def frames(m):
    for k, (a, b, _, move, s, e) in enumerate(rig.path(m)):
        for f in range(0, move + 1, 16):
            t = rig.ease(f / max(move, 1), s, e)
            yield k, t, rig.solve(rig.mix(a, b, t, m), m), move


def check(name, m):
    bad = {}; last = None
    for k, t, s, move in frames(m):
        j = {"head": s["head"], "hip": s["hip"], **{f"elbow{i+1}": s["arms"][i][1] for i in (0, 1)}, **{f"hand{i+1}": s["arms"][i][2] for i in (0, 1)},
             **{f"knee{i+1}": s["legs"][i][1] for i in (0, 1)}, **{f"ankle{i+1}": s["legs"][i][2] for i in (0, 1)}}
        if m["floor"]:
            for n, p in j.items():
                if p[1] < (-7 if n != "head" else 0): bad[f"{n} under the floor in move {k}"] = max(bad.get(f"{n} under the floor in move {k}", 0), -p[1])
        if last and last[0] == k:
            for n, p in j.items():
                d = math.dist(p, last[1][n]); limit = max(9, 16 * 600 / max(move, 60))
                if d > limit: bad[f"{n} jumps in move {k} at {t:.2f}"] = d
        last = (k, j)
    return [f"{name}: {w} ({v:.0f})" for w, v in bad.items()]


def slides(name, m):
    """Hands and feet that stay on the floor from one pose to the next but are not in the same place."""
    if not m["floor"] or any(p[0].startswith("slider") for p in m["props"]): return []
    def touching(p):
        s = rig.solve(p, m); out = {}
        for i in (0, 1):
            hand = s["arms"][i][2]
            if hand[1] <= 3.5: out[f"hand{i + 1}"] = hand
            ankle, toe = s["legs"][i][2], s["legs"][i][4]
            # The ball of the foot: it stays when the heel lifts.
            ball = rig.add(rig.add(ankle, toe, 10), rig.square((0, -1, 0), toe) if abs(toe[1]) < .95 else (0, 0, 0), 3.5)
            if ball[1] <= 1.5 and toe[1] < .3: out[f"foot{i + 1}"] = ball
        return out
    bad = {}
    for k, (a, b, *_) in enumerate(rig.path(m)):
        x, y = touching(a), touching(b)
        for n in x.keys() & y.keys():
            d = math.hypot(x[n][0] - y[n][0], x[n][2] - y[n][2])
            if d > 2.5: bad.setdefault(n, (d, k)); bad[n] = max(bad[n], (d, k))
    return [f"{name}: {n} slides {d:.0f} along the floor in move {k}" for n, (d, k) in sorted(bad.items())]


if __name__ == "__main__":
    # An exercise that crosses the floor never slides; --slides lists it for every other one too, where some of it is meant.
    everywhere = "--slides" in sys.argv
    if everywhere: sys.argv.remove("--slides")
    out = [x for n, m in load().items() if n.split(".")[0] in sys.argv[1:] or n in sys.argv[1:] or not sys.argv[1:] for x in check(n, m) + (slides(n, m) if m["travel"] or n.startswith("crawl.") or everywhere else [])]
    print("\n".join(out) or "clean"); print(len({x.split(":")[0] for x in out}), "with problems")
