"""What each step is, how to do it and what goes wrong, with the pages it was checked against. One file per group of chains."""
import importlib
import pkgutil

FORM, SOURCES = {}, {}
for info in sorted(pkgutil.iter_modules(__path__), key=lambda i: i.name):
    module = importlib.import_module(f"{__name__}.{info.name}")
    twice = (FORM.keys() & module.FORM.keys()) | (SOURCES.keys() & module.SOURCES.keys())
    assert not twice, f"described twice: {twice}"
    FORM.update(module.FORM)
    SOURCES.update(module.SOURCES)
