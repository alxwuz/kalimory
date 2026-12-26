"""Pulling chains: pull, row, muscle_up, levers, grip, floor_pull, curl, shrug, band_pull, human_flag."""
import math

from rig import angles, motion, polar, pose

MOTIONS = {}

BAR = (0, 200)
HIGH = [("bar", *BAR)]


def on_bar(sx, reach=55.0, bar=BAR):
    """A shoulder at x = sx hanging `reach` below the bar."""
    return (sx, bar[1] - math.sqrt(reach ** 2 - (sx - bar[0]) ** 2))


def under(shoulder, torso, curve=0):
    """The hip that puts the shoulders there."""
    return polar(shoulder, torso, -2 * math.sqrt(25 ** 2 - curve ** 2 * 0.9))


def add(p, angle, length):
    return polar(p, angle, length)


def legs(thigh, shin=None):
    return angles(thigh, thigh if shin is None else shin)


def hang(sh, torso, leg=(268, 266), *, hand=BAR, leg2=None, toe=None, toe2=None, elbow=-1, **kw):
    """A side view pose under (or over) the bar, placed by the shoulders."""
    extra = {}
    if leg2 is not None:
        extra = dict(foot2=legs(*leg2), toe2=leg2[1] + 30 if toe2 is None else toe2)
    return pose(under(sh, torso, kw.get("curve", 0)), torso, hand, legs(*leg), toe=leg[1] + 30 if toe is None else toe,
                elbow=elbow, **extra, **kw)


def front(neck, hand, hand2, *, foot=None, foot2=None, elbow=-1, elbow2=1, toe=-80, toe2=260, **kw):
    """Facing us and upright, placed by the neck; legs hang straight unless given."""
    hip = (neck[0], neck[1] - 50)
    foot = foot or (hip[0] + 8, hip[1] - 83)
    foot2 = foot2 or (hip[0] - 8, hip[1] - 83)
    return pose(hip, 90, hand, foot, hand2=hand2, foot2=foot2, elbow=elbow, elbow2=elbow2,
                knee=1, knee2=-1, toe=toe, toe2=toe2, **kw)


# --- pull -------------------------------------------------------------------------------------------

WIDE = [("bar_wide", -55, 55, 200)]

MOTIONS["pull.dead_hang"] = motion(
    front((0, 144), (22, 200), (-22, 200), move=1400, hold=300),
    front((0, 142.5), (22, 200), (-22, 200), move=1400, hold=2600),
    props=WIDE, view="front", floor=False,
)

# Arms stay straight: only the shoulders draw down and the chest comes up.
MOTIONS["pull.scapular"] = motion(
    hang(on_bar(-1, 57.5), 90, head=-32, hold=350, move=1000),
    hang(on_bar(-11, 54.6), 99, (280, 274), head=4, curve=-3, hold=600, move=1000),
    props=HIGH, floor=False,
)

DEAD = dict(sh=on_bar(-2), torso=90)

MOTIONS["pull.negative"] = motion(
    hang((-14, 193), 100, (272, 250), head=-28, hold=700, move=3500),
    hang(**DEAD, leg=(268, 255), hold=300, move=900),
    props=HIGH, floor=False,
)

# Near foot in the loop of the band, the other leg crossed behind it.
MOTIONS["pull.band"] = motion(
    hang(on_bar(-2), 90, (284, 272), leg2=(268, 205), hold=250, move=900),
    hang((-14, 192), 103, (294, 270), leg2=(276, 210), head=-28, hold=300, move=900),
    props=HIGH + [("band_foot", *BAR)], floor=False,
)

# Upright, elbows driven down in front of the ribs.
MOTIONS["pull.chin"] = motion(
    hang(on_bar(-2), 90, (270, 266), hold=250, move=900),
    hang((-13, 196), 90, (276, 258), head=-26, hold=300, move=1000),
    props=HIGH, floor=False,
)

# Wide overhand grip, facing us: elbows out and down.
MOTIONS["pull.full"] = motion(
    front((0, 144.5), (28, 200), (-28, 200), hold=250, move=900),
    front((0, 191), (28, 200), (-28, 200), hold=300, move=1100),
    props=WIDE, view="front", floor=False,
)

