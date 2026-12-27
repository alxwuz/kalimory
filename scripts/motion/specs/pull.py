"""Animations: the pull group."""
import math

from rig import angles, chord_of, motion, polar, pose

MOTIONS = {}


def rnd(*poses, **kw):
    return motion(*poses, loop="round", **kw)


# ------------------------------------------------------------ under and over one bar, seen from the side

BAR = ("bar", 0, 200)


def neck_at(sx, grip=23.0, reach=55.0, bar=200.0, shoulder=15.5):
    """A neck at x = sx whose shoulders are `reach` below the bar, for hands `grip` out from the middle."""
    return (sx, bar - math.sqrt(reach ** 2 - sx ** 2 - (grip - shoulder) ** 2))


def onbar(neck, torso, legs=(274, 272), *, grip=23.0, far=None, toe=None, toe2=None, bar=(0, 200), **kw):
    """Hands on the bar at `bar`, placed by the neck. legs = (thigh, shin) angles, far = the other leg."""
    kw.setdefault("elbow", -1)
    kw.setdefault("flare", 55)
    extra = {}
    if far is not None:
        extra = dict(foot2=angles(*far), toe2=far[1] + 30 if toe2 is None else toe2)
    return pose(polar(neck, torso, -chord_of(kw.get("curve", 0))), torso, (*bar, grip), angles(*legs),
                toe=legs[1] + 30 if toe is None else toe, **extra, **kw)


# --- pull -------------------------------------------------------------------------------------------

def step_up(neck, torso, ankle, *, grip=23.0, **kw):
    """Holding the bar with the feet on a box."""
    kw.setdefault("elbow", -1)
    kw.setdefault("flare", 55)
    return pose(polar(neck, torso, -50), torso, (0, 200, grip), ankle, toe=0, **kw)


# Stand on the box, step off gently, hang.
MOTIONS["pull.dead_hang"] = motion(
    step_up(neck_at(-2), 90, (-31, 24), head=0, hold=300, move=900),
    onbar(neck_at(-2, reach=54.2), 90, (275, 271), hold=1500, move=1300),
    onbar(neck_at(-2, reach=55.4), 90, (273, 270), head=-6, hold=900, move=1300),
    props=[BAR, ("bench", -47, -20, 0, 20)], floor=False, yaw=48,
)

# The arms stay straight: only the shoulders travel between the ears and down.
MOTIONS["pull.scapular"] = motion(
    onbar(neck_at(-2, 21, 54.9 + 6), 90, (272, 269), grip=21, head=-4, shrug=6, hold=400, move=900),
    onbar(neck_at(-8, 21, 54.9 - 5), 97, (278, 275), grip=21, head=10, curve=-3.5, shrug=-5, hold=700, move=1200),
    props=[BAR], floor=False, yaw=-32,
)

# Step up to the top, take the feet off, lower slowly, step back onto the box.
MOTIONS["pull.negative"] = rnd(
    onbar((-12, 196), 103, (280, 262), head=-22, hold=700, move=1900),
    onbar((-14, 171), 98, (277, 265), head=-22, hold=0, move=1900),
    onbar(neck_at(-2), 90, (272, 268), head=-6, hold=500, move=700),
    step_up((-9, 168), 99, (33, 70), head=-10, hold=100, move=700),
    props=[BAR, ("bench", 22, 52, 0, 66)], floor=False, yaw=-42,
)

# Near foot in the loop with the leg straight, the other ankle crossed behind it.
MOTIONS["pull.band"] = rnd(
    onbar(neck_at(-2), 90, (273, 270), far=(262, 222), hold=300, move=450),
    onbar((-14, 171), 98, (279, 276), far=(268, 228), head=-12, hold=0, move=450),
    onbar((-12, 194), 103, (284, 281), far=(274, 232), head=-20, hold=350, move=750),
    onbar((-14, 171), 98, (279, 276), far=(268, 228), head=-12, hold=0, move=750),
    props=[BAR, ("band_foot", 0, 200)], floor=False, yaw=-38,
)

# Palms towards you: narrow grip, elbows come down in front of the ribs.
MOTIONS["pull.chin"] = rnd(
    onbar(neck_at(-2, 15), 90, (274, 271), grip=15, flare=10, hold=300, move=450),
    onbar((-12, 171), 93, (278, 274), grip=15, flare=14, head=-10, hold=0, move=450),
    onbar((-13, 196), 96, (281, 277), grip=15, flare=18, head=-20, hold=350, move=750),
    onbar((-12, 171), 93, (278, 274), grip=15, flare=14, head=-10, hold=0, move=750),
    props=[BAR], floor=False, yaw=44,
)

