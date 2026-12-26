"""Worked examples; not steps of the app."""
from rig import angles, motion, pose

MOTIONS = {
    # Hands and toes planted, elbows pointing back toward the feet, a straight line from head to heels.
    "example.pushup": motion(
        pose((-4, 41), 17, (47, 2), (-80, 9), elbow=-1, toe=-60, hold=250),
        pose((-3, 18), 4, (47, 2), (-80, 9), elbow=-1, knee=-1, toe=-60, hold=200),
    ),
    # Kneeling: the thigh runs down to a knee on the floor, the shin lies back along it.
    "example.knee_pushup": motion(
        pose((-6, 32), 24, (42, 2), angles(225, 175), elbow=-1, hold=250),
        pose((-2, 17), 6, (48, 2), angles(198, 168), elbow=-1, hold=200),
    ),
    "example.squat": motion(
        pose((0, 86), 88, (50, 128), (-2, 4), toe=0, knee=1, elbow=-1, hold=300),
        pose((-26, 36), 52, (54, 82), (-2, 4), toe=0, knee=1, elbow=-1, hold=250),
    ),
    "example.pullup": motion(
        pose((0, 92), 90, (0, 196), angles(262, 235), elbow=-1, hold=250),
        pose((-6, 138), 80, (0, 196), angles(262, 235), elbow=-1, hold=250),
        props=[("bar", 0, 200)], floor=False,
    ),
    # Facing us: hand and foot are the ones on the right of the picture, hand2 and foot2 mirror them.
    "example.jack": motion(
        pose((0, 88), 90, (28, 84), (12, 8), hand2=(-28, 84), foot2=(-12, 8), elbow=1, elbow2=-1, knee=1, knee2=-1, toe=-50, toe2=230),
        pose((0, 80), 90, (48, 180), (34, 6), hand2=(-48, 180), foot2=(-34, 6), elbow=1, elbow2=-1, knee=1, knee2=-1, toe=-30, toe2=210),
        view="front",
    ),
    "example.bridge": motion(
        pose((0, 10), 180, (-50, 30), (40, 5), elbow=1, knee=1, toe=0, hold=200),
        pose((0, 58), 180, (-50, 3), (38, 5), elbow=1, knee=1, toe=0, curve=-14, head=-50, hold=600),
    ),
}
