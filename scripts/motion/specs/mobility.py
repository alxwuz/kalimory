"""Animations: the mobility group."""
import math

import rig
from rig import angles, motion, pose

MOTIONS = {}


def add(step, *poses, **scene):
    # Elbows and knees turn the short way from one pose to the next.
    for before, after in zip(poses, poses[1:]):
        for k, (a, b) in enumerate(zip(before["flares"], after["flares"])):
            if a is not None and b is not None and before["sides"][k] == after["sides"][k] == 1:
                after["flares"][k] = a + (b - a + 180) % 360 - 180
    MOTIONS[step] = motion(*poses, **scene)


# ---- helpers ----------------------------------------------------------------------------------------------------


def joints(p, view="side"):
    """The joints of a pose in space, to place a hand on the body or aim an elbow or knee."""
    return rig.solve(motion(p, view=view)["poses"][0], dict(view=view, mirror=False))


def fit(p, view="side", e0=None, e1=None, k0=None, k1=None):
    """Turn each named elbow (e0, e1) or knee (k0, k1) towards a point in space."""
    for n, target in enumerate((e0, e1, k0, k1)):
        if target is None:
            continue
        j = joints(p, view)
        i, arm = n % 2, n < 2
        root = (j["arms"] if arm else j["legs"])[i][0]
        end = (j["arms"] if arm else j["legs"])[i][2]
        first, second = (rig.UPPER_ARM, rig.FOREARM) if arm else (rig.THIGH, rig.SHIN)
        outward = rig.Z if view == "front" else (0, 0, 1 if i == 0 else -1)
        best = min(range(-179, 181, 1),
                   key=lambda b: math.dist(rig.reach(root, end, first, second, b, outward, j["up"])[0], target))
        p["sides"][n], p["flares"][n] = 1, best
    return p


def plus(a, b, k=1.0):
    return tuple(x + y * k for x, y in zip(a, b))


def on_floor(length, a):
    """(x, y) a bone's length from the origin at angle a."""
    return length * math.cos(math.radians(a)), length * math.sin(math.radians(a))


def sit(torso=90, hand=(24, 22, 17), hand2=None, e0=(8, 36, 27), e1=None, view="side", **more):
    """Sitting cross-legged on the floor. Seen from the side or from the front, the same body."""
    mirror = lambda p: (p[0], p[1], -p[2])
    hand2 = hand2 or mirror(hand)
    e1 = e1 or mirror(e0)
    knee, knee2 = (27, 9, 37), (27, 9, -37)
    foot, foot2 = (19, 5, -5), (27, 5, 6)
    turn = (lambda p: (-p[2], p[1], p[0])) if view == "front" else (lambda p: p)
    if view == "front":
        knee, knee2, foot, foot2 = (turn(knee2), turn(knee), turn(foot2), turn(foot))
        more.setdefault("toe", 190)
        more.setdefault("toe2", 350)
    else:
        more.setdefault("toe", 200)
        more.setdefault("toe2", 160)
    p = pose((0, 13), torso, hand, foot, hand2=hand2, foot2=foot2, **more)
    return fit(p, view, e0=e0, e1=e1, k0=knee, k1=knee2)


# ---- flex_lower -------------------------------------------------------------------------------------------------


def _squat(hip, torso, hands, hold, move, knee_z=18, head=0):
    """Feet a little wider than the hips, toes out, knees out over them, hands together as a counterweight."""
    x, y = hands
    p = pose(hip, torso, (x, y, 2.5), (0, 4, 13), hand2=(x, y, -2.5), foot2=(0, 4, -13), toe=0, toe2=0, splay=20, head=head,
             hold=hold, move=move)
    k = min(max((86 - hip[1]) / 60, 0), 1)
    return fit(p, k0=(8 + 15 * k, 44 - 8 * k, knee_z), k1=(8 + 15 * k, 44 - 8 * k, -knee_z),
               e0=(x - 14 + 6 * k, y - 13, 14), e1=(x - 14 + 6 * k, y - 13, -14))


add("flex_lower.deep_squat",
    _squat((0, 85), 89, (33, 112), 300, 900, knee_z=13),
    _squat((-15, 56), 66, (28, 83), 0, 900),
    _squat((-15, 22), 70, (29, 52), 1500, 1500, knee_z=24),
    _squat((-15, 23), 73, (29, 55), 1500, 1500, knee_z=25),
    yaw=42)


