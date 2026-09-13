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
import shutil
import subprocess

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


def _zero_rotation(value):
    tokens = [t for t in tinycss2.parse_component_value_list(value) if t.type != "whitespace"]
    if len(tokens) != 1 or getattr(tokens[0], "name", None) != "rotate":
        return False
    args = [t for t in tokens[0].arguments if t.type != "whitespace" and not (t.type == "literal" and t.value == ",")]
    return len(args) in (1, 3) and all(t.type == "number" for t in args) and args[0].value == 0


def _editable_layout(data, text_runs, text_offsets):
    """Apply opt-in text adjustments and remove only organizational wrappers."""
    root = etree.fromstring(data, etree.XMLParser(resolve_entities=False, no_network=True))
    text_runs, text_offsets = text_runs or {}, text_offsets or {}
    for gid in text_runs.keys() | text_offsets.keys():
        matches = [e for e in root.iter() if e.get("id") == gid]
        if len(matches) != 1:
            raise ValueError(f"Expected one SVG artist with gid={gid!r}")
        texts = list(matches[0].iter(SVG + "text"))
        if len(texts) != 1 or len(texts[0]):
            raise ValueError(f"Text adjustments require one plain-text artist: {gid!r}")
        text = texts[0]
        text.set("id", gid)
        if matches[0] is not text:
            matches[0].attrib.pop("id")
        text.set(XML + "space", "preserve")
        if gid in text_runs:
            runs = text_runs[gid]
            if not runs or "".join(chars for chars, _ in runs) != text.text:
                raise ValueError(f"Text runs must preserve the entire label: {gid!r}")
            text.text = None
            for chars, properties in runs:
                if set(properties) - {"font-family", "font-style", "font-weight"}:
                    raise ValueError("Text runs may change only font family, style, or weight")
                span = etree.SubElement(text, SVG + "tspan", attrib=properties)
                span.text = chars
        if gid in text_offsets:
            dx, dy = text_offsets[gid]
            if not all(math.isfinite(v) for v in (dx, dy)):
                raise ValueError("Text offsets must be finite")
            transforms = [e.get("transform", "") for e in [text, *text.iterancestors()]]
            if any(t and not _zero_rotation(t) for t in transforms):
                raise ValueError("Text offsets require unrotated text without inherited transforms")
            text.set("x", f"{float(text.get('x', '0')) + dx:.9g}")
            text.set("y", f"{float(text.get('y', '0')) + dy:.9g}")
            text.attrib.pop("transform", None)

    # Keep the Matplotlib point-sized canvas and matching viewBox. Text sizes
    # stay in px user units; converting them to pt caused a 0.75 Affinity scale.
    for text in reversed(list(root.iter())):
        if text.tag not in (SVG + "text", SVG + "tspan"):
            continue
        inherited = {}
        for ancestor in reversed([text, *text.iterancestors()]):
            inherited.update({k: v for k, v in ancestor.attrib.items() if k in FONT_PROPERTIES})
        family = inherited.get("font-family", "").strip("\"'")
        if family == "DejaVu Sans":
            bold = inherited.get("font-weight", "400") in ("700", "bold")
            italic = inherited.get("font-style", "normal") in ("italic", "oblique")
            suffix = "BoldOblique" if bold and italic else "Bold" if bold else "Oblique" if italic else ""
            face = "DejaVuSans" + ("-" + suffix if suffix else "")
            text.set("font-family", f"'{face}', 'DejaVu Sans'")
        if text.tag == SVG + "text" and _zero_rotation(text.get("transform", "")):
            text.attrib.pop("transform", None)

    references = {
        e.get("{http://www.w3.org/1999/xlink}href", e.get("href", ""))[1:]
        for e in root.iter()
        if e.get("{http://www.w3.org/1999/xlink}href", e.get("href", "")).startswith("#")
    }
    for group in reversed(list(root.iter(SVG + "g"))):
        if (set(group.attrib) <= {"id"} and group.get("id") not in references
                and not any(a.tag == SVG + "defs" for a in group.iterancestors())):
            parent = group.getparent()
            index = parent.index(group)
            parent.remove(group)
            for child in reversed(list(group)):
                parent.insert(index, child)
    return etree.tostring(root, encoding="utf-8", xml_declaration=True)


def _svg_png(data, dpi):
    """Rasterize the actual editable SVG, including its text adjustments."""
    from PIL import Image

    if not math.isfinite(dpi) or dpi <= 0:
        raise ValueError("dpi must be positive and finite")
    renderer = shutil.which("rsvg-convert")
    if renderer is None:
        raise RuntimeError("save_editable_figure requires rsvg-convert; see docs/exporting.md")
    root = etree.fromstring(data, etree.XMLParser(resolve_entities=False, no_network=True))
    width = root.get("width", "")
    if not width.endswith("pt"):
        raise ValueError("Expected a Matplotlib SVG canvas with point dimensions")
    result = subprocess.run(
        [renderer, "--background-color", "white", "--width", str(max(1, round(float(width[:-2]) / 72 * dpi)))],
        input=data, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True,
    )
    with Image.open(BytesIO(result.stdout)) as image:
        buffer = BytesIO()
        image.save(buffer, format="PNG", dpi=(dpi, dpi))
        return buffer.getvalue()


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


def save_editable_figure(
    fig, stem, *, dpi=600, bbox_inches=None, label_replacements=None,
    closed_frames=True, text_runs=None, text_offsets=None,
):
    """Save a compact editable SVG and a PNG rendered from that exact SVG.

    Text options are keyed by the Matplotlib Text artist's gid. text_runs maps
    to (text, SVG font-property dict) pairs whose concatenation must equal the
    original label. text_offsets maps to (dx, dy) in SVG user units (points on
    this canvas); positive dy moves down without moving the artist's box.
    The input figure is unchanged. Requires the external rsvg-convert program.
    No outlined fallback is created. See docs/exporting.md for a worked example.
    """
    stem = Path(stem)
    if stem.suffix:
        raise ValueError("Use a suffix-free output stem, e.g. 'figures/comparison'")
    with _prepared_figure(fig, label_replacements, closed_frames) as working:
        svg = _normalize_svg(_render(working, format="svg", dpi=dpi, bbox_inches=bbox_inches))
        svg = _editable_layout(svg, text_runs, text_offsets)
        png = _svg_png(svg, dpi)
    return {
        "png": _write(stem.with_suffix(".png"), png),
        "editable_svg": _write(stem.with_name(stem.name + "_editable.svg"), svg),
    }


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
