"""SVG compatibility workarounds verified in a scientific plotting workflow.

Editable exports support ordinary text and inline, single-baseline math symbols.
They intentionally reject complex math instead of silently damaging notation.
"""

from __future__ import annotations

from contextlib import contextmanager
from copy import deepcopy
from io import BytesIO
from itertools import groupby
import math
from pathlib import Path

from lxml import etree
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from matplotlib.patheffects import Normal
from matplotlib.text import Text
from matplotlib.ticker import FixedLocator
import tinycss2


SVG = "{http://www.w3.org/2000/svg}"
XML = "{http://www.w3.org/XML/1998/namespace}"
FONT_PROPERTIES = {
    "font-family", "font-size", "font-weight", "font-style", "font-variant", "font-stretch",
}


def _replace_labels(fig, replacements):
    if not replacements:
        return
    for ax in fig.axes:
        for axis in (ax.xaxis, ax.yaxis):
            for minor in (False, True):
                labels = [label.get_text() for label in axis.get_ticklabels(minor=minor)]
                if not any(label in replacements for label in labels):
                    continue
                locator = axis.get_minor_locator() if minor else axis.get_major_locator()
                if not isinstance(locator, FixedLocator):
                    raise ValueError("Replacing categorical tick labels requires fixed locations")
                # set_xticklabels may use a FuncFormatter, not a FixedFormatter.
                axis.set_ticklabels(
                    [replacements.get(label, label) for label in labels], minor=minor
                )
    for label in fig.findobj(Text):
        if label.get_text() in replacements:
            label.set_text(replacements[label.get_text()])
            label.set_parse_math(False)


def _close_frames(fig):
    for index, ax in enumerate(fig.axes, start=1):
        if not ax.axison or not ax.get_frame_on():
            continue
        spines = list(ax.spines.values())
        reference = spines[0]
        standard = (
            ax.name == "rectilinear"
            and set(ax.spines) == {"left", "right", "top", "bottom"}
            and all(s.get_visible() and s.get_bounds() is None for s in spines)
            and all(s.get_position() == ("outward", 0) for s in spines)
            and all(s.get_linestyle() in ("-", "solid") for s in spines)
            and all(s.get_linewidth() == reference.get_linewidth() for s in spines)
            and all(s.get_edgecolor() == reference.get_edgecolor() for s in spines)
        )
        if not standard:
            raise ValueError(
                "Closed frames require complete, uniform rectangular spines. "
                "Use closed_frames=False to preserve custom axes or colorbars."
            )
        for spine in spines:
            spine.set_visible(False)
        ax.add_patch(Rectangle(
            (0, 0), 1, 1, transform=ax.transAxes, fill=False,
            edgecolor=reference.get_edgecolor(), linewidth=reference.get_linewidth(),
            joinstyle="miter", clip_on=False, zorder=reference.get_zorder(),
            gid=f"stylish_frame_{index}",
        ))


@contextmanager
def _prepared_figure(fig, label_replacements, closed_frames):
    # Work on a copy so repeated exports cannot change the caller's figure.
    with mpl.rc_context({"interactive": False}):
        working = deepcopy(fig)
    try:
        _replace_labels(working, label_replacements)
        if closed_frames:
            _close_frames(working)
        yield working
    finally:
        plt.close(working)


def _font_shorthand(tokens):
    tokens = [t for t in tokens if t.type != "whitespace"]
    size_i = next((i for i, t in enumerate(tokens) if t.type == "dimension"), None)
    if size_i is None or size_i + 1 == len(tokens):
        raise ValueError("Unsupported SVG font shorthand")
    properties = {
        "font-style": "normal", "font-variant": "normal", "font-weight": "400",
        "font-size": tinycss2.serialize([tokens[size_i]]),
        "font-family": tinycss2.serialize(tokens[size_i + 1:]),
    }
    for token in tokens[:size_i]:
        value = tinycss2.serialize([token])
        if token.type == "number" or value in ("bold", "bolder", "lighter"):
            properties["font-weight"] = value
        elif value in ("italic", "oblique"):
            properties["font-style"] = value
        elif value == "small-caps":
            properties["font-variant"] = value
        elif value != "normal":
            raise ValueError(f"Unsupported SVG font shorthand token: {value}")
    return properties


def _single_family(value):
    first = []
    for token in tinycss2.parse_component_value_list(value):
        if token.type == "literal" and token.value == ",":
            break
        first.append(token)
    return tinycss2.serialize(first).strip()


def _normalize_styles(root):
    for element in root.iter():
        if "style" in element.attrib:
            declarations = tinycss2.parse_declaration_list(
                element.get("style"), skip_whitespace=True, skip_comments=True
            )
            retained = []
            for declaration in declarations:
                if declaration.type != "declaration":
                    raise ValueError("Unexpected SVG CSS declaration")
                name = declaration.lower_name
                if name == "font":
                    element.attrib.update(_font_shorthand(declaration.value))
                elif name in FONT_PROPERTIES:
                    element.set(name, tinycss2.serialize(declaration.value).strip())
                else:
                    retained.append(declaration)
            if retained:
                element.set("style", tinycss2.serialize(retained))
            else:
                element.attrib.pop("style")
        if "font-family" in element.attrib:
            element.set("font-family", _single_family(element.get("font-family")))
        if element.tag == SVG + "use" and {"x", "y"}.intersection(element.attrib):
            x, y = element.attrib.pop("x", "0"), element.attrib.pop("y", "0")
            element.set("transform", f"{element.get('transform', '')} translate({x} {y})".strip())