def _couch(a, torso, hand, hold, move, head=0):
    """The back knee on the floor by the wall with its shin up it (the near, stretched leg), the front foot flat."""
    hip = rig.polar((0, 6), a, rig.THIGH)
    x, y = hand
    return pose(hip, torso, (x, y, 8), angles(a + 180, 95), hand2=(x + 2, y, -9), foot2=(50, 4), toe=101, toe2=0,
                elbow=-1, head=head, hold=hold, move=move)


add("flex_lower.couch",
    _couch(72, 56, (47, 49), 300, 1500, head=6),
    _couch(76, 72, (43, 50), 0, 1200),
    _couch(79, 90, (33, 51), 1400, 1500),
    _couch(80, 92, (33, 51), 1400, 1500),
    props=[("wall", -9)], yaw=22)


def _fold(hip, torso, hands, hold, move, head=0, flare=25):
    x, y = hands
    return pose(hip, torso, (x, y, 14), (0, 4), hand2=(x, y, -14), toe=0, elbow=-1, head=head, hold=hold, move=move,
                flare=flare)


add("flex_lower.pike_fold",
    _fold((0, 86.7), 90, (3, 83), 300, 1100),
    _fold((-7, 85.8), 12, (33, 46), 0, 1000, head=-6),
    _fold((-9, 85.3), -52, (23, 5), 1400, 1400, head=-20, flare=45),
    _fold((-9, 85.3), -57, (22, 3), 1400, 1400, head=-22, flare=50),
    yaw=10)


def _compression(lift, torso, hold, move):
    """Hands flat outside the knees with the arms straight; only the heels leave the floor."""
    p = pose((0, 9), torso, (40, 2, 17), angles(lift, lift), hand2=(40, 2, -17), foot2=angles(lift, lift), toe=62, toe2=62,
             elbow=-1, flare=10, hold=hold, move=move, head=-4)
    return p


add("flex_lower.compression",
    _compression(-2.3, 61, 350, 800),
    _compression(12, 58, 500, 1400),
    loop="round", yaw=30)


def _straddle(torso, hands, hold, move, head=0, nod=0, curve=0, far=None):
    """Legs straight and wide, knees and toes up. far = the other hand, when the two are not level."""
    x, y, z = hands
    u, v, w = far or hands
    return pose((0, 9), torso, (x, y, z), (43, 5, 78), hand2=(u, v, -w), foot2=(43, 5, -78), toe=92, toe2=92, elbow=1,
                flare=55, head=head, nod=nod, curve=curve, hold=hold, move=move, splay=4)


add("flex_lower.pancake",
    # The hands walk out one after the other as the chest goes down.
    _straddle(71, (28, 2, 17), 300, 300),
    _straddle(66, (39, 10, 17), 0, 300, far=(28, 2, 17), head=3),
    _straddle(60, (50, 2, 17), 0, 300, far=(28, 2, 17), head=5),
    _straddle(52, (50, 2, 17), 0, 300, far=(49, 11, 17), head=8),
    _straddle(44, (50, 2, 17), 0, 300, far=(70, 2, 17), head=11),
    _straddle(35, (70, 11, 17), 0, 300, far=(70, 2, 17), head=16),
    _straddle(27, (91, 2, 17), 0, 300, far=(70, 2, 17), head=20),
    _straddle(19, (91, 2, 17), 0, 300, far=(86, 9, 17), head=24),
    _straddle(12, (91, 2, 17), 1500, 1600, far=(100, 2, 17), head=28),
    _straddle(9, (91, 2, 17), 1500, 1600, far=(100, 2, 17), head=30),
    yaw=42, steps=True)


def _front_split(hip, torso, front, back, hands, hold, move, toe=90, toe2=180, knee_back=None):
    """The near leg slides forward on its heel, the far one back with the top of the foot down."""
    x, y, z = hands
    p = pose(hip, torso, (x, y, z), front, hand2=(x, y, -z), foot2=back, toe=toe, toe2=toe2, elbow=-1,
             hold=hold, move=move, splay=2)
    return fit(p, k1=knee_back) if knee_back else p


add("flex_lower.front_split",
    _front_split((0, 43), 78, (46, 4), (-55, 7), (29, 48, 9), 300, 1600, toe=0, knee_back=(-19, 4, -9)),
    _front_split((0, 27), 38, (66, 5), (-71, 6), (39, 2, 20), 0, 1600, toe=55),
    _front_split((0, 12), 72, (82.5, 6), (-82.5, 6), (17, 2, 21), 1500, 1700),
    _front_split((0, 11), 74, (83, 6), (-83, 6), (16, 2, 21), 1500, 1700),
    yaw=24)


