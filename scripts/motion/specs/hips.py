"""Animations: the hips group."""
import math

import rig
from rig import angles, motion, polar, pose

MOTIONS = {}


def add(step, *poses, **scene):
    # An elbow or knee turns the short way round to where it is wanted next.
    for before, after in zip(poses, poses[1:]):
        for k, (was, now) in enumerate(zip(before["flares"], after["flares"])):
            if was is not None and now is not None:
                after["flares"][k] = was + (now - was + 180) % 360 - 180
    MOTIONS[step] = motion(*poses, **scene)


def aim(view, p, hand=None, hand2=None, foot=None, foot2=None):
    """Turns an elbow or knee so that it lies towards the given point in space, keeping both ends where they are."""
    joints = (hand, hand2, foot, foot2)
    s = rig.solve(motion(p, view=view)["poses"][0], {"view": view})
    for k, want in enumerate(joints):
        if want is None:
            continue
        limb = s["arms"][k] if k < 2 else s["legs"][k - 2]
        root, end = limb[0], limb[2]
        u = rig.norm(rig.add(end, root, -1))
        way = rig.square(rig.add(want, root, -1), u)
        outward = rig.Z if view == "front" else (0, 0, 1 if k % 2 == 0 else -1)
        left = rig.norm((-u[1], u[0], 0)) if math.hypot(u[0], u[1]) > 0.05 else s["up"]

        def fit(b):
            c, n = math.cos(math.radians(b)), math.sin(math.radians(b))
            return rig.dot(rig.square(rig.add(tuple(v * c for v in left), outward, n), u), way)

        p["sides"][k] = 1
        p["flares"][k] = max((b / 2 for b in range(-360, 361)), key=fit)
    return p


# ============================================================ hinge
# Lying on the back, head left. The shoulders stay at (-50, 9).
def lift(a):
    """Hip and torso when the body is raised `a` degrees about the shoulders."""
    return (-50 + 50 * math.cos(math.radians(a)), 9 + 50 * math.sin(math.radians(a))), 180 + a


def supine(a, near, far=None, *, hand=(4, 2), toe=0, toe2=None, **kw):
    hip, torso = lift(a)
    kw.setdefault("head", -a)
    return pose(hip, torso, hand, near, foot2=far or near, toe=toe, toe2=toe if toe2 is None else toe2, **kw)


# Feet close, shins upright at the top, straight from knees to shoulders.
add("hinge.bridge",
    supine(0, (35, 4), hold=350, move=1000),
    supine(23, (35, 4), hold=800, move=1400),
    loop="round")

# The free leg stays straight, thigh beside the working thigh.
add("hinge.single_bridge",
    supine(0, (33, 4), angles(54, 54), toe2=130, hold=350, move=1000),
    supine(23, (33, 4), angles(27, 27), toe2=105, hold=1000, move=1500),
    loop="round")


# Upper back on the bench edge at (-40, 36); the torso turns about it. Free knee bent towards the chest.
def thrust(drop, free, head, **kw):
    r = math.radians(drop)
    hip = (-40 + 40 * math.cos(r) + 9 * math.sin(r), 36 - 40 * math.sin(r) + 9 * math.cos(r))
    return pose(hip, 180 - drop, (-52, 40, 40), (43, 4), foot2=free, hand2=(-52, 40, -40), toe=0, toe2=10,
                head=head, nod=14, elbow=1, flare=75, **kw)


add("hinge.hip_thrust",
    thrust(45, angles(100, 5), 0, hold=300, move=500),
    thrust(22, angles(91, -2), -12, move=500),
    thrust(0, angles(82, -10), -28, hold=800, move=1500),
    thrust(22, angles(91, -2), -12, move=100),
    props=[("bench", -76, -40, 0, 36)], loop="round", yaw=22)

# Hips stay off the floor while both heels slide out and back.
add("hinge.slider_curl",
    supine(24, (35, 6), toe=40, hold=350, move=900),
    supine(18, (55, 6), toe=55, move=900),
    supine(12, (74, 6), toe=68, hold=200, move=600),
    supine(17, (55, 6), toe=55, move=600),
    props=[("slider_feet",)], loop="round")