def _flow_inline_math(root):
    for text in root.iter(SVG + "text"):
        if not len(text):
            continue
        inherited = {
            "font-style": "normal", "font-variant": "normal",
            "font-weight": "400", "font-stretch": "normal",
        }
        inherited.update({k: v for k, v in text.attrib.items() if k in FONT_PROPERTIES})
        glyphs = []
        for span in text:
            if span.tag != SVG + "tspan" or len(span):
                raise ValueError("Unsupported nested SVG text layout")
            chars = span.text or ""
            xs, ys = span.get("x", "").split(), span.get("y", "").split()
            if len(ys) == 1:
                ys *= len(chars)
            if len(xs) != len(chars) or len(ys) != len(chars):
                raise ValueError("Unsupported mathtext coordinate layout")
            properties = dict(inherited)
            properties.update({k: v for k, v in span.attrib.items() if k not in ("x", "y")})
            style = tuple(sorted(properties.items()))
            glyphs.extend((float(x), x, float(y), style, char) for x, y, char in zip(xs, ys, chars))
        if not glyphs:
            continue
        baseline = glyphs[0][2]
        if any(not math.isclose(g[2], baseline, abs_tol=1e-6) for g in glyphs):
            raise ValueError(
                "Editable SVG does not support raised/lowered math spans. "
                "Use literal Unicode/plain labels, label_replacements, or save_outlined_svg()."
            )
        # Mathtext groups by font, so reconstruct reading order before flowing text.
        glyphs.sort(key=lambda glyph: glyph[0])
        text[:] = []
        text.text = None
        text.set(XML + "space", "preserve")
        # Coalesce equivalent runs even when newer renderers emit one span per glyph.
        for style, run in groupby(glyphs, key=lambda glyph: glyph[3]):
            run = list(run)
            properties = dict(style)
            chars = "".join(g[4] for g in run).replace("\u00a0", " ")
            if text.text is None:
                text.attrib.update(properties)
                text.set("x", run[0][1])
                text.set("y", f"{baseline:g}")
                text.text = chars
            else:
                span = etree.SubElement(text, SVG + "tspan", attrib=properties)
                span.text = chars


def _normalize_svg(data):
    root = etree.fromstring(data, etree.XMLParser(resolve_entities=False, no_network=True))
    _normalize_styles(root)
    _flow_inline_math(root)
    return etree.tostring(root, encoding="utf-8", xml_declaration=True)


def _render(fig, *, format, dpi, bbox_inches, outlined=False):
    if format == "svg":
        for label in fig.findobj(Text):
            if label.get_usetex():
                raise ValueError("External TeX rendering is not supported by this SVG exporter")
            if outlined:
                # Complete-label paths, not individually transformed glyph references.
                label.set_path_effects([Normal()])
            elif label.get_path_effects():
                raise ValueError("Editable text cannot use path effects; use save_outlined_svg()")
    buffer = BytesIO()
    with mpl.rc_context({
        "svg.fonttype": "path" if outlined else "none",
        "svg.hashsalt": "stylish-figures", "savefig.bbox": None,
    }):
        metadata = {"Date": None, "Creator": "stylish-figures"} if format == "svg" else None
        fig.savefig(buffer, format=format, dpi=dpi, bbox_inches=bbox_inches, metadata=metadata)
    return buffer.getvalue()


def _write(path, data):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)
    return path


def save_editable_svg(fig, path, *, dpi=600, bbox_inches="tight", label_replacements=None, closed_frames=True):
    """Save live text with explicit fonts, inline symbols, and closed panel frames.

    Native Affinity import still depends on installed fonts and editor version.
    label_replacements maps complete old labels to literal replacement strings.
    The caller's figure is not modified. See docs/exporting.md for limitations.
    """
    with _prepared_figure(fig, label_replacements, closed_frames) as working:
        data = _normalize_svg(_render(working, format="svg", dpi=dpi, bbox_inches=bbox_inches))
    return _write(path, data)


def save_outlined_svg(fig, path, *, dpi=600, bbox_inches="tight", label_replacements=None, closed_frames=True):
    """Save complete labels as vector paths; font and wording are no longer editable."""
    with _prepared_figure(fig, label_replacements, closed_frames) as working:
        data = _render(working, format="svg", dpi=dpi, bbox_inches=bbox_inches, outlined=True)
    return _write(path, data)


def save_figure(fig, stem, *, dpi=600, bbox_inches="tight", label_replacements=None, closed_frames=True):
    """Write a PNG reference, editable SVG, and outlined SVG from the same figure.

    Use a suffix-free stem. All three render before any output file is replaced.
    Returns a dictionary of output paths. Does not close or mutate the input.
    """
    stem = Path(stem)
    if stem.suffix:
        raise ValueError("Use a suffix-free output stem, e.g. 'figures/comparison'")
    with _prepared_figure(fig, label_replacements, closed_frames) as working:
        png = _render(working, format="png", dpi=dpi, bbox_inches=bbox_inches)
        svg = _normalize_svg(_render(working, format="svg", dpi=dpi, bbox_inches=bbox_inches))
        outlined = _render(working, format="svg", dpi=dpi, bbox_inches=bbox_inches, outlined=True)
    return {
        "png": _write(stem.with_suffix(".png"), png),
        "editable_svg": _write(stem.with_name(stem.name + "_editable.svg"), svg),
        "outlined_svg": _write(stem.with_name(stem.name + "_outlined.svg"), outlined),
    }