def _middle_split(y, x, hand_z, hand_x, tilt, hold, move):
    """Facing us: the feet slide apart, the hands take weight on the floor in front."""
    p = pose((0, y), 90, (hand_x, 2, hand_z), (x, 6), hand2=(-hand_x, 2, hand_z), foot2=(-x, 6), knee=1, knee2=-1,
             toe=80, toe2=100, tilt=tilt, nod=-tilt * 0.6, hold=hold, move=move)
    return fit(p, "front", e0=(27, (y + 40) / 2, 16), e1=(-27, (y + 40) / 2, 16))


add("flex_lower.middle_split",
    _middle_split(39, 83.5, 38, 16, 74, 300, 1600),
    _middle_split(27, 88, 38, 16, 56, 0, 1600),
    _middle_split(12, 90.7, 38, 16, 32, 1500, 1700),
    _middle_split(11, 90.8, 38, 16, 35, 1500, 1700),
    view="front", yaw=26)


# ---- flex_upper -------------------------------------------------------------------------------------------------


def _kneeling(a, torso, hand, **more):
    """Hands and knees: the knees stay at x=-21, the thighs rising at angle a."""
    hip = rig.polar((-21, 6), a, rig.THIGH)
    hand2 = more.pop("hand2", None)
    return pose(hip, torso, hand, angles(a + 180, 180), hand2=hand2, toe=180, **more)


def _rock(a, torso, hold, move):
    return _kneeling(a, torso, (28, 2), elbow=-1, flare=8, head=4, hold=hold, move=move)


add("flex_upper.wrist_rocks",
    _rock(108, 12, 300, 1300),
    _rock(90, 10.5, 0, 700),
    _rock(70, 9, 400, 1300),
    yaw=26)


def _pass(a, out, hold=0, move=380, torso=90):
    """Arms straight and wide on a band; a is the way the arms point in the picture."""
    return pose((0, 86.7), torso, angles(a, a, out=out), (0, 4), hand2=angles(a, a, out=out), toe=0, hold=hold,
                move=move)


add("flex_upper.dislocate",
    _pass(287, 24, hold=350, move=450), _pass(350, 25), _pass(45, 27), _pass(90, 29), _pass(135, 31),
    _pass(190, 31), _pass(242, 27, hold=350, move=450),
    props=[("band_hands",)], yaw=30)


def _angel(elbow_y, elbow_z, hand_y, hand_z, hold, move):
    """Back to the wall, backs of the arms on it: a goalpost that slides up."""
    p = pose((0, 85.3), 90, (-6, hand_y, hand_z), (10, 4, 10), hand2=(-6, hand_y, -hand_z), foot2=(10, 4, -10),
             toe=0, toe2=0, hold=hold, move=move)
    return fit(p, e0=(-5, elbow_y, elbow_z), e1=(-5, elbow_y, -elbow_z))


add("flex_upper.wall_slide",
    _angel(132, 42, 158, 42, 400, 800),
    _angel(145, 40, 172, 33, 0, 800),
    _angel(161, 29, 187, 21, 500, 1200),
    props=[("wall", -11)], yaw=64)


def _puppy(torso, hand, hand2, hold, move, head=0):
    return _kneeling(90, torso, hand, hand2=hand2, elbow=1, head=head, hold=hold, move=move, flare=20)


add("flex_upper.puppy",
    _puppy(10, (28, 2), (28, 2), 300, 700),
    _puppy(2, (50, 9), (28, 2), 0, 600),
    _puppy(-13, (71, 2), (50, 9), 0, 600, head=6),
    _puppy(-31, (71, 2), (71, 2), 1500, 1500, head=12),
    _puppy(-34, (71, 2), (71, 2), 1500, 1500, head=14),
    yaw=30, steps=True)


# ---- mobility_prep_upper ----------------------------------------------------------------------------------------


def _arm_circle(angle, r, move):
    """Arms straight out to the sides, each hand drawing a circle that leans forwards at the top."""
    y, z = 137 + r * math.sin(math.radians(angle)), r * math.cos(math.radians(angle))
    x = 15.5 + math.sqrt(54.99 ** 2 - r * r)
    return pose((0, 86.7), 90, (x, y, z), (11, 4), hand2=(-x, y, z), foot2=(-11, 4), elbow=-1, elbow2=1, knee=1,
                knee2=-1, toe=-36, toe2=216, move=move)