MOTIONS["pull.l_sit_pull"] = motion(
    hang(on_bar(-14), 92, (0, 0), toe=30, hold=350, move=1000),
    hang((-18, 191), 100, (2, 2), toe=32, head=-30, hold=300, move=1100),
    props=HIGH, floor=False,
)

# Stays at the top and travels from one hand to the other.
GRIP = ((44, 200), (-44, 200))
MOTIONS["pull.typewriter"] = motion(
    front((0, 154), *GRIP, hold=200, move=900),
    front((23, 193), *GRIP, hold=300, move=1400),
    front((-23, 193), *GRIP, hold=300, move=900),
    props=[("bar_wide", -65, 65, 200)], view="front", floor=False,
)

# Up to one hand, down to the middle, up to the other.
MOTIONS["pull.archer"] = motion(
    front((0, 154), *GRIP, hold=150, move=900),
    front((25.5, 192), *GRIP, hold=350, move=900),
    front((0, 154), *GRIP, hold=150, move=900),
    front((-25.5, 192), *GRIP, hold=350, move=900),
    props=[("bar_wide", -65, 65, 200)], view="front", loop="round", floor=False,
)

# Both hands at the top, let one go, lower on the other, then two hands back up.
ONE = (26, 200)
MOTIONS["pull.one_arm_negative"] = motion(
    front((-3, 191), ONE, (-26, 200), hold=350, move=500),
    front((-1, 190), ONE, (-34, 150), hold=300, move=3600),
    front((10, 145), ONE, (-25, 95), hold=350, move=600),
    front((0, 146), ONE, (-26, 200), hold=150, move=800),
    props=WIDE, view="front", loop="round", floor=False,
)

# From the side: the far arm is held free behind the back, the working elbow comes down to the ribs.
MOTIONS["pull.one_arm"] = motion(
    hang(on_bar(-2), 90, (274, 262), hand2=angles(236, 248), hold=400, move=1200),
    hang((-12, 196), 94, (286, 250), hand2=angles(232, 256), head=-24, hold=350, move=1400),
    props=HIGH, floor=False,
)


# --- muscle-up --------------------------------------------------------------------------------------

def mu_hang(**kw):
    return hang(on_bar(-2), 90, (278, 272), **kw)


def mu_high(**kw):
    return hang((-11, 205), 108, (298, 282), **kw)


def mu_turn(**kw):
    return hang((1, 216), 58, (300, 278), **kw)


def mu_dip(**kw):
    return hang((2, 224), 66, (290, 274), **kw)


def mu_top(**kw):
    return hang((-2, 254.8), 82, (278, 268), **kw)


MOTIONS["muscle_up.high_pull"] = motion(
    mu_hang(hold=350, move=450),
    mu_high(hold=250, move=1000),
    props=HIGH, floor=False,
)

MOTIONS["muscle_up.negative"] = motion(
    mu_top(hold=500, move=1500),
    mu_dip(hold=150, move=1500),
    mu_turn(hold=100, move=1200),
    mu_high(move=1400),
    mu_hang(hold=350, move=500),
    mu_high(move=600),
    props=HIGH, loop="round", floor=False,
)

# Near foot in the band the whole way.
MOTIONS["muscle_up.band"] = motion(
    hang(on_bar(-2), 90, (282, 272), leg2=(268, 210), hold=250, move=550),
    hang((-16, 204), 108, (304, 278), leg2=(292, 220), move=400),
    hang((1, 216), 58, (304, 272), leg2=(290, 215), move=450),
    hang((2, 224), 66, (294, 268), leg2=(280, 210), move=700),
    hang((-2, 254.8), 82, (280, 264), leg2=(268, 205), hold=500, move=900),
    props=HIGH + [("band_foot", *BAR)], floor=False,
)

MOTIONS["muscle_up.full"] = motion(
    mu_hang(hold=350, move=400),
    mu_high(move=300),
    mu_turn(move=350),
    mu_dip(move=600),
    mu_top(hold=600, move=900),
    props=HIGH, floor=False,
)


# --- front lever ------------------------------------------------------------------------------------

def lever(sx, torso, leg, leg2=None, *, sh=None, **kw):
    """Straight arms, shoulders at x = sx under the bar."""
    sh = sh or on_bar(sx)
    return hang(sh, torso, leg, leg2=leg2, toe=leg[1] + 10, toe2=None if leg2 is None else leg2[1] + 10, **kw)