# Wider overhand grip, seen from behind: elbows out and down, chin over the bar.
MOTIONS["pull.full"] = rnd(
    onbar(neck_at(-2, 26), 90, (275, 272), grip=26, flare=60, hold=350, move=500),
    onbar((-9, 170), 99, (279, 276), grip=26, flare=62, head=-8, hold=0, move=500),
    onbar((-12, 195), 102, (282, 279), grip=26, flare=66, head=-18, hold=350, move=750),
    onbar((-9, 170), 99, (279, 276), grip=26, flare=62, head=-8, hold=0, move=750),
    props=[BAR], floor=False, yaw=-58,
)

MOTIONS["pull.l_sit_pull"] = rnd(
    onbar(neck_at(-13), 93, (1, 1), toe=25, flare=40, hold=400, move=550),
    onbar((-18, 172), 101, (0, 0), toe=24, flare=40, head=-12, hold=0, move=550),
    onbar((-17, 195), 107, (2, 2), toe=26, flare=40, head=-24, hold=350, move=800),
    onbar((-18, 172), 101, (0, 0), toe=24, flare=40, head=-12, hold=0, move=800),
    props=[BAR], floor=False, yaw=-20,
)

# Knees bent and ankles back to keep the plate clear.
MOTIONS["pull.weighted"] = rnd(
    onbar(neck_at(-2), 90, (264, 208), toe=225, hold=450, move=600),
    onbar((-9, 170), 98, (266, 206), toe=225, head=-10, hold=0, move=600),
    onbar((-12, 195), 102, (268, 205), toe=225, head=-20, hold=350, move=900),
    onbar((-9, 170), 98, (266, 206), toe=225, head=-10, hold=0, move=900),
    props=[BAR, ("weight",)], floor=False, yaw=-40,
)


def behind(neck, torso, hand, hand2, *, leg=(270, 270), **kw):
    """Seen from behind, placed by the neck. The first hand is the one on the right of the picture."""
    kw.setdefault("elbow", -1)
    kw.setdefault("elbow2", 1)
    return pose(polar(neck, torso, -50), torso, hand, angles(*leg), hand2=hand2,
                foot2=angles(360 - leg[0] + 180, 360 - leg[1] + 180), knee=1, knee2=-1, toe=-78, toe2=258, **kw)


# Stays above the bar the whole way across.
GRIP = ((44, 200), (-44, 200))
WIDE = [("bar_wide", -62, 62, 200)]
MOTIONS["pull.typewriter"] = motion(
    behind((22, 193), 83, *GRIP, leg=(268, 268), flare=30, look=20, hold=450, move=750),
    behind((0, 196), 90, *GRIP, flare=30, hold=0, move=750),
    behind((-22, 193), 97, *GRIP, leg=(272, 272), flare=30, look=-20, hold=450, move=750),
    props=WIDE, view="front", mirror=True, floor=False, yaw=8,
)

# All the way down between sides.
_low = neck_at(0, 44, 55, shoulder=15.5)
MOTIONS["pull.archer"] = rnd(
    behind(_low, 90, *GRIP, flare=25, hold=200, move=1000),
    behind((25, 192), 82, *GRIP, leg=(268, 268), flare=25, look=22, hold=350, move=1200),
    behind(_low, 90, *GRIP, flare=25, hold=200, move=1000),
    behind((-25, 192), 98, *GRIP, leg=(272, 272), flare=25, look=-22, hold=350, move=1200),
    props=WIDE, view="front", mirror=True, floor=False, yaw=8,
)


def towel(x, top, bottom):
    """A towel hanging from the bar, drawn thick."""
    return [("band", x + d, top, x + d, bottom) for d in (-1.8, 0, 1.8)]


def held_towel(x, top, hand):
    """A towel with a hand closed round it: cloth above the fist, a short tail below, a knot inside."""
    return [*towel(x, top, hand + 3), *towel(x, hand - 3, hand - 11), ("bar_wide", x - 0.5, x + 0.5, hand)]


# One hand on the bar, the other low on a towel.
def helped(neck, **kw):
    return behind(neck, 90, (11, 200), (-34, 141), flare=30, **kw)


MOTIONS["pull.assisted_one_arm"] = rnd(
    helped((-4, 145.6), hold=350, move=600),
    helped((-4, 169), hold=0, move=600),
    helped((-2, 193), head=4, hold=350, move=900),
    helped((-4, 169), hold=0, move=900),
    props=[("bar_wide", -48, 36, 200), *towel(-34, 200, 119), ("bar_wide", -34.5, -33.5, 141)], view="front", mirror=True, floor=False, yaw=14,
)

