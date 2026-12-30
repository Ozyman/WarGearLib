"""Every module in the package imports cleanly."""

import importlib
import pkgutil

import pytest

import wargearlib

MODULES = sorted(m.name for m in pkgutil.walk_packages(wargearlib.__path__, "wargearlib."))

# The image tools need the optional "imaging" extra (pip install -e ".[imaging]").
IMAGING_REQUIREMENTS = {
    "wargearlib.imaging.image_processing": ["cv2", "numpy"],
    "wargearlib.imaging.find_neighbors": ["cv2", "numpy", "scipy"],
    "wargearlib.imaging.remove_borders_and_recolor": ["numpy", "matplotlib", "skimage"],
}

KNOWN_IMPORT_FAILURES = {
    "wargearlib.imaging.find_neighbors": "#10/#13: runs code with a hard-coded C:\\Users path at import time",
}


def test_found_all_modules():
    assert "wargearlib.general" in MODULES
    assert len([m for m in MODULES if m.startswith("wargearlib.maps.")]) == 8
    assert len([m for m in MODULES if m.startswith("wargearlib.imaging.")]) == 3


@pytest.mark.parametrize("module", MODULES)
def test_module_imports(module, request):
    for requirement in IMAGING_REQUIREMENTS.get(module, []):
        pytest.importorskip(requirement)
    if module in KNOWN_IMPORT_FAILURES:
        request.applymarker(pytest.mark.xfail(reason=KNOWN_IMPORT_FAILURES[module], raises=FileNotFoundError))
    importlib.import_module(module)