# Knees at (0, 6), ankles held under the pad; straight from knee to head at `lean` degrees above the floor.
def nordic(lean, hand, **kw):
    hip = polar((0, 6), lean, 42)
    return pose(hip, lean, hand, angles(lean + 180, 176), toe=200, **kw)


ANCHOR = ("bench", -50, -33, 13, 24)
FLOOR_HANDS = (95, 2, 19)
add("hinge.nordic_negative",
    nordic(90, (17, 84, 13), elbow=-1, hold=500, move=1700),
    nordic(62, (60, 68, 15), elbow=-1, move=1700),
    nordic(36, (94, 30, 17), elbow=-1, move=500),
    nordic(27, FLOOR_HANDS, elbow=-1, flare=45, move=350),
    nordic(12, FLOOR_HANDS, elbow=-1, flare=45, hold=300, move=500),
    nordic(27, FLOOR_HANDS, elbow=-1, flare=45, move=450),
    nordic(62, (60, 68, 15), elbow=-1, move=500),
    props=[ANCHOR], loop="round")

# No hand touches the floor: down under control and straight back up.
add("hinge.nordic",
    nordic(90, (16, 80, 13), elbow=-1, flare=30, hold=500, move=1500),
    nordic(58, (68, 64, 16), elbow=-1, flare=30, move=1500),
    nordic(25, (102, 33, 19), elbow=-1, flare=35, hold=250, move=1100),
    nordic(58, (68, 64, 16), elbow=-1, flare=30, move=900),
    props=[ANCHOR], loop="round")


# ============================================================ standing hinge
def local(hip, torso, down, forward, z):
    """A point beside the trunk: `down` from the neck towards the hip, `forward` out of the chest."""
    neck = polar(hip, torso, 50)
    a = polar(neck, torso + 180, down)
    return (*polar(a, torso - 90, forward), z)


def on_hips(hip, torso, **kw):
    return pose(hip, torso, local(hip, torso, 43, 1, 13), (0, 4), hand2=local(hip, torso, 43, 1, -13), toe=0,
                elbow=-1, flare=65, **kw)


add("standing_hinge.wall_touch",
    on_hips((0, 86.8), 90, hold=500, move=750),
    on_hips((-12, 85), 62, move=700),
    on_hips((-21, 81), 36, hold=500, move=750),
    props=[("wall", -30)], yaw=14)


def crossed_arms(hip, torso, **kw):
    p = pose(hip, torso, local(hip, torso, 9, 12, -9), (0, 4), hand2=local(hip, torso, 13, 12, 9), toe=0, **kw)
    return aim("side", p, hand=local(hip, torso, 22, 14, 17), hand2=local(hip, torso, 25, 13, -17))


add("standing_hinge.good_morning",
    crossed_arms((0, 86.8), 90, hold=350, move=850),
    crossed_arms((-14, 84), 48, move=850),
    crossed_arms((-22, 79), 10, hold=350, move=1000))


# Front (near) foot flat, back foot half a step behind on its toes, as a kickstand.
def staggered(hip, torso, **kw):
    return pose(hip, torso, angles(270, 270), (3, 4), foot2=(-22, 11), toe=0, toe2=-55, elbow=-1, **kw)


add("standing_hinge.staggered",
    staggered((-1, 85.5), 90, hold=350, move=750),
    staggered((-11, 83), 58, move=750),
    staggered((-17, 78), 26, hold=400, move=1000))


# Facing us but seen from the side: the wall is beside the figure, behind it. z is forward.
def beside_wall(hip_y, hip_z, tilt, free, hand_y, hand_z, **kw):
    neck_y = hip_y + 50 * math.cos(math.radians(tilt))
    neck_z = hip_z + 50 * math.sin(math.radians(tilt))
    p = pose((0, hip_y, hip_z), 90, (31, hand_y, hand_z), free, hand2=(-15.5, neck_y - 54, neck_z + 1),
             foot2=(-8, 4, 0), tilt=tilt, **kw)
    return aim("front", p, hand=(40, neck_y - 30, neck_z - 20), hand2=(-30, neck_y - 25, neck_z - 10),
               foot=(8, 45, 8) if free[2] > -30 else (8, hip_y - 40, hip_z - 40), foot2=(-8, 45, 30))