# Both hands at the top, let one go, lower slowly on the other, then two hands back up.
ONE = (13, 200)
MOTIONS["pull.one_arm_negative"] = rnd(
    behind((-2, 193), 90, ONE, (-20, 200), flare=30, hold=500, move=600),
    behind((0, 192), 90, ONE, (-30, 165), flare=30, flare2=40, hold=200, move=2000),
    behind((-1, 170), 90, ONE, (-33, 130), flare=30, flare2=20, hold=0, move=2000),
    behind((-3, 145.6), 90, ONE, (-24, 92), flare=30, flare2=0, hold=500, move=700),
    behind((-3, 145.8), 90, ONE, (-20, 200), flare=30, flare2=30, hold=150, move=800),
    props=[("bar_wide", -42, 34, 200)], view="front", mirror=True, floor=False, yaw=20,
)

# From behind and to the side: the body turns a little and the free arm stays by the side.
MOTIONS["pull.one_arm"] = rnd(
    onbar(neck_at(-2, 6), 90, (277, 270), grip=6, flare=15, hand2=angles(255, 268, 12), hold=450, move=700),
    onbar((-9, 169), 97, (284, 274), grip=6, flare=18, twist=14, hip_twist=8, hand2=angles(250, 300, 16),
          head=-8, hold=0, move=700),
    onbar((-11, 194), 101, (290, 280), grip=6, flare=22, twist=26, hip_twist=14, hand2=angles(245, 345, 20),
          head=-18, hold=400, move=1000),
    onbar((-9, 169), 97, (284, 274), grip=6, flare=18, twist=14, hip_twist=8, hand2=angles(250, 300, 16),
          head=-8, hold=0, move=1000),
    props=[BAR], floor=False, yaw=-52,
)


# --- grip -------------------------------------------------------------------------------------------

def facing(neck, torso, hand, hand2, *, leg=(270, 270), **kw):
    """Facing us, placed by the neck."""
    kw.setdefault("elbow", -1)
    kw.setdefault("elbow2", 1)
    return pose(polar(neck, torso, -50), torso, hand, angles(*leg), hand2=hand2,
                foot2=angles(540 - leg[0], 540 - leg[1]), knee=1, knee2=-1, toe=-78, toe2=258, **kw)


TOWELS = [("bar_wide", -55, 55, 228), *held_towel(20, 228, 196), *held_towel(-20, 228, 196)]
HANDS = ((20, 196), (-20, 196))

# Loose first, then the shoulders draw down and hold.
MOTIONS["grip.towel_hang"] = motion(
    facing((0, 140), 90, *HANDS, flare=90, nod=16, head=0, hold=500, move=900),
    facing((0, 144), 90, *HANDS, flare=90, hold=2600, move=900),
    props=TOWELS, view="front", floor=False, yaw=16,
)

MOTIONS["grip.towel_pull"] = rnd(
    behind((0, 141.2), 90, *HANDS, flare=20, hold=350, move=600),
    behind((0, 168), 90, *HANDS, flare=30, hold=0, move=600),
    behind((0, 193), 90, *HANDS, flare=36, hold=350, move=900),
    behind((0, 168), 90, *HANDS, flare=30, hold=0, move=900),
    props=TOWELS, view="front", mirror=True, floor=False, yaw=16,
)

# Both hands, then the weight moves over to the working arm and the other rests on its fingers.
MOTIONS["grip.assisted_one_arm"] = motion(
    facing((-9, 148), 90, (8, 200), (-44, 200), flare=0, hold=500, move=1000),
    facing((-3, 149), 82, (8, 200), (-44, 200), flare=0, look=14, hold=2600, move=1000),
    props=[("bar_wide", -66, 40, 200)], view="front", floor=False, yaw=14,
)

MOTIONS["grip.one_arm_hang"] = motion(
    facing((-7, 143.8), 90, (8.5, 200), angles(236, 250), flare=90, nod=16, hold=500, move=900),
    facing((-7, 148), 90, (8.5, 200), angles(258, 266), flare=90, hold=2600, move=900),
    props=[("bar_wide", -45, 45, 200)], view="front", floor=False, yaw=20,
)


# --- rows, curls and shrugs: straight from the heels, under a low bar --------------------------------

def under_bar(heel, th, hand, **kw):
    kw.setdefault("elbow", -1)
    kw.setdefault("toe", th - 90)
    return pose(polar(heel, th, 83), th, hand, heel, **kw)


def angle_for(heel, bar_y, grip, reach, curve=0, shoulder=15.5):
    """The body angle at which the shoulders are `reach` from the hands."""
    low, high = 105.0, 200.0
    for _ in range(50):
        th = (low + high) / 2
        neck = polar(polar(heel, th, 83), th, chord_of(curve))
        d = math.sqrt(neck[0] ** 2 + (neck[1] - bar_y) ** 2 + (grip - shoulder) ** 2)
        low, high = (low, th) if d > reach else (th, high)
    return th


def touching(bar_y, along, gap, ankle=5.0):
    """Heels and body angle that put the point `along` the body and `gap` in front of it on the bar at x = 0."""
    d = math.hypot(along, gap)
    way = 180 - math.degrees(math.asin((bar_y - ankle) / d))
    return (-d * math.cos(math.radians(way)), ankle), way + math.degrees(math.atan2(gap, along))