def front_hold(sx, way_in, hold_pose, curve=0):
    """Way in with the body still angled, then level."""
    (in_torso, in_leg, in_leg2), (leg, leg2) = way_in, hold_pose
    return motion(
        lever(sx * 0.5, in_torso, in_leg, in_leg2, curve=curve, hold=200, move=1200),
        lever(sx, 180, leg, leg2, curve=curve, hold=2600, move=1200),
        props=HIGH, floor=False,
    )


TUCK = (152, 340)
MOTIONS["front_lever.tuck"] = front_hold(-22, (128, (122, 300), None), (TUCK, None), curve=5)
# Back flat, hips and knees at a right angle.
MOTIONS["front_lever.adv_tuck"] = front_hold(-28, (135, (115, 300), None), ((84, 354), None))
MOTIONS["front_lever.one_leg"] = front_hold(-33, (140, (325, 325), (112, 290)), ((0, 0), (148, 342)))
# Seen from the side the spread legs part above and below the body line.
MOTIONS["front_lever.straddle"] = front_hold(-37, (145, (330, 330), (310, 310)), ((11, 11), (-15, -15)))
MOTIONS["front_lever.full"] = front_hold(-42, (148, (328, 328), None), ((0, 0), None))


# --- back lever -------------------------------------------------------------------------------------

def back_hold(sx, way_in, hold_pose, curve=0):
    (in_torso, in_leg, in_leg2), (leg, leg2) = way_in, hold_pose
    return motion(
        lever(sx * 0.4, in_torso, in_leg, in_leg2, curve=curve, hold=200, move=1300),
        lever(sx, 0, leg, leg2, curve=curve, hold=2600, move=1300),
        props=HIGH, floor=False,
    )


german = dict(sh=(24, 150.5), torso=42, leg=(264, 258))

MOTIONS["back_lever.skin_the_cat"] = motion(
    lever(0, 90, (270, 268), sh=on_bar(-2), hold=300, move=900),
    lever(0, 160, (130, 320), sh=on_bar(-14), curve=8, move=900),
    lever(0, 268, (95, 250), sh=on_bar(0), curve=8, move=900),
    lever(0, 350, (320, 195), sh=on_bar(17), curve=8, move=1200),
    hang(**german, hold=700, move=1200),
    props=HIGH, floor=False,
)

MOTIONS["back_lever.german_hang"] = motion(
    lever(0, 352, (322, 194), sh=on_bar(18), curve=8, hold=250, move=1600),
    hang(**german, hold=2600, move=1600),
    props=HIGH, floor=False,
)

MOTIONS["back_lever.tuck"] = back_hold(22, (315, (335, 195), None), ((332, 196), None), curve=5)
MOTIONS["back_lever.adv_tuck"] = back_hold(28, (320, (310, 185), None), ((268, 178), None))
MOTIONS["back_lever.straddle"] = back_hold(36, (325, (200, 200), (222, 222)), ((169, 169), (195, 195)))
MOTIONS["back_lever.full"] = back_hold(40, (328, (148, 148), None), ((180, 180), None))


# --- human flag -------------------------------------------------------------------------------------
# Facing us, the pole on the left.

POLE = [("pole", 0)]


def flag(neck, torso, top, bottom, **kw):
    """Body out to the side of the pole: `top` and `bottom` are each (thigh, shin). The near hand is high."""
    return pose(polar(neck, torso, -50), torso, (0, 159), legs(*top), hand2=(0, 41), foot2=legs(*bottom),
                elbow=1, elbow2=-1, toe=top[1], toe2=bottom[1], **kw)


def flag_hold(way_in, top, bottom):
    return motion(
        flag((22, 101), 142, way_in[0], way_in[1], hold=200, move=1300),
        flag((33.5, 100), 180, top, bottom, hold=2600, move=1300),
        props=POLE, view="front",
    )