add("mobility_prep_upper.arm_circles",
    *[_arm_circle(a, 7, 220) for a in (90, 0, 270, 180)],
    *[_arm_circle(a, 19, 330) for a in (90, 0, 270, 180)],
    view="front", loop="round", yaw=42)


def _lying(lift, hold, move, twist=0, look=0, head=10, reach=54.7):
    """On the side facing us, head to the left, hips and knees at right angles, the top leg on the bottom one.
    The top arm stays straight: lift is its angle from reaching forwards, over the top, to behind."""
    def at(hand):
        return pose((0, 15), 180, hand, (41, 13, 40), hand2=(-62, 2, 52), foot2=(41, 4.5, 42), twist=twist,
                    look=look, head=head, toe=8, toe2=4, splay=0, hold=hold, move=move)

    shoulder = joints(at((-59, 9, 52)), "front")["arms"][0][0]
    a = math.radians(lift)
    way = (-0.16, math.sin(a), math.cos(a))
    hand = plus(shoulder, way, reach / math.hypot(*way))
    return fit(at(hand), "front", e1=(-30, 3, 30), k0=(-2, 16, 42), k1=(-2, 6, 42))


add("mobility_prep_upper.open_book",
    _lying(-22, 350, 600),
    _lying(-10, 0, 200),
    _lying(8, 0, 650, twist=-5, look=-5),
    _lying(78, 0, 650, twist=-32, look=-35),
    _lying(140, 0, 300, twist=-55, look=-55, head=6),
    _lying(177, 700, 900, twist=-66, look=-62, head=4),
    view="front", yaw=-62)


def _cat(curve, head, nod, hold, move, y=57.6):
    """All fours with the hands and knees still: only the back and head move."""
    hip = (-21, 48)
    chord = rig.chord_of(curve)
    torso = math.degrees(math.asin((y - hip[1]) / chord))
    return _kneeling(90, torso, (28, 2), elbow=-1, curve=curve, head=head, nod=nod, hold=hold, move=move, flare=8)


add("mobility_prep_upper.cat_cow",
    _cat(15, -38, 16, 600, 1100, y=58),
    _cat(0, 0, 0, 0, 1100, y=56.5),
    _cat(-11.5, 32, -4, 600, 1100, y=55),
    yaw=14)


def _blade(curve, head, hold, move):
    """A straight-arm plank: the chest sinks between the shoulder blades, then pushes away. The arms stay straight
    and the shoulders over the hands, so only the upper back moves."""
    ankle, neck = (-77, 9), (44.5, 56.7)
    torso = math.degrees(math.atan2(neck[1] - ankle[1], neck[0] - ankle[0]))
    hip = plus(neck, on_floor(rig.chord_of(curve), torso), -1)
    return pose(hip, torso, (45, 2), ankle, elbow=-1, toe=-60, curve=curve, head=head, hold=hold, move=move, flare=15)


add("mobility_prep_upper.scapular_pushup",
    _blade(-3, -5, 450, 900),
    _blade(3, 17, 450, 900),
    yaw=18)


# ---- mobility_prep_lower ----------------------------------------------------------------------------------------


def _ankle_rock(a, hold, move):
    """Half kneeling: the near foot stays flat in front while its knee travels over the toes."""
    hip = rig.polar((-16, 6), a, rig.THIGH)
    hand = (hip[0] + 5, hip[1] + 6, 15)
    p = pose(hip, 90, hand, (30, 4), foot2=angles(a + 180, 180), toe=0, toe2=180, elbow=-1, hold=hold, move=move,
             nod=8)
    return fit(p, e0=(hip[0] - 10, hip[1] + 24, 30), e1=(hip[0] - 10, hip[1] + 24, -30))


add("mobility_prep_lower.ankle_rocks",
    _ankle_rock(94, 350, 1100),
    _ankle_rock(55, 600, 1100),
    yaw=18)


def _hip_ring(knee, hold=0, move=450):
    """Standing on the far leg with hands on hips, the near knee drawing a circle."""
    x, y, z = knee
    ankle = (x - 12, y - 38, z + 3)
    p = pose((0, 86.7), 90, (3, 93, 19), ankle, hand2=(3, 93, -19), foot2=(0, 4, -8), toe=-12 if y > 50 else 0,
             toe2=0, hold=hold, move=move)
    return fit(p, k0=knee, e0=(-12, 111, 34), e1=(-12, 111, -34))