def low(bar_y, *more):
    return [("low_bar", 0, bar_y), *more]


def bench_under(heel, top):
    return ("bench", heel[0] - 9, heel[0] + 24, 0, top)


def row(bar_y, *, ankle=5.0, grip=25.0, flare=45, up=900, down=1300, hold=350, along=122, gap=11, props=(),
        yaw=30, head=-6):
    heel, top = touching(bar_y, along, gap, ankle)
    bottom = angle_for(heel, bar_y, grip, 55.0)
    hand = (0, bar_y, grip)
    return rnd(
        under_bar(heel, bottom, hand, flare=flare, head=head, hold=300, move=up),
        under_bar(heel, top, hand, flare=flare, head=head - 4, hold=hold, move=down),
        props=low(bar_y, *props), yaw=yaw,
    )


MOTIONS["row.incline"] = row(108, flare=45, yaw=28)
MOTIONS["row.horizontal"] = row(80, flare=45, yaw=34)

_heel, _ = touching(102, 122, 11, 49)
MOTIONS["row.feet_elevated"] = row(102, ankle=49, flare=25, props=[bench_under(_heel, 45)], yaw=30)


def archer_row():
    heel, top = touching(80, 122, 11)
    start = angle_for(heel, 80, 40, 55.0)

    def p(th, shift, **kw):
        near = shift >= 0
        # The feet stay put; the trunk leans across to the working hand.
        return pose(polar(heel, th, 81.5), th, (0, 80, 40), (*heel, 13), elbow=-1, toe=th - 90,
                    flare=30 if near else 0, flare2=0 if near else 30, head=-8, tilt=shift, **kw)

    return rnd(
        p(start, 0, hold=200, move=900),
        p(top + 4.5, 28, look=16, hold=400, move=1200),
        p(start, 0, hold=200, move=900),
        p(top + 4.5, -28, look=-16, hold=400, move=1200),
        props=low(80), yaw=58,
    )


MOTIONS["row.archer"] = archer_row()


def one_arm_row():
    heel, top = touching(80, 122, 11)
    start = angle_for(heel, 80, 5, 55.0)

    def p(th, **kw):
        return pose(polar(heel, th, 83), th, (0, 80, 5), (*heel, 25), hand2=angles(th + 188, th + 180, 10),
                    elbow=-1, toe=th - 90, head=-8, **kw)

    return rnd(
        p(start, flare=20, hold=350, move=1000),
        p(top, flare=38, hold=350, move=1300),
        props=low(80), yaw=40,
    )


MOTIONS["row.one_arm"] = one_arm_row()

# Palms up: narrow grip, elbows brushing the sides.
MOTIONS["curl.underhand_incline"] = row(104, grip=15.5, flare=2, hold=400, up=1000, down=1400, yaw=16)


def curl_points(bar_y, ankle=5.0, grip=17.0):
    """Arms straight, and forehead at the bar with the upper arms where they started."""
    heel, top = touching(bar_y, 155, 12, ankle)
    return heel, angle_for(heel, bar_y, grip, 55.0), top


def curl(bar_y, *, ankle=5.0, down=2000, up=1000, props=(), yaw=26):
    heel, bottom, top = curl_points(bar_y, ankle)
    hand = (0, bar_y, 17)
    return rnd(
        under_bar(heel, bottom, hand, flare=4, head=-6, hold=300, move=up),
        under_bar(heel, top, hand, flare=4, head=-8, hold=400, move=down),
        props=low(bar_y, *props), yaw=yaw,
    )


MOTIONS["curl.incline_curl"] = curl(114, down=1400, yaw=22)
MOTIONS["curl.full"] = curl(80, yaw=28)
_heel, _, _ = curl_points(100, 49)
MOTIONS["curl.feet_raised"] = curl(100, ankle=49, props=[bench_under(_heel, 45)], yaw=32)


def curl_hold():
    heel, bottom, top = curl_points(80)
    hand = (0, 80, 17)
    return motion(
        under_bar(heel, bottom, hand, flare=4, head=-6, hold=250, move=1100),
        under_bar(heel, top, hand, flare=4, head=-8, hold=2600, move=1100),
        under_bar(heel, top + 0.9, hand, flare=4, head=-8, hold=400, move=900),
        props=low(80), yaw=36,
    )


MOTIONS["curl.hold"] = curl_hold()


def inverted_shrug():
    heel, _ = touching(80, 122, 11)
    grip = 22.0
    loose = angle_for(heel, 80, grip, 57.0)
    tight = angle_for(heel, 80, grip, 49.0, curve=-4)
    hand = (0, 80, grip)
    return motion(
        under_bar(heel, loose, hand, flare=90, head=14, hold=500, move=1000),
        under_bar(heel, tight, hand, flare=90, head=-14, curve=-4, hold=800, move=1100),
        props=low(80), yaw=7,
    )


