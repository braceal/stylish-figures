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


def ordered_colors(n, *, cmap="Blues", lightest=0.35, darkest=1.0):
    """Return ``n`` hex colors for a series with an inherent order.

    Model size, concentration, temperature, dose, time: categories that
    sit on a scale, not beside each other. One hue ordered by lightness
    reads as that scale; four saturated hues do not, and they invite the
    reader to look for a meaning in blue-versus-red that is not there.

    Colors are sampled evenly from ``cmap`` between ``lightest`` and
    ``darkest`` and returned lightest first, so index 0 is the smallest
    or earliest category. Beyond five series the steps grow too fine to
    tell apart; split the figure or label the lines directly instead.
    """
    if n < 1:
        raise ValueError("Need at least one color")
    sampler = mpl.colormaps[cmap]
    if n == 1:
        return (mpl.colors.to_hex(sampler(darkest)),)
    stops = [lightest + (darkest - lightest) * i / (n - 1) for i in range(n)]
    return tuple(mpl.colors.to_hex(sampler(stop)) for stop in stops)
