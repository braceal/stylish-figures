import re

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image
import pytest

from stylish_figures import save_figure, style_context


@pytest.fixture
def chart():
    with style_context():
        fig, ax = plt.subplots(figsize=(4.35, 3.0))
        ax.bar([0, 1, 2], [1.2, 1.6, 1.4], color="blue", edgecolor="black")
        ax.set_xticks([0, 1, 2], ["sample", "sample*", "sample*a"])
        ax.set_ylabel(r"distance ($\AA$)")
        yield fig, ax
        plt.close(fig)


def media_box(pdf):
    match = re.search(rb"/MediaBox\s*\[\s*0\s+0\s+([\d.]+)\s+([\d.]+)\s*\]", pdf)
    return float(match.group(1)), float(match.group(2))


def test_writes_png_and_pdf_without_mutating_figure(chart, tmp_path):
    fig, ax = chart
    original_labels = [t.get_text() for t in ax.get_xticklabels()]
    original_data = [(p.get_x(), p.get_height(), p.get_width()) for p in ax.patches]
    figures = plt.get_fignums()
    paths = save_figure(fig, tmp_path / "out" / "comparison")
    assert set(paths) == {"png", "pdf"}
    assert paths["png"] == tmp_path / "out" / "comparison.png"
    assert paths["pdf"] == tmp_path / "out" / "comparison.pdf"
    assert [t.get_text() for t in ax.get_xticklabels()] == original_labels
    assert [(p.get_x(), p.get_height(), p.get_width()) for p in ax.patches] == original_data
    assert all(s.get_visible() for s in ax.spines.values())
    assert plt.get_fignums() == figures


def test_png_is_600_dpi_and_nonblank(chart, tmp_path):
    paths = save_figure(chart[0], tmp_path / "comparison")
    with Image.open(paths["png"]) as image:
        assert np.allclose(image.info["dpi"], (600, 600), atol=0.5)
        assert image.width > 1000 and image.height > 1000
        pixels = np.asarray(image.convert("RGB"))
    blue = (pixels[:, :, 2] > 200) & (pixels[:, :, 0] < 40) & (pixels[:, :, 1] < 40)
    assert blue.mean() > 0.05
    assert pixels.min() == 0


def test_pdf_is_vector_with_embedded_bold_font(chart, tmp_path):
    pdf = save_figure(chart[0], tmp_path / "comparison")["pdf"].read_bytes()
    assert pdf.startswith(b"%PDF")
    # pdf.fonttype 42 embeds the actual TrueType face, so text stays text.
    assert b"DejaVuSans-Bold" in pdf
    assert b"/FontFile2" in pdf
    assert b"/Subtype /Image" not in pdf


def test_repeated_exports_are_identical(chart, tmp_path):
    first = save_figure(chart[0], tmp_path / "first")
    second = save_figure(chart[0], tmp_path / "second")
    for key in ("png", "pdf"):
        assert first[key].read_bytes() == second[key].read_bytes()


def test_fixed_canvas_keeps_figure_size(chart, tmp_path):
    fig, _ = chart
    pdf = save_figure(fig, tmp_path / "fixed", bbox_inches=None)["pdf"]
    assert np.allclose(media_box(pdf.read_bytes()), fig.get_size_inches() * 72)
    tight = save_figure(fig, tmp_path / "tight")["pdf"]
    assert media_box(tight.read_bytes()) != media_box(pdf.read_bytes())


def test_fixed_canvas_ignores_global_tight_bbox(chart, tmp_path):
    fig, _ = chart
    # savefig falls back to this rcParam when bbox_inches is None.
    with mpl.rc_context({"savefig.bbox": "tight"}):
        pdf = save_figure(fig, tmp_path / "fixed", bbox_inches=None)["pdf"]
    assert np.allclose(media_box(pdf.read_bytes()), fig.get_size_inches() * 72)


def test_rejects_filename_suffix(chart, tmp_path):
    with pytest.raises(ValueError, match="suffix-free"):
        save_figure(chart[0], tmp_path / "file.png")
    assert not list(tmp_path.iterdir())