# Upright beside the pole: the far hand high, the near arm pushing low.
MOTIONS["human_flag.vertical"] = motion(
    pose((23, 87), 90, (0, 178), (33, 4), hand2=(0, 98), foot2=(15, 4), elbow=-1, elbow2=1, knee=1, knee2=-1,
         toe=-30, toe2=210, head=28, hold=300, move=1100),
    pose((22, 102), 90, (0, 194), (30, 19), hand2=(0, 98), foot2=(14, 19), elbow=-1, elbow2=1, knee=1, knee2=-1,
         toe=-75, toe2=255, head=30, hold=2600, move=1100),
    props=POLE, view="front",
)
# Knees drawn in towards the chest.
MOTIONS["human_flag.tuck"] = flag_hold(((268, 348), (282, 352)), (158, 312), (212, 345))
MOTIONS["human_flag.one_leg"] = flag_hold(((322, 322), (268, 350)), (0, 0), (212, 345))
MOTIONS["human_flag.straddle"] = flag_hold(((328, 328), (317, 317)), (22, 22), (-22, -22))
MOTIONS["human_flag.full"] = flag_hold(((322, 322), (317, 317)), (-4, -4), (4, 4))


# --- grip -------------------------------------------------------------------------------------------

def towels(x=22):
    ends = [("band", x, 196, x + 9, 170), ("band", -x, 196, -x - 9, 170)]
    return [("bar_wide", -55, 55, 215), ("band", x, 215, x, 196), ("band", -x, 215, -x, 196), *ends]


HIGHWIDE = [("bar_wide", -55, 55, 200)]
TOWEL = ((22, 196), (-22, 196))

MOTIONS["grip.towel_hang"] = motion(
    front((0, 142), *TOWEL, hold=300, move=1400),
    front((0, 140.5), *TOWEL, hold=2600, move=1400),
    props=towels(), view="front", floor=False,
)

# Body under the working hand, the other arm reaching out to rest a few fingers on the bar.
MOTIONS["grip.assisted_one_arm"] = motion(
    front((-4, 145), (13, 200), (-37, 200), hold=300, move=1400),
    front((-4, 145.8), (13, 200), (-37, 200), hold=2600, move=1400),
    props=HIGHWIDE, view="front", floor=False,
)

MOTIONS["grip.one_arm_hang"] = motion(
    front((-9, 145.5), (8, 200), (-28, 92), hold=300, move=1400),
    front((-9, 144), (8, 200), (-28, 90.5), hold=2600, move=1400),
    props=HIGHWIDE, view="front", floor=False,
)

MOTIONS["grip.towel_pull"] = motion(
    front((0, 142), *TOWEL, hold=250, move=1000),
    front((0, 188), *TOWEL, hold=300, move=1200),
    props=towels(), view="front", floor=False,
)


# --- rows, curls and shrugs under a low bar ---------------------------------------------------------

def plank_row(a, torso, bar, *, hand=None, **kw):
    """Straight body from the heels at `a`, hands on the bar."""
    return pose(polar(a, torso, 83), torso, hand or bar, a, toe=torso - 90, elbow=-1, **kw)


def heels(bar_y, reach, lean, ankle_y=4.0):
    """Where the heels go so that `reach` along a body at `lean` degrees from them meets the bar at (0, bar_y)."""
    return (-math.cos(math.radians(lean)) * reach, ankle_y), (0, bar_y)


def post(bar_y):
    """The upright that holds a low bar, so the bar can be seen."""
    return ("bench", -1.5, 1.5, 0, bar_y - 3)


def row(bar_y, ankle_y=4.0, *, props=(), one=False, up_hold=350):
    # At the top the chest is at the bar: 123 along the body from the heels and 9 in front of it.
    reach = math.hypot(123, 9)
    aim = 180 - math.degrees(math.asin((bar_y - ankle_y) / reach))
    a, bar = heels(bar_y, reach, aim, ankle_y)
    top = aim + math.degrees(math.atan2(9, 123))
    bottom = top + 20.0

    def one_pose(torso, **kw):
        extra = {}
        if one:
            # The free arm is held straight, clear of the body. Feet set wide are one behind the other from the side.
            extra = dict(hand2=angles(torso + 208, torso + 200))
        return plank_row(a, torso, bar, **extra, **kw)

    return motion(one_pose(bottom, hold=250, move=900), one_pose(top, hold=up_hold, move=1200),
                  props=[post(bar_y), ("bar", *bar), *props])


def bench_at(bar_y, ankle_y=54):
    reach = math.hypot(123, 9)
    a, _ = heels(bar_y, reach, 180 - math.degrees(math.asin((bar_y - ankle_y) / reach)), ankle_y)
    return [("bench", a[0] - 10, a[0] + 24, 0, ankle_y - 5)]