MOTIONS["shrug.inverted"] = inverted_shrug()


def support_shrug(shrug, **kw):
    # Straight arms: the shoulders stay 55 above the hands and the body moves between them.
    return pose((0, 92 + 54.8 - 50 - shrug), 90, (0, 92, 15.5), angles(276, 270), toe=292, elbow=1, shrug=shrug, **kw)


MOTIONS["shrug.support"] = rnd(
    support_shrug(-5, hold=600, move=1400),
    support_shrug(7, head=-4, hold=400, move=900),
    props=[("parallel", 0, 92)], yaw=-34,
)


def shrug_hang(shrug, **kw):
    y = 200 - math.sqrt(54.8 ** 2 - (24 - 15.5) ** 2) - shrug
    return behind((0, y), 90, (24, 200), (-24, 200), shrug=shrug, **kw)


MOTIONS["shrug.hanging"] = rnd(
    shrug_hang(7, nod=10, hold=600, move=900),
    shrug_hang(-5, hold=2000, move=1600),
    props=[("bar_wide", -52, 52, 200)], view="front", mirror=True, floor=False, yaw=8,
)


# --- rings ------------------------------------------------------------------------------------------

def ring_plank(th, **kw):
    return pose(polar((0, 9), th, 83), th, (114.4, 22, 18), (0, 9), elbow=-1, toe=-65, head=5, flare=45, **kw)


MOTIONS["rings.ring_push"] = rnd(
    ring_plank(30.7, hold=400, move=1200),
    ring_plank(11.0, hold=300, move=900),
    props=[("rings", 114.4, 200)], yaw=36,
)



def support_front(neck_y, *, leg, flare=0, **kw):
    return pose((0, neck_y - 50), 90, (18, 100), leg[0], hand2=(-18, 100), foot2=leg[1], elbow=-1, elbow2=1,
                knee=1, knee2=-1, flare=flare, **kw)


# Step up from the floor, then hold.
MOTIONS["rings.support"] = motion(
    support_front(137, leg=((7, 4), (-7, 4)), flare=-55, toe=-25, toe2=205, hold=400, move=900),
    support_front(154.8, leg=((6, 22.2), (-6, 22.2)), toe=-80, toe2=260, hold=1600, move=800),
    support_front(154.2, leg=((6, 21.8), (-6, 21.8)), toe=-80, toe2=260, hold=1000, move=800),
    props=[("rings", 0, 235)], view="front", yaw=24,
)

# Feet on the floor to set the wrists, then the weight goes on with the elbows a little bent.
# The wrist sits inside the ring and the hand folds over it: a false grip.
_FALSE = dict(palm=(1, .1, 0), thumb=(0, 0, -1), grip=.85)
MOTIONS["rings.false_grip"] = motion(
    pose((0, 87), 90, (3, 192, 15), (0, 4), elbow=-1, toe=0, flare=40, head=-14, hold=600, move=1100, **_FALSE),
    pose((-2, 89), 91, (3, 192, 15), angles(283, 232), elbow=-1, toe=245, flare=60, head=-14, hold=2600,
         move=1100, **_FALSE),
    props=[("rings", 3, 262)], yaw=46,
)


def ring_dip(neck, torso, thigh, shin, **kw):
    return pose(polar(neck, torso, -50), torso, (0, 112, 18), angles(thigh, shin), elbow=-1, toe=shin + 20, **kw)


MOTIONS["rings.dip"] = rnd(
    ring_dip((2, 166.9), 86, 278, 232, flare=8, hold=450, move=1400),
    ring_dip((11, 131), 62, 282, 222, flare=20, head=12, hold=250, move=1000),
    props=[("rings", 0, 240)], yaw=28,
)


def ring_mu(neck, torso, z, thigh, shin, **kw):
    kw.setdefault("elbow", -1)
    return pose(polar(neck, torso, -50), torso, (0, 190, z), angles(thigh, shin), toe=shin + 20, **kw)


_hang = ring_mu((-2, 135.2), 90, 18, 280, 262, flare=30, hold=400, move=600)
MOTIONS["rings.muscle_up"] = rnd(
    _hang,
    ring_mu((-15, 201), 112, 13, 303, 290, flare=25, head=-10, hold=0, move=300),
    ring_mu((-6, 214), 84, 17, 300, 286, flare=45, hold=0, move=300),
    ring_mu((10, 212), 55, 19, 298, 282, flare=30, head=10, hold=200, move=800),
    ring_mu((2, 244.8), 84, 18, 282, 272, flare=8, hold=600, move=1100),
    ring_mu((10, 212), 55, 19, 298, 282, flare=30, head=10, hold=0, move=900),
    ring_mu((-15, 195), 108, 14, 295, 280, flare=25, hold=0, move=1000),
    props=[("rings", 0, 285)], floor=False, yaw=30,
)


