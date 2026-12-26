# Exercise animations

Every step of the catalogue has an animation: a flat figure drawn by the app from a few key poses, so the app needs no
video and no network. `specs/` holds the poses, one file per group of chains; `rig.py` explains the numbers.

```bash
python3 scripts/motion/preview.py out.png push.full pull.full   # draw the key poses (needs Pillow)
python3 scripts/motion/check.py push                            # play every frame: nothing jumps or sinks
python3 scripts/motion/generate.py                              # write res/raw/exercise_motions.json
```

A new catalogue step needs an entry here, or `generate.py`, CI and `ExerciseMotionTest` fail. `rig.py` and
`data/motion/ExerciseMotion.kt` do the same sums: change them together.

What good looks like: a coach recognises the exercise at a glance. Hands and feet that stay put keep exactly the same
coordinates in every pose. Flat feet rest at y = 4, a lying hip at about 9. The figure faces right in a side view;
use the front view for sideways movements and a mat outline when it is seen from above. A slow lowering gets a long `move`.