add("standing_hinge.supported_single",
    beside_wall(87, -1, 2, (8, 9, -9), 108, 14, hold=400, move=850),
    beside_wall(84, -6, 40, (8, 40, -68), 98, 26, move=850),
    beside_wall(81, -10, 74, (8, 76, -92), 73, 45, hold=500, move=1200),
    props=[("wall", 34)], view="front", yaw=-56)


def single_leg(hip, torso, hand, free, hand2=None, **kw):
    return pose(hip, torso, hand, (0, 4), hand2=hand2, foot2=free, toe=0, elbow=-1, **kw)


add("standing_hinge.single",
    single_leg((0, 86.8), 90, angles(270, 270), (-9, 12), toe2=-35, hold=400, move=850),
    single_leg((-7, 84), 46, angles(268, 268), angles(228, 228), toe2=300, move=850),
    single_leg((-10, 82), 6, angles(266, 266), angles(184, 184), toe2=275, hold=500, move=1200))


# Arms straight out to the sides, body and back leg level: a T.
def tee(hip, torso, free, spread, **kw):
    neck = polar(hip, torso, 50)
    out = 55 * math.sin(math.radians(spread))
    drop = 55 * math.cos(math.radians(spread))
    hand = (neck[0], neck[1] - drop, 15.5 + out)
    return pose(hip, torso, hand, (0, 4), foot2=free, toe=0, elbow=-1, flare=90, **kw)


add("standing_hinge.t_hold",
    tee((-2, 86), 80, angles(245, 245), 20, toe2=320, hold=300, move=900),
    tee((-7, 83), 42, angles(222, 222), 55, toe2=300, move=900),
    tee((-10, 82), 2, angles(180, 180), 88, toe2=270, hold=2600, move=900),
    tee((-10, 82.4), 3, angles(181, 181), 89, toe2=270, hold=600, move=1500),
    yaw=56)

# Arms by the ears the whole way, so they are the far end of a long lever.
add("standing_hinge.long_lever",
    single_leg((0, 86.8), 90, angles(88, 88), (-9, 12), toe2=-35, hold=500, move=1650),
    single_leg((-7, 84), 46, angles(46, 46), angles(228, 228), toe2=300, move=1650),
    single_leg((-10, 82), 4, angles(4, 4), angles(184, 184), toe2=273, hold=500, move=3000))


# ============================================================ glute kickback
# Face down, head right, forehead on stacked hands.
def prone(thigh, shin, **kw):
    p = pose((0, 9), 0, (68, 3, 4), angles(thigh, shin), hand2=(66, 3, -4), foot2=angles(180, 180), head=5,
             nod=12, toe=thigh - 10, toe2=186, **kw)
    return aim("side", p, hand=(56, 16, 40), hand2=(56, 16, -40))


add("glute_kickback.prone_lift",
    prone(180, 92, hold=400, move=900),
    prone(169, 81, hold=900, move=1300),
    loop="round", yaw=18)


# Hands and knees: the far knee stays under the hip.
def quadruped(thigh, shin, toe, **kw):
    return pose((0, 48), 8, (50, 2), angles(thigh, shin), foot2=angles(270, 180), elbow=-1, head=2, nod=8,
                toe=toe, toe2=188, **kw)


add("glute_kickback.kneeling",
    quadruped(270, 180, 188, hold=250, move=500),
    quadruped(228, 138, 150, move=500),
    quadruped(187, 97, 112, hold=600, move=1200))

# From toes on the floor behind to a straight leg at hip height.
add("glute_kickback.straight_leg",
    quadruped(209, 209, 250, hold=350, move=900),
    quadruped(181, 181, 248, hold=700, move=1300),
    loop="round")