# --- prone floor pulls: lying face down, head to the right --------------------------------------------

def prone(hand, *, torso=0.0, hip=(0, 9), head=4, **kw):
    kw.setdefault("elbow", 1)
    return pose(hip, torso, hand, angles(180, 180), toe=180, head=head, **kw)


MOTIONS["floor_pull.w_pull"] = motion(
    prone((64, 4, 37), flare=92, hold=350, move=1100),
    prone((52, 14, 31), flare=68, hold=900, move=1200),
    yaw=44,
)

MOTIONS["floor_pull.t_raise"] = motion(
    prone((51, 3, 70), flare=20, hold=350, move=1100),
    prone((50, 17, 69.8), flare=20, hold=800, move=1300),
    yaw=62,
)

MOTIONS["floor_pull.y_raise"] = motion(
    prone((97.5, 3, 42.5), flare=20, hold=350, move=1100),
    prone((96.5, 18, 43), flare=20, hold=800, move=1300),
    yaw=-18,
)

MOTIONS["floor_pull.lat_pull"] = motion(
    prone((102, 9, 22), flare=80, hold=300, move=800),
    prone((80, 12, 36), flare=92, torso=3, hold=0, move=800),
    prone((58, 14, 30), flare=91, torso=5, hold=700, move=1300),
    yaw=34,
)


def drag(sx, sy, flare=12, **kw):
    torso = math.degrees(math.asin((sy - 9) / 50))
    return pose(polar((sx, sy), torso, -50), torso, (108, 2, 19), angles(180, 180), toe=180, elbow=-1, flare=flare,
                head=5, **kw)


# Forearms stay planted; the body slides up until the shoulders are over the elbows.
MOTIONS["floor_pull.towel_pull"] = rnd(
    drag(55, 16, hold=350, move=1300),
    drag(82, 18, hold=400, move=1100, flare=80),
    props=[("bench", 0, 70, -2, 0.5)], yaw=40,
)


# Palms stay wide of the head; straight arms sweep the body past them.
def sweep(sx, sy, **kw):
    torso = math.degrees(math.asin((sy - 9) / 50))
    return pose(polar((sx, sy), torso, -50), torso, (72, 2, 65), angles(180, 180), toe=180, elbow=1, flare=0,
                head=6, **kw)


MOTIONS["floor_pull.straight_arm"] = rnd(
    sweep(51, 10, hold=400, move=800),
    sweep(72, 23, hold=0, move=800),
    sweep(93, 10, hold=400, move=600),
    sweep(72, 14, hold=0, move=600),
    props=[("bench", 5, 80, -2, 0.5)], yaw=56,
)


# --- bands at a door --------------------------------------------------------------------------------

def stand(hand, *, near=13.0, **kw):
    """A split stance facing the door; near = where the near foot goes, the far one opposite."""
    return pose((0, 85), 90, hand, (near, 4), foot2=(-near, 4), toe=0, toe2=0, knee=1, **kw)


DOOR = ("wall", 96)

MOTIONS["band_pull.door_row"] = rnd(
    stand((51, 119, 7), elbow=-1, flare=10, hold=300, move=900),
    stand((8, 110, 17), elbow=-1, flare=14, curve=-2.5, head=-2, hold=500, move=1200),
    props=[DOOR, ("band_hand", 96, 120)], yaw=20,
)

# Seen from behind: only the pulling arm moves, the opposite foot is forward.
MOTIONS["band_pull.single_arm_row"] = rnd(
    stand((51, 119, 11), near=-13, elbow=-1, flare=10, hand2=angles(262, 278, 8), hold=300, move=900),
    stand((5, 108, 19), near=-13, elbow=-1, flare=16, hand2=angles(262, 278, 8), hold=500, move=1200),
    props=[DOOR, ("band_hand", 96, 120)], yaw=-32,
)

MOTIONS["band_pull.face_pull"] = rnd(
    stand((52, 147, 8), elbow=1, flare=80, hold=300, move=800),
    stand((30, 151, 22), elbow=1, flare=88, hold=0, move=300),
    stand((8, 156, 23), elbow=1, flare=92, curve=-2, hold=600, move=1200),
    props=[DOOR, ("band_hand", 96, 153)], yaw=-40,
)


# --- front lever pulls ------------------------------------------------------------------------------

def lever(sx, torso, legs, *, y=None, **kw):
    neck = (sx, y) if y is not None else neck_at(sx, 18)
    kw.setdefault("flare", 20)
    toe = legs[1] + (30 if torso < 100 else 12)
    return onbar(neck, torso, legs, grip=18, toe=toe, **kw)


_tuck = [(-2, 90, (273, 268)), (-10, 112, (15, 265)), (-18, 146, (95, 300)), (-25, 180, (146, 338))]


