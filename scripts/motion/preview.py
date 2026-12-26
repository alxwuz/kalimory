"""Draws key poses side by side, to check the animations by eye: preview.py out.png step.id [step.id ...]
or preview.py out.png chain. Orange is the near side, grey the far side; the faint figure is halfway."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from PIL import Image, ImageDraw
import rig
from specs import load

SCALE, CELL = 1.25, (270, 270)


def draw_figure(d, m, p, at, near, far):
    s = rig.solve(p, m["view"])
    def line(pts, w, c):
        pts = [at(q) for q in pts]
        d.line(pts, fill=c, width=int(w * SCALE), joint="curve")
        for x, y in pts:
            r = w * SCALE / 2
            d.ellipse((x - r, y - r, x + r, y + r), fill=c)
    def limb(i, c):
        a, l = s["arms"][i], s["legs"][i]
        line([l[0], l[1]], 12, c); line([l[1], l[2]], 9, c); line([l[2], l[3]], 6, c)
        line([a[0], a[1]], 8.5, c); line([a[1], a[2]], 7, c)
    limb(1, far)
    hip, neck, bow = s["hip"], s["neck"], s["bow"]
    c = ((hip[0] + neck[0]) / 2 + 2 * bow[0], (hip[1] + neck[1]) / 2 + 2 * bow[1])
    curve = [((1 - t) ** 2 * hip[0] + 2 * t * (1 - t) * c[0] + t * t * neck[0], (1 - t) ** 2 * hip[1] + 2 * t * (1 - t) * c[1] + t * t * neck[1]) for t in [k / 10 for k in range(11)]]
    line(curve, 24 if m["view"] == "front" else 17, near)
    if m["view"] == "front":
        line([s["arms"][0][0], s["arms"][1][0]], 12, near)
    line([neck, s["crown"]], 7, near)
    x, y = at(s["crown"]); r = rig.HEAD * SCALE
    d.ellipse((x - r, y - r, x + r, y + r), fill=near)
    limb(0, "#7a2c00" if near != "#e8d5ca" else near)
    return s


def cell(m, p, mid=None, title=""):
    im = Image.new("RGB", CELL, "white"); d = ImageDraw.Draw(im)
    global SCALE
    pts = []
    for q in m["poses"]:
        s = rig.solve(q, m["view"])
        pts += [s["hip"], s["crown"], (s["crown"][0], s["crown"][1] + 12), (s["crown"][0] - 12, s["crown"][1]), (s["crown"][0] + 12, s["crown"][1])]
        pts += [j for limb in s["arms"] + s["legs"] for j in limb]
    for k, *v in m["props"]:
        if k in ("bar",): pts.append(tuple(v))
        if k == "bench": pts += [(v[0], v[2]), (v[1], v[3])]
    if m["floor"]: pts.append((pts[0][0], -8))
    x0, x1 = min(x for x, _ in pts), max(x for x, _ in pts); low, y1 = min(y for _, y in pts), max(y for _, y in pts)
    SCALE = min(1.25, (CELL[0] - 30) / (x1 - x0), (CELL[1] - 40) / (y1 - low)); cx = (x0 + x1) / 2
    def at(q): return (CELL[0] / 2 + (q[0] - cx) * SCALE, CELL[1] - 12 - (q[1] - low) * SCALE)
    if m["floor"]:
        d.line([(0, at((0, 0))[1] + 5), (CELL[0], at((0, 0))[1] + 5)], fill="#999", width=2)
    s = rig.solve(p, m["view"])
    grey = "#555"
    for k, *v in m["props"]:
        if k == "bar": x, y = at(v); d.ellipse((x - 5, y - 5, x + 5, y + 5), outline=grey, width=3)
        elif k == "bar_wide": d.line([at((v[0], v[2])), at((v[1], v[2]))], fill=grey, width=5)
        elif k == "bench": d.rectangle([at((v[0], v[3])), at((v[1], v[2]))], outline=grey, width=3)
        elif k in ("wall", "pole"): d.line([at((v[0], low)), at((v[0], 230))], fill=grey, width=5)
        elif k == "rings":
            for i in (0, 1): d.line([at((v[0] if m["view"] == "side" else s["arms"][i][2][0], v[1])), at(s["arms"][i][2])], fill="#aaa", width=2)
        elif k == "band": d.line([at(v[:2]), at(v[2:])], fill="green", width=3)
        elif k == "band_hand": d.line([at(v), at(s["arms"][0][2])], fill="green", width=3)
        elif k == "band_hands": d.line([at(s["arms"][0][2]), at(s["arms"][1][2])], fill="green", width=3)
        elif k == "band_foot": d.line([at(v), at(s["legs"][0][2])], fill="green", width=3)
        elif k == "band_feet": d.line([at(s["legs"][0][2]), at(s["legs"][1][2])], fill="green", width=3)
        elif k == "weight": x, y = at(s["hip"]); d.line([(x, y), (x, y + 34 * SCALE)], fill=grey, width=2); d.ellipse((x - 11 * SCALE, y + 30 * SCALE, x + 11 * SCALE, y + 52 * SCALE), fill=grey)
        elif k == "parallel": x, y = at(v); d.line([(x - 60, y), (x + 60, y)], fill=grey, width=5)
        elif k.startswith("slider"):
            for q in ([a[2] for a in s["arms"]] if k == "slider_hands" else [l[2] for l in s["legs"]]):
                x, y = at(q); d.rectangle((x - 12, y + 3, x + 12, y + 8), fill="#4a90d9")
    if mid: draw_figure(d, m, mid, at, "#e8d5ca", "#eee")
    draw_figure(d, m, p, at, "#d9561a", "#b8b8b8")
    d.text((6, 4), title, fill="black")
    return im


def main():
    out, *wanted = sys.argv[1:]
    specs = load()
    ids = [i for i in specs if i in wanted or i.split(".")[0] in wanted]
    rows = []
    for i in ids:
        m = specs[i]
        for line in rig.problems(i, m): print(line)
        ps = m["poses"]
        rows.append([cell(m, p, rig.mix(p, ps[k + 1], 0.5, m["view"], m["floor"]) if k + 1 < len(ps) else None, f"{i} {k + 1}/{len(ps)} {m['view']}") for k, p in enumerate(ps)])
    # Two or more short animations share a row, so a chain fits one picture.
    flat = [c for r in rows for c in r]
    cols = 6
    sheet = Image.new("RGB", (CELL[0] * cols, CELL[1] * ((len(flat) + cols - 1) // cols)), "white")
    for k, c in enumerate(flat): sheet.paste(c, (CELL[0] * (k % cols), CELL[1] * (k // cols)))
    sheet.save(out); print(len(ids), "steps,", len(flat), "poses ->", out, sheet.size)


main() if __name__ == "__main__" else None