# A push-up position: hands under shoulders, straight from head to heels.
def plank(free, toe, **kw):
    return pose((-2.9, 38.9), 20.2, (44, 2), free, foot2=(-80.8, 10.1), elbow=-1, head=-8, nod=10, toe=toe,
                toe2=-65, **kw)


add("glute_kickback.plank_lift",
    plank((-80.8, 10.1), -65, hold=350, move=900),
    plank((-84.7, 27), -95, hold=900, move=1100),
    loop="round")


def raised_plank(free, toe, **kw):
    return pose((-5.8, 52.2), 4.3, (45, 2), free, foot2=(-88.6, 46), elbow=-1, head=-4, nod=10, toe=toe,
                toe2=-65, **kw)


add("glute_kickback.raised_plank_lift",
    raised_plank((-88.6, 46), -65, hold=350, move=900),
    raised_plank((-88.2, 63), -95, hold=900, move=1100),
    props=[("bench", -108, -74, 0, 35)], loop="round")


# ============================================================ hamstring curl
# Feet further out than in a bridge, toes up, pulling the heels back without moving them.
add("ham_curl.heel_bridge",
    supine(0, (53, 5), toe=50, hold=300, move=1200),
    supine(19, (53, 5), toe=62, hold=2600, move=900),
    supine(20, (53, 5), toe=62, hold=200, move=1400),
    loop="round")


def walk(a, near, far, **kw):
    return supine(a, near, far, toe=55, toe2=55, **kw)


add("ham_curl.walkout",
    walk(23, (38, 5), (38, 5), hold=400, move=350),
    walk(23, (47, 14), (38, 5), move=350),
    walk(20, (56, 5), (38, 5), hold=80, move=350),
    walk(20, (56, 5), (47, 14), move=350),
    walk(18, (56, 5), (56, 5), hold=80, move=350),
    walk(16, (65, 14), (56, 5), move=350),
    walk(14, (74, 5), (65, 14), move=350),
    walk(13, (74, 5), (74, 5), hold=500, move=350))

add("ham_curl.negative",
    supine(24, (35, 6), toe=40, hold=500, move=2000),
    supine(17, (59, 6), toe=55, move=2000),
    supine(0, (81, 6), toe=75, hold=350, move=1200),
    supine(0, (35, 6), toe=40, hold=200, move=900),
    props=[("slider_feet",)], loop="round")


def curl(a, near, far, toe, toe2, **kw):
    return supine(a, near, far, toe=toe, toe2=toe2, **kw)


add("ham_curl.alternating",
    curl(17, (70, 6), (70, 6), 65, 65, hold=150, move=900),
    curl(21, (37, 6), (70, 6), 42, 65, hold=250, move=900),
    curl(17, (70, 6), (70, 6), 65, 65, hold=150, move=900),
    curl(21, (70, 6), (37, 6), 65, 42, hold=250, move=900),
    props=[("slider_feet",)], loop="round")

add("ham_curl.single_negative",
    supine(23, (35, 6), (35, 6), toe=40, hold=300, move=600),
    supine(23, (35, 6), angles(48, 48), toe=40, toe2=115, hold=300, move=1600),
    supine(16, (59, 6), angles(40, 40), toe=55, toe2=108, move=1600),
    supine(0, (81, 6), angles(30, 30), toe=75, toe2=100, hold=300, move=600),
    supine(0, (81, 6), (81, 6), toe=75, hold=100, move=900),
    supine(0, (35, 6), (35, 6), toe=40, hold=150, move=800),
    props=[("slider_feet",)], loop="round")


# ============================================================ outer hip
# Facing us, one hand on the wall on the left; the outside leg lifts with the toes forward.
def stand_raise(near, **kw):
    return pose((0, 87), 90, (12, 93, 3), near, hand2=(-48, 110, 0), foot2=(-9, 4), elbow=1, elbow2=1,
                knee=1, knee2=-1, splay=2, **kw)


add("outer_hip.standing_raise",
    stand_raise((10, 4), hold=300, move=1000),
    stand_raise((55, 19), hold=500, move=1400),
    props=[("wall", -52)], view="front", loop="round")


