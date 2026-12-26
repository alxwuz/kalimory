"""The figure behind the exercise animations: a flat mannequin posed by where its hands and feet are.

A pose names the hip, the angle of the torso and a target for each hand and foot; elbows and knees follow
by inverse kinematics, so a planted hand stays planted while the body moves. The app draws the same figure
from the same numbers (ExerciseMotion.kt); keep the two in step.

Units: the figure stands about 170 tall. x runs right, y runs up, the floor is y = 0. Angles are degrees
anticlockwise from "pointing right": a standing torso is 90, lying on the back with the head left is 180.
"""
import math

TORSO, NECK, HEAD = 50.0, 9.0, 11.0
UPPER_ARM, FOREARM = 28.0, 27.0
THIGH, SHIN, FOOT = 42.0, 41.0, 13.0
ARM, LEG = UPPER_ARM + FOREARM, THIGH + SHIN
# Half the width between the joints when the figure faces us.
SHOULDER_HALF, HIP_HALF = 15.0, 8.0

PROPS = {
    "floor": 0,        # drawn unless the scene says otherwise
    "bar": 2,          # x, y: a horizontal bar seen end on
    "bar_wide": 3,     # x1, x2, y: a horizontal bar seen from the front
    "bench": 4,        # x1, x2, y1, y2: a box
    "wall": 1,         # x
    "pole": 1,         # x
    "rings": 2,        # x, top y: straps from there to each hand
    "band": 4,         # x1, y1, x2, y2: fixed ends; use "band_hand"/"band_foot" for one that follows
    "band_hand": 2,    # x, y: from there to the near hand
    "band_hands": 0,   # from hand to hand
    "band_foot": 2,    # x, y: from there to the near foot
    "band_feet": 0,    # from ankle to ankle
    "slider_hands": 0, # a pad under each hand
    "slider_feet": 0,  # a pad under each foot
    "weight": 0,       # a plate hanging from the hip
    "parallel": 2,     # x, y: parallel bars seen from the side, as a rail through (x, y)
}


def angles(first, second):
    """A limb by the directions of its two bones instead of where it ends: angles(thigh, shin) or
    angles(upper_arm, forearm), in degrees like everything else (270 = straight down). Its bend is worked out,
    so the elbow=/knee= argument for it is ignored. Good for kneeling, hanging and free limbs."""
    return ("angles", first, second)


def pose(hip, torso, hand, foot, *, hand2=None, foot2=None, elbow=1, elbow2=None, knee=1, knee2=None,
         toe=None, toe2=None, head=0, curve=0, hold=0, move=900):
    """One key pose.

    hip      (x, y) of the hip joint (the middle of both when facing us)
    torso    angle from hip to shoulders
    hand     (x, y) of the near hand (the figure's right-of-picture hand when facing us); hand2 the far one
    foot     (x, y) of the near ankle; foot2 the far one. Leave hand2/foot2 out to move both together
    elbow    which way it bends: 1 or -1 (1 = to the left of the line from shoulder to hand); knee the same
             for the line from hip to ankle
    toe      angle the foot points from the ankle; None = 90 degrees to the shin, toward the knee's side
    head     degrees the neck tilts from the torso line
    curve    how far the middle of the spine bows, to the left of the line hip to shoulders when positive
    hold     milliseconds to stay here; move = milliseconds to travel to the next pose
    """
    chord = 2 * math.sqrt(max((TORSO / 2) ** 2 - abs(curve) ** 2 * 0.9, 1))
    def place(limb, side, root, one, other):
        if limb[0] != "angles":
            return limb, side
        turn = (limb[2] - limb[1] + 180) % 360 - 180
        return polar(polar(root, limb[1], one), limb[2], other), (1 if turn < 0 else -1)
    # When facing us the joints stand apart; the solver adds the same offset to where such a limb ends.
    neck = polar(hip, torso, chord)
    elbow2 = elbow if elbow2 is None else elbow2
    knee2 = knee if knee2 is None else knee2
    raw = [isinstance(h, tuple) and h[0] == "angles" for h in (hand, hand2 or hand, foot, foot2 or foot)]
    if hand2 is None and raw[0]: hand2 = hand
    if foot2 is None and raw[2]: foot2, toe2 = foot, toe if toe2 is None else toe2
    hand, elbow = place(hand, elbow, neck, UPPER_ARM, FOREARM)
    foot, knee = place(foot, knee, hip, THIGH, SHIN)
    if hand2 is not None: hand2, elbow2 = place(hand2, elbow2, neck, UPPER_ARM, FOREARM)
    if foot2 is not None: foot2, knee2 = place(foot2, knee2, hip, THIGH, SHIN)
    two = hand2 is not None
    leg2 = foot2 is not None
    return dict(hip=hip, torso=torso, head=head, curve=curve, hold=hold, move=move,
                hands=[hand, hand2 if two else hand], feet=[foot, foot2 if leg2 else foot], free=raw,
                elbows=[elbow, elbow if elbow2 is None else elbow2], knees=[knee, knee if knee2 is None else knee2],
                toes=[toe, toe if toe2 is None and not leg2 else toe2])


