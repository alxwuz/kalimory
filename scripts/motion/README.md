# Exercise animations

Every step of the catalogue has an animation: a figure posed and drawn by the app from a few key poses, so the app needs
no video and no network. `specs/` holds the poses, one file per group of chains; the docstrings in `rig.py` explain them.
What each step should look like is written in `scripts/catalogue/form/`: text and picture must agree.

```bash
python3 scripts/motion/preview.py out.png push.full pull      # draw the key poses as the app does (needs Pillow)
python3 scripts/motion/preview.py out.png push.full --frames 12   # or moments through one repetition
python3 scripts/motion/check.py push                          # play every frame: nothing jumps or sinks
python3 scripts/motion/generate.py                            # write res/raw/exercise_motions.json
python3 scripts/motion/check.py --slides                      # hands and feet that slide along the floor, in every exercise
```

A new catalogue step needs an entry here, or `generate.py`, CI and `ExerciseMotionTest` fail. The app does the same sums:
change `rig.py` with `data/motion/ExerciseMotion.kt`, and `draw.py` with `ui/components/motion/FigureDrawing.kt`.

What good looks like: a coach recognises the exercise at a glance and finds nothing to correct. Hands and feet that stay
put keep exactly the same coordinates in every pose. Flat feet rest at y = 4, a lying hip at about 9. In a side view the
figure faces right; use the front view for sideways movements. Choose `yaw` so the working muscles and bent joints show.
In-between poses with `hold=0` are passed through without stopping. A slow lowering gets a long `move`.