# Lying on the side facing us, head left: the first limbs are the top ones.
def side_lying(top_foot, top_knee=None, top_hand=None, top_elbow=None, **kw):
    kw.setdefault("head", -4)
    p = pose((0, 13, 0), 172, top_hand or (-24, 3, 27), top_foot, hand2=(-101, 3, 2), foot2=(58, 4, 0), **kw)
    return aim("front", p, hand=top_elbow or (-30, 45, 14), hand2=(-75, 0, 10), foot=top_knee, foot2=(27, 5, 32))


def clam(knee, **kw):
    return side_lying((58, 11, 0), knee, top_hand=(-4, 26, 6), top_elbow=(-14, 40, -24), **kw)


add("outer_hip.clamshell",
    clam((28, 14, 30), hold=350, move=1000),
    clam((28, 36, 23), hold=600, move=1300),
    view="front", loop="round", yaw=38)

add("outer_hip.side_raise",
    side_lying((83, 17, -3), (42, 19, -2), hold=300, move=1100),
    side_lying((66, 71, -3), (34, 46, -2), hold=500, move=1500),
    view="front", loop="round", yaw=30)


# On the forearm and bottom knee, the top leg straight.
def knee_plank(leg, **kw):
    hip = (-6, 28, 0)
    s = (hip[0] + 2.7, hip[1] + 7.5)
    foot = (s[0] + 82.8 * math.cos(math.radians(leg)), s[1] + 82.8 * math.sin(math.radians(leg)), -2)
    p = pose(hip, 160, (-4, 41, 8), foot, hand2=(-58, 2, 27), foot2=(34, 5, -41), head=-2, **kw)
    return aim("front", p, hand=(-22, 62, -6), hand2=(-58, 1, 0), foot2=(31, 6, 2))


add("outer_hip.knee_lift",
    knee_plank(-14, hold=350, move=1000),
    knee_plank(17, hold=600, move=1300),
    view="front", loop="round", yaw=22)


# On the forearm and the side of the bottom foot, feet stacked.
def full_plank(leg, **kw):
    hip = (-6, 32.6, 0)
    s = (hip[0] + 2, hip[1] + 7.7)
    foot = (s[0] + 82.8 * math.cos(math.radians(leg)), s[1] + 82.8 * math.sin(math.radians(leg)), 0)
    p = pose(hip, 165.6, (-4, 46, 8), foot, hand2=(-57, 2, 27), foot2=(70.4, 4, 0), head=-2, **kw)
    return aim("front", p, hand=(-22, 67, -6), hand2=(-57, 1, 0))


add("outer_hip.full_lift",
    full_plank(-18, hold=350, move=1000),
    full_plank(14, hold=600, move=1300),
    view="front", loop="round", yaw=22)


# Standing on the left foot on a step, the other foot hanging beside it.
def hike(tip, **kw):
    """tip: how far the free side of the pelvis is above level; the trunk stays upright."""
    cos, sin = math.cos(math.radians(tip)), math.sin(math.radians(tip))
    hip = (-8 + 8 * cos, 104.6 + 8 * sin)
    # The standing hip stays over its foot; the free leg hangs straight from the other side of the pelvis.
    free = (-8 + 16 * cos + 2, 104.6 + 16 * sin - 82.9)
    return pose(hip, 90, (hip[0] + 13 * cos, hip[1] + 6 + 13 * sin, 3), free, hand2=(-47, 128, 0), foot2=(-9, 22),
                elbow=1, elbow2=1, knee=1, knee2=-1, splay=2, hip_tilt=tip, **kw)


add("outer_hip.hip_hike",
    hike(0, hold=500, move=1400),
    hike(-20, hold=300, move=1000),
    props=[("bench", -46, 0, 0, 18), ("wall", -51)], view="front", loop="round", yaw=14)


# The wall is beside the figure, behind it; the near knee lifts forward to hip height and presses out into it.
def press(foot, knee, **kw):
    p = pose((0, 87, 0), 90, (13, 93, 4), foot, hand2=(-13, 93, 4), foot2=(-9, 4, 0), **kw)
    return aim("front", p, hand=(34, 112, -12), hand2=(-34, 112, -4), foot=knee, foot2=(-8, 46, 30))


