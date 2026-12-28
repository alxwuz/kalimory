"""Writes the exercise animations into the app: generate.py [--check] [repo]. Every step of the catalogue needs one."""
import json
import re
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import rig
from specs import load

args = [a for a in sys.argv[1:] if a != "--check"]
root = Path(args[0] if args else Path(__file__).resolve().parents[2])
catalogue = (root / "app/src/main/java/io/github/gonbei774/calisthenicsmemory/data/catalogue/Catalogue.kt").read_text(encoding="utf-8")
ids = re.findall(r'CatalogueStep\(\s*"([\w.]+)"', catalogue)
motions = {k: v for k, v in load().items()}
bad = [f"{i}: no animation" for i in ids if i not in motions] + [f"{i}: not a step of the catalogue" for i in motions if i not in ids]
for i, m in motions.items():
    bad += rig.problems(i, m)
if bad:
    sys.exit("\n".join(bad))


def short(x):
    x = round(float(x), 2)
    return int(x) if x == int(x) else x


def row(p):
    """The order ExerciseMotions.pose reads."""
    flat = [*p["hip"], *(p[k] for k in ("torso", "tilt", "twist", "hip_twist", "head", "nod", "look", "curve", "splay", "shrug", "hip_tilt", "hold", "move")),
            *p["hands"][0], *p["hands"][1], *p["feet"][0], *p["feet"][1], *p["elbows"], *p["knees"],
            *(999 if t is None else t for t in p["toes"]), sum(1 << k for k, f in enumerate(p["free"]) if f)]
    return [short(v) for v in flat]


out = {}
for i in ids:
    m, e = motions[i], {}
    if m["view"] == "front": e["facing"] = True
    if m["loop"] == "round": e["round"] = True
    if not m["floor"]: e["floor"] = False
    if m["mirror"]: e["mirror"] = True
    e["yaw"] = short(m["yaw"])
    props = [{"kind": p[0].upper(), **({"at": [short(v) for v in p[1:]]} if len(p) > 1 else {})} for p in m["props"] if p[0] != "floor"]
    if props: e["props"] = props
    e["poses"] = [row(p) for p in m["poses"]]
    if m["close"]: e["close"] = True
    if m["still"] is not None: e["still"] = m["still"]
    if m["steps"] and not m["travel"]: e["steps"] = True
    if m["travel"]: e["travel"] = short(m["travel"])
    if m["poses"][0]["fingers"]: e["hands"] = [[short(v) for way in p["fingers"] for v in way] + [short(p["grip"])] for p in m["poses"]]
    out[i] = e
text = "{\n" + ",\n".join(f"{json.dumps(k)}:{json.dumps(v, separators=(',', ':'))}" for k, v in out.items()) + "\n}\n"
# Where the joints are at two moments of each motion, so ExerciseMotionTest can prove the app does the same sums.
SAMPLES = (0.37, 0.71)
samples = {}
for i in ids:
    m = motions[i]
    joints = [rig.at(m, int(rig.duration(m) * f)) for f in SAMPLES]
    samples[i] = [[round(v, 1) for p in (j["hip"], j["neck"], j["head"], *(q for limb in j["arms"] + j["legs"] for q in limb[1:3]), *(limb[4] for limb in j["legs"])) for v in p] for j in joints]
sample_text = "{\n" + ",\n".join(f"{json.dumps(k)}:{json.dumps(v, separators=(',', ':'))}" for k, v in samples.items()) + "\n}\n"
target = root / "app/src/main/res/raw/exercise_motions.json"
proof = root / "app/src/test/resources/exercise_motion_samples.json"
if "--check" in sys.argv:
    if any(not path.exists() or path.read_text(encoding="utf-8") != wanted for path, wanted in ((target, text), (proof, sample_text))):
        sys.exit("exercise_motions.json does not match scripts/motion: run python3 scripts/motion/generate.py")
else:
    target.write_text(text, encoding="utf-8")
    proof.write_text(sample_text, encoding="utf-8")
print(len(out), "animations,", len(text) // 1024, "KB")
