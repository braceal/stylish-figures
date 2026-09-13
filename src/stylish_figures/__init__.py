"""Scientific plotting defaults and Affinity-oriented SVG exports."""

from .export import save_editable_figure, save_editable_svg, save_figure, save_outlined_svg
from .fonts import copy_fonts
from .style import COLORS, apply_style, style_context

__all__ = [
    "COLORS", "apply_style", "style_context", "save_figure",
    "save_editable_figure", "save_editable_svg", "save_outlined_svg", "copy_fonts",
]