add("outer_hip.wall_press",
    press((10, 8, -8), (9, 48, 20), hold=300, move=1100),
    press((15, 47, 34), (20, 86, 37), move=500),
    press((17, 47, 34), (24, 86, 36), hold=2600, move=900),
    press((17, 47.4, 34), (24, 86.4, 36), hold=500, move=1300),
    props=[("wall", 29)], view="front", loop="round", yaw=-22)


# ============================================================ hip mobility
# Sitting, facing us. The first leg is on the right of the picture. z is forward.
def seated(tilt, foot, foot2, knee, knee2, hand, hand2, elbow, elbow2, torso=90, **kw):
    p = pose((0, 8.5, 0), torso, hand, foot, hand2=hand2, foot2=foot2, tilt=tilt, **kw)
    return aim("front", p, hand=elbow, hand2=elbow2, foot=knee, foot2=knee2)


# The 90/90: front thigh forward with its shin across, back thigh out to the side with its shin back.
FRONT_FOOT, FRONT_KNEE = (-17, 4, 40), (23, 6, 36)
BACK_FOOT, BACK_KNEE = (-48, 4, -40), (-50, 6, 0)
BEHIND = dict(hand=(18, 4, -18), hand2=(-18, 4, -18), elbow=(34, 30, -30), elbow2=(-34, 30, -30))


def sit(tilt, **kw):
    return seated(tilt, FRONT_FOOT, BACK_FOOT, FRONT_KNEE, BACK_KNEE, twist=-8, toe=180, toe2=180, **BEHIND, **kw)


add("hip_mobility.supported_sit",
    sit(-14, nod=10, hold=300, move=1600),
    sit(-9, nod=5, hold=2600, move=900),
    sit(-8.5, nod=5, hold=500, move=1600),
    view="front", loop="round", yaw=-34)


def lean(tilt, torso, hand_z, **kw):
    y = max(2, 30 - hand_z * 0.45) if hand_z < 60 else 2
    kw.update(toe=180, toe2=180)
    return seated(tilt, FRONT_FOOT, BACK_FOOT, FRONT_KNEE, BACK_KNEE, hand=(30, y, hand_z), hand2=(-12, y, hand_z),
                  elbow=(48, 32, hand_z - 25), elbow2=(-38, 32, hand_z - 25), torso=torso, **kw)


add("hip_mobility.lean",
    lean(4, 90, 32, hold=300, move=1800),
    lean(52, 82, 68, nod=4, hold=2600, move=900),
    lean(54, 82, 69, nod=4, hold=500, move=1800),
    view="front", loop="round", yaw=48)


# Both knees turn together over planted heels, from one side through the middle to the other.
def switch(side, hands, **kw):
    near_knee = {-1: (-9, 6, 38), 0: (27, 46, 24), 1: (47, 6, 15)}[side]
    far_knee = {-1: (-47, 6, 15), 0: (-27, 46, 24), 1: (9, 6, 38)}[side]
    return seated(hands["tilt"], (30, 4, 52), (-30, 4, 52), near_knee, far_knee, hand=hands["hand"](side),
                  hand2=hands["hand2"](side), elbow=hands["elbow"], elbow2=hands["elbow2"], twist=-side * 14,
                  look=side * 10, nod=8, toe=15, toe2=165, **kw)


SUPPORTED = dict(tilt=-11, hand=lambda s: (18, 4, -19), hand2=lambda s: (-18, 4, -19), elbow=(36, 30, -32),
                 elbow2=(-36, 30, -32))
FREE = dict(tilt=1, hand=lambda s: (13 + s * 14, 55, 50), hand2=lambda s: (-13 + s * 14, 55, 50),
            elbow=(38, 40, 22), elbow2=(-38, 40, 22))


def switches(hands, move):
    return [switch(-1, hands, hold=500, move=move), switch(0, hands, move=move), switch(1, hands, hold=500, move=move)]