add("mobility_prep_lower.hip_circles",
    _hip_ring((41, 87, 10)),
    _hip_ring((27, 84, 39)),
    _hip_ring((0, 70, 41)),
    _hip_ring((-9, 46, 17)),
    _hip_ring((17, 48, 8)),
    loop="round", yaw=44)


def _swing(a, ankle_reach, hold=0, move=320):
    """Facing us with the wall beside: the free leg swings forwards and back (towards us and away)."""
    y = 86.7 - ankle_reach * math.cos(math.radians(a))
    z = ankle_reach * math.sin(math.radians(a))
    p = pose((0, 86.7), 90, (19, 93, 3), (10, y, z), hand2=(-47, 112, 5), foot2=(-8, 4, 0), toe=None if a < 30 else 20,
             toe2=216, hold=hold, move=move, knee_flare=90, knee_flare2=0, knee2=-1)
    return fit(p, "front", e0=(34, 112, -6), e1=(-36, 101, 6))


add("mobility_prep_lower.leg_swings",
    _swing(-30, 80, hold=80), _swing(-12, 79), _swing(8, 79), _swing(28, 80), _swing(46, 81, hold=80),
    view="front", props=[("wall", -50)], yaw=68)


def _lunge(height, hold, move, twist=0, look=0, head=0):
    """A long lunge, hands beside and inside the front (near) foot. The near arm opens, straight, to the ceiling;
    height is where its hand is."""
    def at(hand):
        return pose((-2, 34), 22, hand, (42, 4, 22), hand2=(46, 2, -12), foot2=(-80, 9, -8), toe=0, toe2=-60,
                    elbow=-1, twist=twist, look=look, head=head, hold=hold, move=move)

    if height <= 2:
        return at((46, 2, 9))
    shoulder = joints(at((46, 2, 9)))["arms"][0][0]
    up = min((height - shoulder[1]) / 54.9, 1)
    p = at(plus(shoulder, (-0.03, up, math.sqrt(max(1 - up * up, 0))), 54.9))
    p["flares"][0] = 0
    return p


add("mobility_prep_lower.lunge_rotation",
    _lunge(2, 500, 600),
    _lunge(22, 0, 200, twist=-14, look=10, head=3),
    _lunge(48, 0, 200, twist=-30, look=22, head=6),
    _lunge(66, 0, 250, twist=-48, look=40, head=8),
    _lunge(104, 0, 300, twist=-64, look=55, head=9),
    _lunge(130, 800, 900, twist=-78, look=70, head=10),
    yaw=30)


# ---- stretch_upper ----------------------------------------------------------------------------------------------


def _cross(hand, elbow, help_hand, help_elbow, hold, move, look=0):
    p = pose((0, 86.7), 90, hand, (11, 4), hand2=help_hand, foot2=(-11, 4), knee=1, knee2=-1, toe=-36, toe2=216,
             look=look, hold=hold, move=move)
    return fit(p, "front", e0=elbow, e1=help_elbow)


add("stretch_upper.cross_body",
    _cross((21, 84, 2), (24, 110, -3), (-21, 84, 2), (-24, 110, -3), 300, 900),
    _cross((8, 130, 53), (12, 134, 26), (-4, 105, 25), (-25, 112, 4), 0, 900),
    _cross((-32, 130, 30), (-8, 133, 17), (-10, 132, 31), (-20, 114, 26), 1600, 1500),
    _cross((-34, 129, 27), (-9, 132, 16), (-12, 131, 29), (-21, 114, 24), 1600, 1500),
    view="front", yaw=-14)


def _doorway(z, twist, look, hold, move, foot=(4, 22)):
    """The forearm upright on the frame; the body steps through and turns away from that arm."""
    p = pose((0, 85, z), 90, (44.5, 165, 0), (10, *foot), hand2=(-21, 84, z + 2), foot2=(-10, 4, -6),
             twist=twist, look=look, knee=1, knee2=-1, toe=None, hold=hold, move=move, knee_flare=90,
             knee_flare2=-90 if False else 90)
    return fit(p, "front", e0=(44, 137, 0), e1=(-25, 111, z - 3))


add("stretch_upper.doorway_chest",
    _doorway(0, 0, 0, 400, 450, foot=(4, 4)),
    _doorway(5, 5, -5, 0, 450, foot=(12, 13)),
    _doorway(9, 9, -8, 0, 900),
    _doorway(11, 16, -12, 1600, 1600),
    _doorway(12.5, 19, -14, 1600, 1600),
    view="front", props=[("pole", 47)], yaw=50, steps=True)