def motion(*poses, props=(), view="side", loop="back", floor=True):
    """An animation. loop: "back" plays the poses forward then back again; "round" goes from the last to the first."""
    assert view in ("side", "front") and loop in ("back", "round")
    for p in props:
        assert p[0] in PROPS and len(p) - 1 == PROPS[p[0]], f"bad prop {p}"
    return dict(view=view, loop=loop, floor=floor, props=[list(p) for p in props], poses=list(poses))


def polar(origin, angle, length):
    a = math.radians(angle)
    return (origin[0] + math.cos(a) * length, origin[1] + math.sin(a) * length)


def bend(a, b, first, second, side):
    """The joint between a and b, and where the end really lands when b is out of reach."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    d = math.hypot(dx, dy) or 1e-6
    reach = min(max(d, abs(first - second) + 0.01), first + second - 0.01)
    ux, uy = dx / d, dy / d
    end = (a[0] + ux * reach, a[1] + uy * reach)
    along = (first ** 2 - second ** 2 + reach ** 2) / (2 * reach)
    off = math.sqrt(max(first ** 2 - along ** 2, 0)) * side
    return (a[0] + ux * along - uy * off, a[1] + uy * along + ux * off), end


def shift(end, middle, joint, free):
    return (end[0] + joint[0] - middle[0], end[1] + joint[1] - middle[1]) if free else end


def solve(p, view):
    """Every joint of a pose."""
    hip = p["hip"]
    half = abs(p["curve"])
    chord = 2 * math.sqrt(max((TORSO / 2) ** 2 - half ** 2 * 0.9, 1))
    neck = polar(hip, p["torso"], chord)
    n = polar((0, 0), p["torso"] + 90, 1)
    bow = (n[0] * p["curve"], n[1] * p["curve"])
    # The head follows the bend of the spine at its top end.
    lean = math.degrees(math.atan2(-p["curve"] * 2, chord / 2)) if p["curve"] else 0
    crown = polar(neck, p["torso"] + lean * 0.8 + p["head"], NECK + HEAD)
    wide = view == "front"
    out = dict(hip=hip, neck=neck, bow=bow, crown=crown, arms=[], legs=[])
    for i in (0, 1):
        side = (-1 if i == 0 else 1) if wide else 0
        shoulder = (neck[0] + n[0] * SHOULDER_HALF * side, neck[1] + n[1] * SHOULDER_HALF * side)
        socket = (hip[0] + n[0] * HIP_HALF * side, hip[1] + n[1] * HIP_HALF * side)
        # A limb given by angles was measured from the middle of the body: move its end with its joint.
        elbow, hand = bend(shoulder, shift(p["hands"][i], neck, shoulder, p["free"][i]), UPPER_ARM, FOREARM, p["elbows"][i])
        knee, ankle = bend(socket, shift(p["feet"][i], hip, socket, p["free"][2 + i]), THIGH, SHIN, p["knees"][i])
        shin = math.degrees(math.atan2(ankle[1] - knee[1], ankle[0] - knee[0]))
        toe = p["toes"][i]
        if toe is None:
            toe = shin + 90 * p["knees"][i]
        out["arms"].append((shoulder, elbow, hand))
        out["legs"].append((socket, knee, ankle, polar(ankle, toe, FOOT)))
        out.setdefault("toes", []).append(toe)
    return out


def neck_of(p):
    return polar(p["hip"], p["torso"], 2 * math.sqrt(max((TORSO / 2) ** 2 - abs(p["curve"]) ** 2 * 0.9, 1)))


def mix(a, b, t, view="side", floor=False):
    """Between two poses. Angles take the short way round. A joint that bends the other way in the next pose
    swings there through the depth of the picture, so for a moment the limb looks shorter.

    A planted hand or foot stays where it is. One that travels swings around its shoulder or hip, so a straight
    leg stays straight on its way up; a swing of about half a turn goes past the front of the body.
    """
    def num(x, y): return x + (y - x) * t
    def pt(x, y): return (num(x[0], y[0]), num(x[1], y[1]))
    def ang2(x, y, u): return x + ((y - x + 180) % 360 - 180) * u
    def ang(x, y): return ang2(x, y, t)
    near = a if t < 0.5 else b
    toes = [None if x is None or y is None else ang(x, y) for x, y in zip(a["toes"], b["toes"])]
    out = dict(hip=pt(a["hip"], b["hip"]), torso=ang(a["torso"], b["torso"]), head=num(a["head"], b["head"]),
               curve=num(a["curve"], b["curve"]), elbows=[num(x, y) for x, y in zip(a["elbows"], b["elbows"])], knees=[num(x, y) for x, y in zip(a["knees"], b["knees"])],
               toes=toes, free=near["free"])

    def travel(x, y, from_, to, root, side):
        if math.hypot(x[0] - y[0], x[1] - y[1]) < 1.5:
            return pt(x, y)
        first = math.degrees(math.atan2(x[1] - from_[1], x[0] - from_[0]))
        last = math.degrees(math.atan2(y[1] - to[1], y[0] - to[0]))
        turn = (last - first + 180) % 360 - 180
        if abs(turn) > 150:
            front = (180 if side == 1 else 0) if view == "front" else ang2(a["torso"], b["torso"], 0.5) - 90
            if math.cos(math.radians(first + turn / 2 - front)) < 0:
                turn -= math.copysign(360, turn)
        length = num(math.hypot(x[0] - from_[0], x[1] - from_[1]), math.hypot(y[0] - to[0], y[1] - to[1]))
        end = polar(root, first + turn * t, length)
        # A foot jumping back skims the floor; it does not swing through it.
        return (end[0], max(end[1], min(4, x[1], y[1]))) if floor else end

    neck = neck_of(out)
    out["hands"] = [travel(a["hands"][i], b["hands"][i], neck_of(a), neck_of(b), neck, i) for i in (0, 1)]
    out["feet"] = [travel(a["feet"][i], b["feet"][i], a["hip"], b["hip"], out["hip"], i) for i in (0, 1)]
    return out


def problems(name, m):
    """What is wrong with a motion, in words; empty when nothing is."""
    bad = []
    if not 1 <= len(m["poses"]) <= 6:
        bad.append("needs 1 to 6 poses")
    if m["view"] == "front" and len({tuple(p["free"]) for p in m["poses"]}) > 1:
        bad.append("facing us, a limb must use angles() in every pose or in none")
    for i, p in enumerate(m["poses"]):
        s = solve(p, m["view"])
        for k in (0, 1):
            for what, start, target, most in (("hand", s["arms"][k][0], shift(p["hands"][k], s["neck"], s["arms"][k][0], p["free"][k]), ARM),
                                              ("foot", s["legs"][k][0], shift(p["feet"][k], s["hip"], s["legs"][k][0], p["free"][2 + k]), LEG)):
                d = math.hypot(target[0] - start[0], target[1] - start[1])
                if d > most + 3:
                    bad.append(f"pose {i}: {what}{k + 1} is {d - most:.0f} out of reach")
        if m["floor"]:
            low = {"hip": s["hip"][1] - 7, "head": s["crown"][1] - HEAD + 2, "knee": min(l[1][1] for l in s["legs"]) - 3,
                   "elbow": min(a[1][1] for a in s["arms"]) - 2, "hand": min(a[2][1] for a in s["arms"]), "ankle": min(l[2][1] for l in s["legs"]) - 1,
                   "toe": min(l[3][1] for l in s["legs"]) + 1}
            for part, y in low.items():
                if y < -4:
                    bad.append(f"pose {i}: {part} is {-y:.0f} under the floor")
    return [f"{name}: {b}" for b in bad]