add("hip_mobility.switch", *switches(SUPPORTED, 900), view="front", yaw=18)
add("hip_mobility.free_switch", *switches(FREE, 1100), view="front", yaw=38)


def knee_up(rise, **kw):
    return seated(0, FRONT_FOOT, (-48, 4 + rise * 1.3, -40), FRONT_KNEE, (-50, 6 + rise, 0), hand=(21, 4, 5),
                  hand2=(-21, 4, 5), elbow=(40, 30, -12), elbow2=(-36, 30, -8), twist=-8, toe=180, toe2=180, **kw)


add("hip_mobility.back_knee_lift",
    knee_up(0, hold=400, move=1000),
    knee_up(13, hold=800, move=1500),
    view="front", loop="round", yaw=-34)


# ============================================================ ankle mobility
# Back (near) foot a short step behind; both knees bend and the hips sink.
def soleus(hip, torso, hand_y, **kw):
    return pose(hip, torso, (50, hand_y), (-20, 4), foot2=(9, 4), toe=0, toe2=0, elbow=-1, **kw)


add("ankle_mobility.bent_knee_calf",
    soleus((-6, 83), 80, 120, hold=400, move=1600),
    soleus((-10, 68), 78, 105, hold=2600, move=900),
    soleus((-10, 67.4), 78, 104.6, hold=500, move=1600),
    props=[("wall", 54)], loop="round", yaw=18)


# The front knee travels to the wall and back while its heel stays down.
def knee_wall(hip, torso, **kw):
    return pose(hip, torso, (24, 116), (0, 4), foot2=(-34, 9.5), toe=0, toe2=-60, elbow=-1, **kw)


add("ankle_mobility.knee_to_wall",
    knee_wall((-11, 80), 88, hold=350, move=1100),
    knee_wall((-2, 75), 87, hold=600, move=1100),
    props=[("wall", 26)], yaw=14)


def heels_up(hip, torso, hand, **kw):
    return pose(hip, torso, hand, (0, 9, 13), toe=-18, elbow=-1, knee_flare=28, splay=20, **kw)


add("ankle_mobility.heel_raised_squat",
    heels_up((-9, 78), 80, (40, 108, 12), hold=300, move=1500),
    heels_up((-17, 32), 72, (37, 80, 11), hold=2600, move=900),
    heels_up((-17, 31.4), 73, (37, 80, 11), hold=500, move=1500),
    props=[("bench", -12, 3, 0, 7)], loop="round", yaw=36)


# Holding a post, heels down: the knees travel forward over the toes and back.
def shift(hip, torso, **kw):
    return pose(hip, torso, (43, 62, 3), (0, 4, 13), toe=0, elbow=-1, knee_flare=26, splay=20, **kw)


add("ankle_mobility.squat_shift",
    shift((-24, 27), 68, hold=350, move=1500),
    shift((-12, 26), 78, hold=500, move=1500),
    props=[("pole", 45)], yaw=30)


# ============================================================ lower body stretches
def wall_calf(hip, torso, hand_y, **kw):
    return pose(hip, torso, (59, hand_y), (-44, 4), foot2=(13, 4), toe=0, toe2=0, elbow=-1, **kw)


add("stretch_lower.calf_wall",
    wall_calf((-11, 79), 74, 121, hold=400, move=1600),
    wall_calf((-3, 75.5), 69, 115, hold=2600, move=900),
    wall_calf((-2.7, 75.3), 69, 114.6, hold=500, move=1600),
    props=[("wall", 63)], loop="round")


# Knee to the chest first, clasp behind the thigh, then straighten.
def hamstring(thigh, shin, hand, toe, **kw):
    return pose((0, 9), 180, (*hand, 6), angles(thigh, shin), hand2=(*hand, -6), foot2=angles(0, 0), toe=toe,
                toe2=84, elbow=-1, flare=35, **kw)


add("stretch_lower.lying_hamstring",
    hamstring(100, 10, (-2, 30), 100, hold=400, move=1700),
    hamstring(79, 78, (0, 30), 170, hold=2600, move=900),
    hamstring(81, 80, (-1, 30), 172, hold=500, move=1700),
    loop="round")


