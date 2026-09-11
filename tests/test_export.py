from pathlib import Path
import shutil
import subprocess

from lxml import etree
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.patheffects import Normal
import numpy as np
from PIL import Image
import pytest

from stylish_figures import save_editable_svg, save_figure, save_outlined_svg, style_context
from stylish_figures.export import _normalize_svg


NS = {"s": "http://www.w3.org/2000/svg"}
REPLACEMENTS = {r"sample$^*$": "sample*", r"sample$^*$a": "sample*a"}


@pytest.fixture
def chart():
    with style_context():
        fig, ax = plt.subplots(figsize=(4.35, 3.0))
        ax.bar([0, 1, 2], [1.2, 1.6, 1.4], color="blue", edgecolor="black")
        ax.set_xticks([0, 1, 2], ["sample", r"sample$^*$", r"sample$^*$a"])
        ax.set_ylabel(r"distance ($\AA$)")
        yield fig, ax
        plt.close(fig)


def labels(root):
    return ["".join(e.itertext()) for e in root.findall(".//s:text", NS)]


def test_bundle_has_live_bold_labels_and_preserves_original(chart, tmp_path):
    fig, ax = chart
    original_labels = [t.get_text() for t in ax.get_xticklabels()]
    original_data = [(p.get_x(), p.get_height(), p.get_width()) for p in ax.patches]
    figures = plt.get_fignums()
    paths = save_figure(fig, tmp_path / "comparison", label_replacements=REPLACEMENTS)
    root = etree.parse(str(paths["editable_svg"]))
    assert {"sample", "sample*", "sample*a", "distance (\u00c5)"} <= set(labels(root))
    assert not any("$" in text or "^" in text for text in labels(root))
    for element in root.findall(".//s:text", NS) + root.findall(".//s:tspan", NS):
        if element.text:
            assert element.get("font-family") == '"DejaVu Sans"'
            assert element.get("font-weight") in ("700", "bold")
        if element.text in ("sample", "sample*", "sample*a"):
            assert len(element) == 0
    assert not root.findall(".//s:tspan[@x]", NS)
    assert not root.findall(".//s:tspan[@dy]", NS)
    assert not root.findall(".//s:use[@x]", NS)
    frame = root.find('.//s:g[@id="stylish_frame_1"]/s:path', NS)
    assert frame.get("d").strip().lower().endswith("z")
    assert all(s.get_visible() for s in ax.spines.values())
    assert [t.get_text() for t in ax.get_xticklabels()] == original_labels
    assert [(p.get_x(), p.get_height(), p.get_width()) for p in ax.patches] == original_data
    assert not ax.yaxis.label.get_path_effects()
    assert plt.get_fignums() == figures
    with Image.open(paths["png"]) as image:
        assert image.width > 1000 and image.height > 1000


def test_outlined_export_has_direct_paths_not_glyph_references(chart, tmp_path):
    fig, _ = chart
    output = save_outlined_svg(fig, tmp_path / "outlined.svg", label_replacements=REPLACEMENTS)
    root = etree.parse(str(output))
    assert not root.findall(".//s:text", NS)
    text_groups = [e for e in root.findall(".//s:g", NS) if e.get("id", "").startswith("text_")]
    assert text_groups
    assert all(e.findall(".//s:path", NS) for e in text_groups)
    assert not any(e.findall(".//s:use", NS) for e in text_groups)


def test_repeated_exports_are_identical(chart, tmp_path):
    fig, _ = chart
    a = save_editable_svg(fig, tmp_path / "a.svg", label_replacements=REPLACEMENTS)
    b = save_editable_svg(fig, tmp_path / "b.svg", label_replacements=REPLACEMENTS)
    assert a.read_bytes() == b.read_bytes()


@pytest.mark.parametrize("notation", [r"$x^2$", r"$x_2$", r"$\frac{x}{y}$"])
def test_complex_math_fails_without_overwriting_or_mutating(chart, tmp_path, notation):
    fig, ax = chart
    ax.set_title(notation)
    existing = tmp_path / "figure_editable.svg"
    existing.write_bytes(b"previous output")
    figures = plt.get_fignums()
    with pytest.raises(ValueError, match="raised/lowered"):
        save_figure(fig, tmp_path / "figure", label_replacements=REPLACEMENTS)
    assert existing.read_bytes() == b"previous output"
    assert not (tmp_path / "figure.png").exists()
    assert ax.get_title() == notation
    assert all(s.get_visible() for s in ax.spines.values())
    assert plt.get_fignums() == figures
    assert save_outlined_svg(fig, tmp_path / "fallback.svg").exists()


def test_inline_greek_symbols_and_spaces(chart, tmp_path):
    fig, ax = chart
    ax.set_ylabel(r"relative $\Delta G$ (kcal/mol)")
    ax.set_title(r"$\omega$model")
    root = etree.parse(str(save_editable_svg(fig, tmp_path / "greek.svg", label_replacements=REPLACEMENTS)))
    assert "relative \u0394G (kcal/mol)" in labels(root)
    assert "\u03c9model" in labels(root)
    assert not root.findall(".//s:tspan[@dy]", NS)
    model = next(e for e in root.findall(".//s:text", NS) if "".join(e.itertext()) == "\u03c9model")
    assert model.get("font-style") == "oblique"
    assert len(model) == 1
    assert model[0].text == "model"
    assert model[0].get("font-style") == "normal"