def _wrist(palm, thumb, helper, helper_elbow, palm2, thumb2, grip, hold, move, nod=6):
    """Standing side on, the near arm out in front with the elbow soft; the far hand takes its fingers."""
    p = pose((0, 86.7), 90, (47, 134, 3), (5, 4), hand2=helper, foot2=(-5, 4), toe=0, toe2=0, nod=nod,
             hold=hold, move=move, palm=palm, thumb=thumb, palm2=palm2, thumb2=thumb2, grip=grip)
    return fit(p, e0=(25, 128, 12), e1=helper_elbow)


# Palm up: fingers drop to the floor and the other hand draws them back.
add("stretch_upper.wrist_palm_up",
    _wrist((1, 0, 0), (0, 0, 1), (22, 112, -20), (2, 112, -24), (1, 0, 0), (0, 1, 0), 0, 300, 900),
    _wrist((0.2, -1, 0), (0, 0, 1), (51, 122, -8), (26, 112, -20), (0, 0, 1), (0, 1, 0), 0.12, 500, 900),
    _wrist((-0.35, -1, 0), (0, 0, 1), (46, 121, -8), (22, 110, -20), (0, 0, 1), (0, 1, 0), 0.12, 2000, 900),
    yaw=30, close=True)

# Palm down: the other hand lies over the back of the hand and draws it in.
add("stretch_upper.wrist_palm_down",
    _wrist((1, 0, 0), (0, 0, -1), (22, 112, -20), (2, 112, -24), (1, 0, 0), (0, 1, 0), 0, 300, 900),
    _wrist((0.25, -1, 0), (0, 0, -1), (52, 126, -8), (28, 114, -20), (0, 0.15, 1), (0, 1, 0), 0.08, 500, 900),
    _wrist((-0.4, -1, 0), (0, 0, -1), (47, 125, -8), (24, 112, -20), (0, 0.15, 1), (0, 1, 0), 0.08, 2000, 900),
    yaw=30, close=True)


def _round(curve, hand_x, hand_y, torso, nod, hold, move):
    p = sit(torso, (hand_x, hand_y, 2.5), e0=(22 + (hand_x - 30) * 0.4, hand_y - 8, 24), curve=curve, nod=nod,
            hold=hold, move=move)
    return p


add("stretch_upper.upper_back",
    _round(0, 30, 49, 90, 0, 300, 700),
    _round(0, 50, 60, 90, 0, 0, 1200),
    _round(9.5, 54, 54, 90, 14, 1500, 1500),
    _round(10.5, 55, 53, 90, 16, 1500, 1500),
    yaw=16)


def _side(torso, hand, elbow, support, support_elbow, curve, head, hold, move):
    return sit(torso, hand, support, e0=elbow, e1=support_elbow, view="front", curve=curve, head=head, hold=hold,
               move=move)


add("stretch_upper.side_reach",
    _side(90, (36, 14, 6), (31, 37, 0), (-36, 14, 6), (-31, 37, 0), 0, 0, 300, 900),
    _side(94, (66, 66, 4), (43, 62, 2), (-35, 8, 8), (-30, 33, 2), 2, 0, 0, 900),
    _side(110, (-41, 106, 4), (-7, 90, 2), (-52, 2, 8), (-45, 26, 4), 6, 8, 1600, 1600),
    _side(113, (-46, 102, 4), (-13, 90, 2), (-54, 2, 8), (-48, 25, 4), 7, 9, 1600, 1600),
    view="front", yaw=12)


def _twist(hip_twist, knees, ankles, look, hold, move):
    """On the back with the arms out wide; the knees fall together towards us."""
    p = pose((0, 9), 180, (-50, 2, 69), ankles[0], hand2=(-50, 2, -69), foot2=ankles[1], hip_twist=hip_twist,
             look=look, toe=8, toe2=8, splay=2, head=-4, hold=hold, move=move)
    return fit(p, k0=knees[0], k1=knees[1])


add("stretch_upper.lying_twist",
    _twist(0, ((20, 44, 6), (20, 44, -6)), ((43, 4, 6), (43, 4, -6)), 0, 400, 1100),
    _twist(-28, ((20, 34, 29), (20, 41, 14)), ((42, 4, 9), (42, 8, 2)), -30, 0, 1100),
    _twist(-55, ((20, 10, 40), (21, 23, 34)), ((42, 4, 14), (42, 12, 11)), -62, 1600, 1600),
    _twist(-58, ((20, 7, 40), (21, 20, 35)), ((42, 4, 14), (42, 12, 11)), -66, 1600, 1600),
    yaw=40)


