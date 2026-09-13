"""The approved compact layout and Affinity round-trip regression cases."""

from io import BytesIO
from pathlib import Path
import runpy
import shutil
import subprocess

from lxml import etree
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image
import pytest

from stylish_figures import COLORS, save_editable_figure, style_context
from stylish_figures.export import _editable_layout


NS = {"s": "http://www.w3.org/2000/svg"}
RUNS = {"correlation": [("r", {"font-style": "italic"}), (" = 0.987", {"font-style": "normal"})]}
HAS_RENDERER = shutil.which("rsvg-convert") is not None


@pytest.fixture
def chart():
    with style_context():
        fig, ax = plt.subplots(figsize=(537 / 72, 225 / 72))
        ax.scatter([2, 3], [2.1, 2.9], color=COLORS["blue"], edgecolors="none", linewidths=0, clip_on=False)
        ax.annotate("set A*", (0.15, 0.87), xycoords="axes fraction", ha="center", va="center",
                    fontsize=10, gid="panel", bbox={"boxstyle": "square,pad=0.3", "facecolor": "none"})
        ax.annotate("r = 0.987", (0.93, 0.084), xycoords="axes fraction", ha="right", fontsize=9, gid="correlation")
        ax.set_xlabel("reference distance (\u00c5)", fontsize=9)
        yield fig, ax
        plt.close(fig)


@pytest.mark.skipif(not HAS_RENDERER, reason="rsvg-convert not installed")
def test_one_grid_live_faces_flowing_label_and_optical_offset(chart, tmp_path):
    fig, ax = chart
    baseline = save_editable_figure(fig, tmp_path / "before")
    original = etree.parse(str(baseline["editable_svg"]))
    before_y = next(float(t.get("y")) for t in original.findall(".//s:text", NS) if t.text == "set A*")
    artists = [(t.get_text(), t.get_position(), t.get_gid()) for t in ax.texts]
    paths = save_editable_figure(fig, tmp_path / "after", text_runs=RUNS, text_offsets={"panel": (0, 1)})
    root = etree.parse(str(paths["editable_svg"])).getroot()
    assert root.get("viewBox") == "0 0 537 225"
    assert (root.get("width"), root.get("height")) == ("537pt", "225pt")
    assert not root.findall(".//s:g", NS)
    texts = root.findall("s:text", NS)
    assert all(t.get("font-size") in ("9px", "10px") for t in texts)
    assert all("DejaVuSans-Bold" in t.get("font-family") for t in texts)
    panel = root.find('s:text[@id="panel"]', NS)
    assert float(panel.get("y")) == pytest.approx(before_y + 1, abs=1e-6)
    assert "text-anchor: middle" in panel.get("style")
    stat = root.find('s:text[@id="correlation"]', NS)
    assert "".join(stat.itertext()) == "r = 0.987"
    assert "text-anchor: end" in stat.get("style")
    assert stat.get("{http://www.w3.org/XML/1998/namespace}space") == "preserve"
    assert stat[0].get("font-style") == "italic"
    assert "DejaVuSans-BoldOblique" in stat[0].get("font-family")
    assert stat[1].get("font-style") == "normal"
    assert "DejaVuSans-Bold'," in stat[1].get("font-family")
    assert not any(k in s.attrib for s in stat for k in ("x", "y", "dx", "dy", "textLength"))
    assert [etree.tostring(p) for p in root.findall(".//s:path", NS)] == [
        etree.tostring(p) for p in original.findall(".//s:path", NS)
    ]
    assert [(t.get_text(), t.get_position(), t.get_gid()) for t in ax.texts] == artists
    assert all(s.get_visible() for s in ax.spines.values())
    assert set(paths) == {"png", "editable_svg"}
    assert not (tmp_path / "after_outlined.svg").exists()
    again = save_editable_figure(fig, tmp_path / "again", text_runs=RUNS, text_offsets={"panel": (0, 1)})
    assert again["editable_svg"].read_bytes() == paths["editable_svg"].read_bytes()


@pytest.mark.skipif(not HAS_RENDERER, reason="rsvg-convert not installed")
def test_png_is_the_adjusted_svg_at_600_dpi(chart, tmp_path):
    paths = save_editable_figure(chart[0], tmp_path / "figure", text_runs=RUNS, text_offsets={"panel": (0, 1)})
    rendered = subprocess.run(
        ["rsvg-convert", "--background-color", "white", "--width", "4475", str(paths["editable_svg"])],
        stdout=subprocess.PIPE, check=True,
    ).stdout
    with Image.open(paths["png"]) as png, Image.open(BytesIO(rendered)) as svg_png:
        assert png.size == (4475, 1875)
        assert png.info["dpi"][0] == pytest.approx(600, abs=0.01)
        np.testing.assert_array_equal(np.asarray(png), np.asarray(svg_png))