def tuck_at(k, **kw):
    sx, torso, legs = _tuck[k]
    return lever(sx, torso, legs, head=-8 if k == 3 else 0, **kw)


MOTIONS["lever_pull.tuck_raise"] = rnd(
    tuck_at(0, hold=350, move=350), tuck_at(1, move=300), tuck_at(2, move=350), tuck_at(3, hold=450, move=550),
    tuck_at(2, move=500), tuck_at(1, move=550),
    props=[BAR], floor=False, yaw=12,
)

MOTIONS["lever_pull.tuck_pull"] = rnd(
    lever(-25, 180, (142, 336), head=-8, hold=400, move=550),
    lever(-32, 180, (142, 336), y=157, head=-10, hold=0, move=500),
    lever(-32, 180, (142, 336), y=165, head=-12, hold=350, move=800),
    lever(-32, 180, (142, 336), y=157, head=-10, hold=0, move=800),
    props=[BAR], floor=False, yaw=-30,
)

_full = [(-2, 90, (270, 270)), (-13, 115, (295, 295)), (-29, 148, (328, 328)), (-40, 180, (0, 0))]


def full_at(k, **kw):
    sx, torso, legs = _full[k]
    return lever(sx, torso, legs, head=-8 if k == 3 else 0, **kw)


MOTIONS["lever_pull.raise"] = rnd(
    full_at(0, hold=350, move=450), full_at(1, move=400), full_at(2, move=450), full_at(3, hold=500, move=650),
    full_at(2, move=600), full_at(1, move=650),
    props=[BAR], floor=False, yaw=12,
)

MOTIONS["lever_pull.full_pull"] = rnd(
    lever(-40, 180, (0, 0), head=-8, hold=450, move=500),
    lever(-35, 180, (0, 0), y=176, head=-10, hold=0, move=450),
    lever(-28, 180, (0, 0), y=189, head=-12, hold=300, move=800),
    lever(-35, 180, (0, 0), y=176, head=-10, hold=0, move=800),
    props=[BAR], floor=False, yaw=22,
)


# --- iron cross -------------------------------------------------------------------------------------
# Facing us between the rings. The rings stay at one height; the body sinks as the arms open.

RING_Y = 150


def cross(a, **kw):
    """Arms `a` degrees out from hanging straight down beside the body."""
    r = math.radians(a)
    neck = RING_Y + 55 * math.cos(r)
    x = 15.5 + 55 * math.sin(r)
    return pose((0, neck - 50), 90, (x, RING_Y), angles(269, 269), hand2=(-x, RING_Y), foot2=angles(271, 271),
                elbow=-1, elbow2=1, knee=1, knee2=-1, toe=-78, toe2=258, **kw)


RINGS = ("rings", 0, 275)
IRON = dict(view="front", floor=False, yaw=8)

# A band from ring to ring under the feet takes part of the weight.
MOTIONS["iron_cross.band"] = motion(
    cross(87, hold=600, move=900),
    cross(89.5, hold=2600, move=900),
    props=[("band", -70.5, RING_Y, 0, 11), ("band", 70.5, RING_Y, 0, 11), RINGS], **IRON,
)

def on_box(**kw):
    """Standing on a low box, the arms resting by the sides."""
    return pose((0, 110), 90, (22, 106), angles(269, 269), hand2=(-22, 106), foot2=angles(271, 271), elbow=-1,
                elbow2=1, knee=1, knee2=-1, toe=-78, toe2=258, **kw)


# Slowly out, stopping just short of level, then stand on the box and start again. Never press back up.
MOTIONS["iron_cross.negative"] = rnd(
    cross(4, hold=700, move=1400),
    cross(32, hold=0, move=1400),
    cross(58, hold=0, move=1400),
    cross(79, head=0, hold=500, move=900),
    on_box(hold=700, move=900),
    props=[("bench", -18, 18, 0, 22), RINGS], **IRON,
)

MOTIONS["iron_cross.full"] = motion(
    cross(4, hold=400, move=800),
    cross(46, hold=0, move=800),
    cross(90, hold=2600, move=900),
    props=[RINGS], **IRON,
)


def maltese(neck, z, **kw):
    return pose((neck[0] - 50, neck[1]), 0, (0, 16, z), angles(180, 180), toe=180, elbow=-1, flare=20, head=6, **kw)


# Low rings: from a support above them, lean forward and open until the body is level just above ring height.
MOTIONS["iron_cross.maltese"] = motion(
    maltese((7, 66.5), 37, hold=400, move=800),
    maltese((19, 52), 53, hold=0, move=800),
    maltese((30, 38), 56, hold=2600, move=1000),
    props=[("rings", 0, 150)], yaw=44,
)


# --- muscle-up --------------------------------------------------------------------------------------