MOTIONS["row.incline"] = row(112)
MOTIONS["row.horizontal"] = row(80)
MOTIONS["row.feet_elevated"] = row(100, 54, props=bench_at(100))
MOTIONS["row.one_arm"] = row(80, one=True)


# Seen from above: the bar lies across the chest, one arm bends while the other stays straight along it.
def above(neck, **kw):
    hip = (neck[0], neck[1] - 50)
    # Heels stay close to where they are; the legs swing a little as the body shifts.
    heel = hip[0] * 0.3
    low = hip[1] - math.sqrt(83 ** 2 - (hip[0] - heel) ** 2)
    return pose(hip, 90, (52, 132), (heel + 8, low), hand2=(-52, 132), foot2=(heel - 8, low),
                elbow=-1, elbow2=1, knee=1, knee2=-1, toe=-60, toe2=240, **kw)


MOTIONS["row.archer"] = motion(
    above((0, 141), hold=200, move=900),
    above((19, 141), hold=400, move=900),
    above((0, 141), hold=200, move=900),
    above((-19, 141), hold=400, move=900),
    props=[("bar_wide", -75, 75, 132)], view="front", loop="round", floor=False,
)

# Palms up, elbows kept close to the ribs.
MOTIONS["curl.underhand_incline"] = row(104, up_hold=450)


def curl_body(bar_y, ankle_y=4.0):
    """Heels, bar and the two body angles for a curl: arms straight, then forehead at the bar."""
    reach = math.hypot(154, 11)
    aim = 180 - math.degrees(math.asin((bar_y - ankle_y) / reach))
    a, bar = heels(bar_y, reach, aim, ankle_y)
    top = aim + math.degrees(math.atan2(11, 154))
    return a, bar, top + 16.2, top


def curl(bar_y, ankle_y=4.0, *, down=2000, props=()):
    a, bar, low, high = curl_body(bar_y, ankle_y)
    return motion(
        plank_row(a, low, bar, hold=300, move=1000),
        plank_row(a, high, bar, hold=350, move=down),
        props=[post(bar_y), ("bar", *bar), *props],
    )


MOTIONS["curl.incline_curl"] = curl(116, down=1400)

_a, _bar, _low, _high = curl_body(80)
MOTIONS["curl.hold"] = motion(
    plank_row(_a, _high + 1.2, _bar, hold=300, move=1400),
    plank_row(_a, _high, _bar, hold=2600, move=1400),
    props=[post(80), ("bar", *_bar)],
)
MOTIONS["curl.full"] = curl(80)

_a, _bar, _low, _high = curl_body(100, 54)
MOTIONS["curl.feet_raised"] = curl(100, 54, props=[("bench", _a[0] - 10, _a[0] + 24, 0, 49)])

# Arms stay straight: the shoulder blades squeeze and the chest rises a little.
def inverted(reach, curve, **kw):
    """The straight body from the heels that puts the shoulders `reach` from the bar."""
    a, bar = (97.2, 4), (0, 80)
    low, high = 150.0, 180.0
    for _ in range(40):
        torso = (low + high) / 2
        chord = 2 * math.sqrt(25 ** 2 - curve ** 2 * 0.9)
        if math.dist(polar(a, torso, 83 + chord), bar) > reach:
            high = torso
        else:
            low = torso
    return plank_row(a, torso, bar, curve=curve, **kw)


MOTIONS["shrug.inverted"] = motion(
    inverted(57.6, 0, head=14, hold=400, move=1100),
    inverted(54.4, -4, head=-12, hold=900, move=1100),
    props=[post(80), ("bar", 0, 80)],
)


def support(reach, lean, **kw):
    hand = (0, 92)
    sh = add(hand, lean, reach)
    return pose(under(sh, 86), 86, hand, legs(272, 250), toe=290, elbow=1, **kw)


MOTIONS["shrug.support"] = motion(
    support(57.8, 90, head=0, hold=500, move=1400),
    support(54.5, 98, head=-34, hold=350, move=900),
    props=[("parallel", 0, 92)],
)