@pytest.mark.parametrize("kwargs,match", [
    ({"text_runs": {"missing": [("r", {})]}}, "Expected one SVG artist"),
    ({"text_runs": {"correlation": [("r = 0.999", {})]}}, "preserve the entire label"),
    ({"text_runs": {"correlation": [("r = 0.987", {"x": "1"})]}}, "only font"),
    ({"text_offsets": {"panel": (0, float("nan"))}}, "finite"),
])
def test_bad_text_adjustments_do_not_overwrite_outputs(chart, tmp_path, kwargs, match):
    svg, png = tmp_path / "figure_editable.svg", tmp_path / "figure.png"
    svg.write_bytes(b"previous SVG")
    png.write_bytes(b"previous PNG")
    with pytest.raises(ValueError, match=match):
        save_editable_figure(chart[0], tmp_path / "figure", **kwargs)
    assert svg.read_bytes() == b"previous SVG"
    assert png.read_bytes() == b"previous PNG"


def test_renderer_is_required_without_partial_outputs(chart, tmp_path, monkeypatch):
    monkeypatch.setattr("stylish_figures.export.shutil.which", lambda _: None)
    with pytest.raises(RuntimeError, match="requires rsvg-convert"):
        save_editable_figure(chart[0], tmp_path / "figure")
    assert not list(tmp_path.iterdir())


def test_semantic_groups_clipping_and_custom_fonts_survive():
    data = b'''<svg xmlns="http://www.w3.org/2000/svg">
      <defs><g id="symbol"><path d="M 0 0 L 1 1"/></g></defs>
      <g id="wrapper"><g transform="translate(2 3)"><text font-family="Other Font">label</text></g></g>
      <g clip-path="url(#clip)"><path d="M 0 0 L 2 2"/></g>
      <g id="reused"><path d="M 0 0 L 3 3"/></g><use href="#reused"/>
    </svg>'''
    root = etree.fromstring(_editable_layout(data, None, None))
    assert root.find('.//s:g[@id="wrapper"]', NS) is None
    assert root.find('.//s:g[@id="symbol"]', NS) is not None
    assert root.find('.//s:g[@id="reused"]', NS) is not None
    assert root.find('.//s:g[@transform="translate(2 3)"]', NS) is not None
    assert root.find('.//s:g[@clip-path]', NS) is not None
    assert root.find('.//s:text', NS).get("font-family") == "Other Font"


def test_synthetic_parity_uses_approved_visual_conventions(tmp_path):
    gallery = runpy.run_path(str(Path(__file__).resolve().parents[1] / "examples/gallery.py"))
    def inspect(fig, stem, **kwargs):
        fig.canvas.draw()
        assert sum(len(a.get_offsets()) for ax in fig.axes for a in ax.collections) == 96
        for index, ax in enumerate(fig.axes):
            assert not ax.get_title()
            assert not any(g.get_visible() for g in ax.get_xgridlines() + ax.get_ygridlines())
            np.testing.assert_array_equal(ax.get_xticks(), ax.get_yticks())
            assert ax.get_xlim() == ax.get_ylim()
            assert ax.get_aspect() == 1
            for artist in ax.collections:
                assert artist.get_alpha() == 1
                assert len(artist.get_edgecolors()) == 0
                assert np.all(artist.get_linewidths() == 0)
            assert ax.collections[0].get_zorder() == 3
            assert ax.xaxis.label.get_ha() == "center"
            assert ax.xaxis.label.get_fontsize() == 9
            assert ax.texts[0].get_fontsize() == 10
            assert kwargs["text_offsets"][f"panel_{index}"] == (0, 1)
            pairs = np.concatenate([a.get_offsets() for a in ax.collections])
            r = np.corrcoef(pairs.T)[0, 1]
            assert ax.texts[1].get_text() == f"r = {r:.3f}"
        assert [t.get_text() for t in fig.legends[0].get_texts()] == ["metric 1", "metric 3", "metric 2", "metric 4"]
    gallery["parity"].__globals__["save_editable_figure"] = inspect
    with style_context():
        gallery["parity"](tmp_path)