# ---- upper_back_rotation ----------------------------------------------------------------------------------------


def _chair(turn, hold, move):
    """Sitting on the seat facing us, arms crossed on the chest; chest, arms and head turn together."""
    t = math.radians(turn)

    def at(a, y, b):
        return (a * math.cos(t) - b * math.sin(t), y, a * math.sin(t) + b * math.cos(t))

    p = pose((0, 50), 90, at(-13, 93, 12), (10, 4, 40), hand2=at(13, 88, 15), foot2=(-10, 4, 40), twist=turn,
             look=turn * 0.45, toe=None, hold=hold, move=move, knee=1, knee2=-1)
    return fit(p, "front", e0=at(12, 74, 17), e1=at(-12, 71, 19), k0=(10, 46, 40), k1=(-10, 46, 40))


add("upper_back_rotation.chair_rotation",
    _chair(-48, 500, 800),
    _chair(-24, 0, 600),
    _chair(0, 250, 600),
    _chair(24, 0, 800),
    _chair(48, 500, 800),
    view="front", props=[("bench", -20, 20, 0, 41)], yaw=24)


def _sweep(around, height, twist, look, hold=0, move=550, head=10):
    """The straight top arm circling just off the floor: around runs from in front (0), over the head (90) and
    behind (180) to the hips (270)."""
    def at(hand):
        return pose((0, 15), 180, hand, (41, 13, 40), hand2=(-62, 2, 52), foot2=(41, 4.5, 42), twist=twist, look=look,
                    head=head, toe=8, toe2=4, splay=0, hold=hold, move=move)

    shoulder = joints(at((-59, 9, 52)), "front")["arms"][0][0]
    a, up = math.radians(around), (height - shoulder[1]) / 54.7
    flat = math.sqrt(max(1 - up * up, 0))
    hand = plus(shoulder, (-math.sin(a) * flat - 0.04, up, math.cos(a) * flat), 54.7)
    return fit(at(hand), "front", e1=(-30, 3, 30), k0=(-2, 16, 42), k1=(-2, 6, 42))


add("upper_back_rotation.arm_circle",
    _sweep(12, 7, 0, 0, hold=350),
    _sweep(55, 9, -10, -8),
    _sweep(100, 14, -30, -30),
    _sweep(145, 14, -52, -50),
    _sweep(184, 14, -64, -60, hold=300, head=4),
    _sweep(232, 24, -46, -40),
    _sweep(284, 36, -20, -16),
    _sweep(328, 26, -4, -4),
    view="front", loop="round", yaw=-52)


def _thread(twist, torso, elbow_from_neck, look, hold, move):
    """All fours, the near hand behind the head; the elbow turns down towards the far wrist, then up."""
    hip = (-21, 48)
    base = dict(hand2=(28, 2, -14), foot=angles(270, 180), toe=180, twist=twist, look=look, hold=hold, move=move,
                head=4)
    first = pose(hip, torso, (30, 30, 16), **base)
    j = joints(first)
    # The back of the head, a little to the near side.
    hand = plus(plus(j["head"], j["face"], -10), j["face_side"], 3)
    p = pose(hip, torso, hand, **base)
    return fit(p, e0=plus(j["neck"], elbow_from_neck), e1=(20, 30, -20))


add("upper_back_rotation.elbow_rotation",
    _thread(52, -5, (-2, -32, 0), -30, 500, 800),
    _thread(0, 9, (-3, -8, 40), 0, 0, 800),
    _thread(-46, 16, (-6, 26, 26), 52, 600, 900),
    yaw=38)


# ---- wrist_prep -------------------------------------------------------------------------------------------------
# These draw a hand with fingers and a wrist that bends, and look at it from close by.


def _fore(pitch, inward):
    """Where a hand is, for an elbow at the side and the forearm raised by pitch and turned inward."""
    p, i = math.radians(pitch), math.radians(inward)
    elbow = (19, 36.5, 3)
    return (elbow[0] - 27 * math.cos(p) * math.sin(i), elbow[1] + 27 * math.sin(p), elbow[2] + 27 * math.cos(p) * math.cos(i)), elbow