MOTIONS["shrug.hanging"] = motion(
    hang(on_bar(0, 57.8), 90, (268, 268), head=-36, hold=600, move=900),
    hang(on_bar(-7, 54.4), 95, (272, 270), head=8, curve=-3, hold=2000, move=1600),
    props=HIGH, floor=False,
)


# --- bands at a door --------------------------------------------------------------------------------

def stand(hand, **kw):
    """Split stance facing the door."""
    return pose((0, 85), 90, hand, (14, 4), foot2=(-14, 4), toe=0, toe2=0, knee=1, **kw)


DOOR = ("wall", 96)

MOTIONS["band_pull.door_row"] = motion(
    stand((53, 122), elbow=-1, hold=250, move=900),
    stand((9, 113), elbow=-1, hold=450, move=1100),
    props=[DOOR, ("band_hand", 96, 120)],
)

MOTIONS["band_pull.face_pull"] = motion(
    stand((53, 148), elbow=1, hold=250, move=900),
    stand((5, 153), elbow=1, hold=500, move=1100),
    props=[DOOR, ("band_hand", 96, 156)],
)


# Side-on to the door: only the arm on that side moves.
def side_on(hand, elbow, **kw):
    return pose((0, 87), 90, hand, (13, 4), hand2=(-23, 86), foot2=(-13, 4), elbow=elbow, elbow2=-1,
                knee=1, knee2=-1, toe=-30, toe2=210, **kw)


MOTIONS["band_pull.single_arm_row"] = motion(
    side_on((68, 123), 1, hold=250, move=900),
    side_on((19, 110), 1, hold=450, move=1100),
    props=[("wall", 92), ("band_hand", 92, 120)], view="front",
)


# --- prone floor pulls ------------------------------------------------------------------------------

def mat(top=200):
    """Outline of the mat, so a figure seen from above reads as lying, not standing."""
    return ("bench", -88, 88, -24, top)


def prone(hands, neck=(0, 130), *, elbow=-1, **kw):
    """Seen from above, head towards the top. `hands` is the right-hand target; the left mirrors it."""
    hip = (neck[0], neck[1] - 50)
    return pose(hip, 90, (hands[0], hands[1]), (9, hip[1] - 83), hand2=(-hands[0], hands[1]), foot2=(-9, hip[1] - 83),
                elbow=elbow, elbow2=-elbow, knee=1, knee2=-1, toe=-80, toe2=260, **kw)


MOTIONS["floor_pull.w_pull"] = motion(
    prone((45, 148), hold=250, move=1000),
    prone((38, 133), hold=600, move=1200),
    props=[mat()], view="front", floor=False,
)

# The lift is small; from above it shows as the arms drawing back with the shoulder blades.
MOTIONS["floor_pull.t_raise"] = motion(
    prone((69.8, 133), hold=300, move=1000),
    prone((69, 122), hold=600, move=1200),
    props=[mat()], view="front", floor=False,
)

MOTIONS["floor_pull.lat_pull"] = motion(
    prone((23, 183), hold=250, move=1100),
    prone((29, 129), hold=600, move=1200),
    props=[mat()], view="front", floor=False,
)


# From the side, so the lift shows: straight arms reaching past the head.
def y_raise(hand, **kw):
    return pose((0, 9), 0, hand, legs(180), toe=180, elbow=1, head=4, **kw)


MOTIONS["floor_pull.y_raise"] = motion(
    y_raise((104.8, 6), hold=300, move=1100),
    y_raise((103, 24), hold=700, move=1300),
)


# Forearms planted; the body slides up until the shoulders are over the elbows.
def drag(sh, **kw):
    torso = math.degrees(math.asin((sh[1] - 9) / 50))
    return pose(under(sh, torso), torso, (27, 2), legs(180), toe=180, elbow=-1, head=4, **kw)


MOTIONS["floor_pull.towel_pull"] = motion(
    drag((-23, 19), hold=300, move=1500),
    drag((-3, 29.5), hold=300, move=900),
    props=[("bench", -68, -8, 0, 2)],
)

# Palms stay put beside the head; the body slides forward past them.
MOTIONS["floor_pull.straight_arm"] = motion(
    prone((62, 148), (0, 120), elbow=-1, hold=350, move=1600),
    prone((62, 148), (0, 175), elbow=-1, hold=350, move=1000),
    props=[mat(212)], view="front", floor=False,
)
