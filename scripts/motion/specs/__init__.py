"""One module per group of chains, each with a dict MOTIONS from step id to rig.motion(...)."""
import importlib
import pkgutil


def load():
    found = {}
    for info in pkgutil.iter_modules(__path__):
        for step, motion in importlib.import_module(f"{__name__}.{info.name}").MOTIONS.items():
            assert step not in found, f"{step} is described twice"
            found[step] = motion
    return found