def _hands(palm, thumb=(-1, 0, 0), hold=0, move=400, pitch=10, inward=-4, **more):
    """Seated facing us, elbows bent by the ribs, both forearms forward and still."""
    hand, elbow = _fore(pitch, inward)
    mirrored = lambda v: (-v[0], v[1], v[2])
    return sit(90, hand, mirrored(hand), e0=elbow, e1=mirrored(elbow), view="front", hold=hold, move=move, nod=12,
               palm=palm, thumb=thumb, **more)


CLOSE = dict(view="front", close=True, yaw=24)

add("wrist_prep.circles",
    *[_hands((0.75 * math.cos(math.radians(a)), 0.75 * math.sin(math.radians(a)), 1), move=300) for a in range(0, 360, 45)],
    loop="round", **CLOSE)

add("wrist_prep.hand_openers",
    _hands((0, 0.15, 1), (-1, 0, 0), pitch=22, grip=1, hold=500, move=700),
    _hands((0, 0.15, 1), (-1, 0, 0), pitch=22, grip=-0.15, hold=600, move=700),
    **CLOSE)

add("wrist_prep.forearm_turns",
    _hands((0, 0.1, 1), (-1, 0, 0), hold=500, move=500),
    _hands((0, 0.1, 1), (0, 1, 0), hold=0, move=500),
    _hands((0, 0.1, 1), (1, 0, 0), hold=500, move=500),
    **CLOSE)

add("wrist_prep.side_tilts",
    _hands((-0.55, 0.05, 1), hold=450, move=700),
    _hands((0, 0.05, 1), hold=0, move=700),
    _hands((0.65, 0.05, 1), hold=450, move=700),
    **CLOSE)


def _pray(y, x, elbow, hold, move):
    """Palms together in front of the breastbone, fingers up, elbows out; the hands travel down while the fingers stay up."""
    ex, ey = elbow
    return sit(90, (x, y, 17), (-x, y, 17), e0=(ex, ey, 7), e1=(-ex, ey, 7), view="front", hold=hold, move=move,
               nod=8, palm=(0, 1, 0), thumb=(0, 0, -1))


add("wrist_prep.palms_together",
    _pray(54, 2.8, (20, 38), 350, 1800),
    _pray(39, 2.8, (27, 37), 1500, 1500),
    _pray(37.5, 2.8, (27, 36), 1500, 1500),
    view="front", yaw=30, close=True)


def _sat_back(a, torso, grip, hold, move, flare=10):
    return _kneeling(a, torso, (28, 3), elbow=-1, head=6, hold=hold, move=move, flare=flare, palm=(1, -0.06, 0),
                     thumb=(0.35, 0, -1), grip=grip)


# Press: the arched fingers flatten as the weight comes a little forward.
add("wrist_prep.floor_press",
    _sat_back(127, 10, 0.22, 400, 700),
    _sat_back(116, 10, 0, 700, 700, flare=16),
    yaw=40, close=True)

add("wrist_prep.finger_lifts",
    _sat_back(130, 8, 0, 400, 600),
    _sat_back(130, 8, -0.85, 700, 600),
    yaw=40, close=True)


# ---- neck_prep --------------------------------------------------------------------------------------------------


def _neck(view="side", torso=90, hold=500, move=1100, **more):
    """Sitting cross-legged, hands resting on the knees."""
    if view == "front":
        return sit(torso, (33, 17, 25), (-33, 17, 25), e0=(28, 37, 8), e1=(-28, 37, 8), view=view, hold=hold,
                   move=move, **more)
    return sit(torso, (25, 16, 30), e0=(5, 34, 27), hold=hold, move=move, **more)


# The neck base moves back while the head turns up to level: the head travels straight back, eyes level.
add("neck_prep.chin_tuck",
    _neck(torso=85, head=-11, hold=500, move=1000),
    _neck(torso=92.5, head=1, hold=900, move=1000),
    yaw=4)

add("neck_prep.side_tilt",
    _neck("front", head=36, hold=700),
    _neck("front", head=0, hold=0),
    _neck("front", head=-36, hold=700),
    view="front", yaw=6)

add("neck_prep.turn",
    _neck("front", look=72, hold=700),
    _neck("front", look=0, hold=0),
    _neck("front", look=-72, hold=700),
    view="front", yaw=6)

add("neck_prep.look_up_down",
    _neck(nod=40, head=-4, hold=700),
    _neck(hold=0),
    _neck(nod=-30, head=4, hold=700),
    yaw=14)