def quad(hand, foot, toe, hip, **kw):
    return pose(hip, 90, (*hand, 12), foot, hand2=(16, 92, -24), foot2=(0, 4), toe=toe, toe2=0, elbow=-1, **kw)


add("stretch_lower.standing_quad",
    quad((-8, 84), angles(265, 150), 185, (0, 86.6), hold=400, move=1500),
    quad((-16, 85), angles(258, 108), 150, (2, 86), hold=2600, move=900),
    quad((-16, 85.4), angles(258, 107), 149, (2.4, 85.9), hold=500, move=1500),
    loop="round", yaw=10)


# Support leg (far) with its thigh to the chest, near ankle resting across it, knee out to the side.
def four(foot, foot2, knee, hand, hand2, elbow, elbow2, **kw):
    p = pose((0, 9), 180, hand, foot, hand2=hand2, foot2=foot2, **kw)
    return aim("side", p, hand=elbow, hand2=elbow2, foot=knee, foot2=(-8, 60, -8))


add("stretch_lower.figure_four",
    four((12, 49, -7), (37, 5, -8), (18, 40, 40), (3, 2, 17), (3, 2, -17), (-22, 2, 30), (-22, 2, -30),
         toe=25, toe2=0, hold=400, move=1800),
    four((-2, 52, -7), (30, 52, -8), (14, 44, 40), (1, 30, 0), (0, 29, -13), (-22, 20, 30), (-22, 20, -36),
         toe=45, toe2=80, hold=2600, move=900),
    four((-3, 53, -7), (29, 53, -8), (13, 45, 40), (0, 31, 0), (-1, 30, -13), (-22, 20, 30), (-22, 20, -36),
         toe=45, toe2=80, hold=500, move=1800),
    loop="round", yaw=58)


# Soles together, knees falling out to the sides.
def butterfly(tilt, knee_y, **kw):
    z = math.sin(math.radians(tilt))
    p = pose((0, 12, 0), 90, (3, 10, 25), (4.5, 5, 27), hand2=(-3, 10, 25), foot2=(-4.5, 5, 27), tilt=tilt, splay=0, **kw)
    return aim("front", p, hand=(30, 30, 10 + 20 * z), hand2=(-30, 30, 10 + 20 * z), foot=(44, knee_y, 16),
               foot2=(-44, knee_y, 16))


add("stretch_lower.butterfly",
    butterfly(10, 27, hold=400, move=1800),
    butterfly(24, 8, nod=4, hold=2600, move=900),
    butterfly(25, 7.4, nod=4, hold=500, move=1800),
    view="front", loop="round")

PAD = ("bench", -29, -12, 0, 3)


# Back knee on a cushion at (-20, 8); tall trunk, hips shift forward.
def flexor(a, **kw):
    hip = polar((-20, 8), a, 42)
    hand = (hip[0] + 24, hip[1] + 7)
    return pose(hip, 91, (*hand, 8), (39, 4), hand2=(*hand, -8), foot2=angles(a + 180, 183), toe=0, toe2=180,
                elbow=-1, **kw)


add("stretch_lower.hip_flexor",
    flexor(95, hold=400, move=1700),
    flexor(65, hold=2600, move=900),
    flexor(64, hold=500, move=1700),
    props=[PAD], loop="round")


def split(a, torso, hand, front, toe, **kw):
    hip = polar((-20, 8), a, 42)
    return pose(hip, torso, (*hand, 15), front, hand2=(*hand, -15), foot2=angles(a + 180, 183), toe=toe,
                toe2=180, elbow=-1, **kw)


add("stretch_lower.half_split",
    split(63, 16, (33, 3), (41, 4), 0, hold=400, move=1700),
    split(93, 9, (26, 3), (47, 5), 105, head=2, hold=2600, move=900),
    split(93.5, 8.5, (26, 3), (47, 5), 105, head=2, hold=500, move=1700),
    props=[PAD], loop="round", yaw=18)