def dip_bar(neck, torso, legs, **kw):
    return onbar(neck, torso, legs, grip=19, bar=(0, 110), toe=legs[1] + 30, **kw)


MOTIONS["muscle_up.straight_bar_dip"] = rnd(
    dip_bar((3.5, 164.8), 75, (287, 283), flare=10, hold=450, move=1300),
    dip_bar((10.5, 139), 52, (306, 300), flare=30, head=14, hold=250, move=900),
    props=[("bar", 0, 110)], floor=False, yaw=26,
)


def mu(neck, torso, legs, *, grip=20.0, **kw):
    kw.setdefault("flare", 35)
    return onbar(neck, torso, legs, grip=grip, **kw)


# Chest to bar: fast up, lean back, lower with control.
MOTIONS["muscle_up.high_pull"] = rnd(
    mu(neck_at(-2, 20), 90, (275, 272), hold=350, move=220),
    mu((-12, 180), 103, (284, 280), head=-6, hold=0, move=230),
    mu((-14, 209), 112, (293, 289), head=-16, hold=300, move=650),
    mu((-11, 178), 101, (283, 279), head=-6, hold=0, move=650),
    props=[BAR], floor=False, yaw=-28,
)

# A swing to start, a fast pull round the bar, a quick turn and a press.
MOTIONS["muscle_up.full"] = rnd(
    mu(neck_at(-2, 20), 90, (272, 270), hold=250, move=400),
    mu((9, 147.5), 79, (253, 246), head=4, hold=0, move=450),
    mu((-24, 209), 117, (316, 311), head=-14, hold=0, move=230),
    mu((-6, 230), 80, (312, 305), flare=50, head=6, hold=0, move=230),
    mu((8, 227), 56, (303, 296), head=10, hold=120, move=600),
    mu((3, 255), 75, (287, 283), flare=10, hold=600, move=1000),
    mu((8, 227), 56, (303, 296), head=10, hold=0, move=900),
    mu((-15, 195), 106, (292, 288), hold=0, move=900),
    props=[BAR], floor=False, yaw=24,
)

# No swing and no kick: the legs hold one shape all the way.
_q = (284, 282)
MOTIONS["muscle_up.strict"] = rnd(
    mu((-2, 146.2), 90, _q, head=-8, hold=900, move=900),
    mu((-19, 188), 107, _q, head=-12, hold=0, move=900),
    mu((-23, 214), 115, _q, head=-14, hold=150, move=700),
    mu((-5, 231), 80, _q, flare=50, head=6, hold=0, move=700),
    mu((8, 227), 56, _q, head=10, hold=250, move=1200),
    mu((3, 255), 75, _q, flare=10, hold=600, move=1100),
    mu((8, 227), 56, _q, head=10, hold=0, move=1100),
    mu((-16, 195), 107, _q, hold=0, move=1100),
    props=[BAR], floor=False, yaw=17,
)

# Slowly from the top to a hang, then climb onto the box and get back above the bar from there.
MOTIONS["muscle_up.negative"] = rnd(
    mu((3, 255), 75, _q, flare=10, hold=600, move=1800),
    mu((8, 227), 56, _q, head=10, hold=300, move=1500),
    mu((-5, 231), 80, _q, flare=50, head=6, hold=0, move=1500),
    mu((-23, 212), 114, _q, head=-14, hold=0, move=1500),
    mu((-14, 178), 104, _q, hold=0, move=1400),
    mu(neck_at(-2, 20), 90, (276, 273), hold=500, move=900),
    step_up((-20, 176), 94, (30, 104), grip=20, hold=100, move=900),
    step_up((-18, 222), 100, (30, 104), grip=20, hold=400, move=800),
    props=[BAR, ("bench", 22, 52, 0, 100)], floor=False, yaw=36,
)


# Near foot in the loop the whole way, the other ankle crossed behind.
def mu_band(neck, torso, leg, far, **kw):
    return mu(neck, torso, leg, far=far, **kw)


MOTIONS["muscle_up.band"] = rnd(
    mu_band(neck_at(-2, 20), 90, (273, 270), (262, 222), hold=350, move=600),
    mu_band((-24, 210), 116, (301, 297), (288, 250), head=-14, hold=0, move=350),
    mu_band((-6, 230), 80, (296, 291), (283, 245), flare=50, head=6, hold=0, move=350),
    mu_band((8, 227), 56, (292, 286), (279, 240), head=10, hold=150, move=700),
    mu_band((3, 255), 75, (282, 277), (270, 232), flare=10, hold=600, move=1100),
    mu_band((8, 227), 56, (292, 286), (279, 240), head=10, hold=0, move=900),
    mu_band((-16, 195), 107, (286, 282), (273, 236), hold=0, move=900),
    props=[BAR, ("band_foot", 0, 200)], floor=False, yaw=40,
)
