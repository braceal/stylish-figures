"""Defaults shared with the standalone Matplotlib style file."""

from pathlib import Path
from types import MappingProxyType

import matplotlib as mpl


COLORS = MappingProxyType({
    "blue": "#0000FF",
    "red": "#FF0000",
    "orange": "#F68D28",
    "green": "#00C440",
    "gray": "#8C8C8C",
    "light_gray": "#DBDBDB",
    "black": "#000000",
    "white": "#FFFFFF",
})


def _settings(overrides):
    path = Path(__file__).parent / "styles/default.mplstyle"
    settings = dict(mpl.rc_params_from_file(path, use_default_template=False))
    if overrides:
        settings.update(overrides)
    return settings


def apply_style(overrides=None) -> None:
    """Apply defaults globally before constructing a figure."""
    mpl.rcParams.update(_settings(overrides))


def style_context(overrides=None):
    """Temporarily apply defaults; use as a context manager around plot creation."""
    return mpl.rc_context(_settings(overrides))
