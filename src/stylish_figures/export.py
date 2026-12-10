"""Save a styled figure as a 300 dpi PNG and a vector PDF."""

from __future__ import annotations

from io import BytesIO
from pathlib import Path

import matplotlib as mpl


def _render(fig, *, format, dpi, bbox_inches):
    buffer = BytesIO()
    # Fixed metadata keeps repeated PDF exports byte-identical.
    metadata = {"CreationDate": None} if format == "pdf" else None
    with mpl.rc_context({"savefig.bbox": None}):
        fig.savefig(buffer, format=format, dpi=dpi, bbox_inches=bbox_inches, metadata=metadata)
    return buffer.getvalue()


def _write(path, data):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)
    return path


def save_figure(fig, stem, *, dpi=300, bbox_inches="tight"):
    """Write ``stem.png`` (raster, ``dpi``) and ``stem.pdf`` (vector, fonts embedded).

    Use a suffix-free stem. Both formats render before either file is written.
    Returns a dictionary of output paths. Does not close or mutate the figure.
    Pass ``bbox_inches=None`` to keep a fixed canvas instead of a tight crop.
    """
    stem = Path(stem)
    if stem.suffix:
        raise ValueError("Use a suffix-free output stem, e.g. 'figures/comparison'")
    png = _render(fig, format="png", dpi=dpi, bbox_inches=bbox_inches)
    pdf = _render(fig, format="pdf", dpi=dpi, bbox_inches=bbox_inches)
    return {
        "png": _write(stem.with_suffix(".png"), png),
        "pdf": _write(stem.with_suffix(".pdf"), pdf),
    }
