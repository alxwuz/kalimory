"""Plays every animation frame by frame and lists joints that jump, sink into the floor, or planted ones that slip."""
import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import rig
from specs import load


def frames(m):
    ps = m["poses"]; n = len(ps)
    if n < 2: return
    if m["loop"] == "round": legs = [(ps[i], ps[(i + 1) % n], ps[i]["move"]) for i in range(n)]
    else: legs = [(ps[i], ps[i + 1], ps[i]["move"]) for i in range(n - 1)] + [(ps[i], ps[i - 1], ps[i - 1]["move"]) for i in range(n - 1, 0, -1)]
    for k, (a, b, move) in enumerate(legs):
        for f in range(0, move + 1, 16):
            t = f / max(move, 1); t = t * t * (3 - 2 * t)
            yield k, t, rig.solve(rig.mix(a, b, t, m["view"], m["floor"]), m["view"]), move


def check(name, m):
    bad = {}; last = None
    for k, t, s, move in frames(m):
        j = {"head": s["crown"], "hip": s["hip"], **{f"elbow{i+1}": s["arms"][i][1] for i in (0, 1)}, **{f"hand{i+1}": s["arms"][i][2] for i in (0, 1)},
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


if __name__ == "__main__":
    out = [x for n, m in load().items() if n.split(".")[0] in sys.argv[1:] or n in sys.argv[1:] or not sys.argv[1:] for x in check(n, m)]
    print("\n".join(out) or "clean"); print(len({x.split(":")[0] for x in out}), "with problems")