def test_per_glyph_longhand_runs_merge_without_inheriting_italic():
    source = b'''<svg xmlns="http://www.w3.org/2000/svg"><text>
      <tspan x="0" y="0" style="font-style: oblique; font-weight: 700; font-size: 10px; font-family: 'DejaVu Sans'">x</tspan>
      <tspan x="6" y="0" style="font-weight: 700; font-size: 10px; font-family: 'DejaVu Sans'"> </tspan>
      <tspan x="9" y="0" style="font-weight: 700; font-size: 10px; font-family: 'DejaVu Sans'">u</tspan>
      <tspan x="15" y="0" style="font-weight: 700; font-size: 10px; font-family: 'DejaVu Sans'">n</tspan>
      <tspan x="21" y="0" style="font-weight: 700; font-size: 10px; font-family: 'DejaVu Sans'">i</tspan>
      <tspan x="24" y="0" style="font-weight: 700; font-size: 10px; font-family: 'DejaVu Sans'">t</tspan>
    </text></svg>'''
    text = etree.fromstring(_normalize_svg(source)).find("s:text", NS)
    assert text.text == "x"
    assert text.get("font-style") == "oblique"
    assert len(text) == 1
    assert text[0].text == " unit"
    assert text[0].get("font-style") == "normal"
    assert text[0].get("font-weight") == "700"


@pytest.mark.parametrize("style", [
    "font: 700 10px 'DejaVu Sans', 'Arial', sans-serif; text-anchor: middle",
    "font-size: 10px; font-weight: 700; font-family: 'DejaVu Sans', 'Arial'; text-anchor: middle",
])
def test_legacy_and_new_font_serialization(style):
    source = f'''<svg xmlns="http://www.w3.org/2000/svg"><text x="5" y="10" style="{style}">label</text></svg>'''
    root = etree.fromstring(_normalize_svg(source.encode()))
    text = root.find("s:text", NS)
    assert text.get("font-family") == '"DejaVu Sans"'
    assert text.get("font-size") == "10px"
    assert text.get("font-weight") == "700"
    assert "text-anchor" in text.get("style")
    assert "font:" not in text.get("style")


def test_marker_offsets_are_translations():
    source = b'''<svg xmlns="http://www.w3.org/2000/svg"><use x="4" y="5" transform="scale(2)"/></svg>'''
    element = etree.fromstring(_normalize_svg(source)).find("s:use", NS)
    assert element.get("transform") == "scale(2) translate(4 5)"
    assert "x" not in element.attrib and "y" not in element.attrib


def test_custom_frames_need_explicit_opt_out(chart, tmp_path):
    fig, ax = chart
    ax.spines["top"].set_visible(False)
    with pytest.raises(ValueError, match="closed_frames=False"):
        save_editable_svg(fig, tmp_path / "no.svg", label_replacements=REPLACEMENTS)
    output = save_editable_svg(fig, tmp_path / "yes.svg", closed_frames=False, label_replacements=REPLACEMENTS)
    root = etree.parse(str(output))
    assert root.find('.//s:g[@id="stylish_frame_1"]', NS) is None
    assert not ax.spines["top"].get_visible()


def test_fixed_canvas_ignores_global_tight_bbox(chart, tmp_path):
    fig, _ = chart
    with mpl.rc_context({"savefig.bbox": "tight"}):
        output = save_editable_svg(fig, tmp_path / "fixed.svg", bbox_inches=None, label_replacements=REPLACEMENTS)
    root = etree.parse(str(output)).getroot()
    assert np.allclose([float(v) for v in root.get("viewBox").split()][2:], fig.get_size_inches() * 72)


def test_existing_path_effects_are_not_silently_outlined(chart, tmp_path):
    fig, ax = chart
    ax.yaxis.label.set_path_effects([Normal()])
    with pytest.raises(ValueError, match="path effects"):
        save_editable_svg(fig, tmp_path / "not-editable.svg", label_replacements=REPLACEMENTS)
    assert len(ax.yaxis.label.get_path_effects()) == 1


@pytest.mark.skipif(shutil.which("rsvg-convert") is None, reason="rsvg-convert not installed")
def test_independent_render_is_nonblank(chart, tmp_path):
    fig, _ = chart
    svg = save_editable_svg(fig, tmp_path / "input.svg", label_replacements=REPLACEMENTS)
    output = tmp_path / "rendered.png"
    subprocess.run(["rsvg-convert", "-w", "1000", "-o", str(output), str(svg)], check=True)
    with Image.open(output) as image:
        pixels = np.asarray(image.convert("RGB"))
    blue = (pixels[:, :, 2] > 200) & (pixels[:, :, 0] < 40) & (pixels[:, :, 1] < 40)
    assert blue.mean() > 0.05
    assert pixels.min() == 0


def test_bundle_rejects_filename_suffix(chart, tmp_path):
    with pytest.raises(ValueError, match="suffix-free"):
        save_figure(chart[0], tmp_path / "file.png")
