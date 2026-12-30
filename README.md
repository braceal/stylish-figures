# stylish-figures

A fork of David Kastner's reference for scientific figure style
([davidkastner/stylish-figures](https://github.com/davidkastner/stylish-figures)).
The plotting style is unchanged: it comes from the style used in
quantumAllostery and pyQMMM. This fork drops the editable-SVG workflow built
for finishing figures in Affinity and instead exports each figure as a 600 dpi
PNG and a vector PDF with embedded fonts.

This is a small Matplotlib package and a set of worked examples, not a new
plotting framework. Keep normal Matplotlib control over the data and layout.

![Synthetic parity example](docs/gallery/parity.png)

## Start here

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[dev]"
python examples/gallery.py
python -m pytest
```

```python
import matplotlib.pyplot as plt
from stylish_figures import COLORS, save_figure, style_context

with style_context():
    fig, ax = plt.subplots(figsize=(4.35, 3.0))
    ax.plot([0, 1, 2], [1.2, 1.8, 1.5], color=COLORS["blue"])
    ax.set_xlabel("Time (ps)")
    ax.set_ylabel("Distance (Å)")
    save_figure(fig, "figures/distance")
    plt.close(fig)
```

This creates `distance.png` (600 dpi) and `distance.pdf` (vector, DejaVu Sans
embedded). The exporter does not select data, change error bars, or modify
the figure. Pass `bbox_inches=None` to keep a fixed canvas instead of a tight
crop.

## The current defaults

- Bold DejaVu Sans, normally 10 pt, including ticks and axis labels.
- Saturated blue, red, orange, and green; black or restrained gray when useful.
- One hue ordered by lightness, from `ordered_colors`, when the categories
  themselves are ordered: model size, dose, time point.
- No grid lines. Black 2 pt frames and inward ticks on all four sides.
- Sentence-case labels, with correct scientific symbols and names.
- Compact panels, clear units, consistent axes, and legends outside data when needed.
- Borderless, opaque scatter markers for small datasets; black parity lines.
- A 600 dpi PNG for slides and documents plus a vector PDF for print.

These are starting defaults, not rigid rules for every figure. See the
[style guide](docs/style-guide.md) for exact values and deliberate exceptions.

## Documentation

- [Style guide](docs/style-guide.md): typography, palette, ticks, layout, and plot conventions.
- [Exporting](docs/exporting.md): the PNG and PDF outputs and their settings.
- [Example gallery](docs/gallery.md): synthetic data, scripts, PNGs, and PDFs.

The [parity example](examples/gallery.py) is the current detailed reference:
9 pt axis labels/legend/statistics, 10 pt ticks and boxed names, compact
panels, and an italic `r` in one text object with its value. These
figure-specific choices do not change the global 10 pt defaults.

## Growing this reference

For a new convention or export fix, add one small reproducible example, update
the relevant guide, and add a regression test. Keep only the chosen example
versions. Use synthetic or explicitly public data, never unpublished results.
Do not turn a one-figure exception into a global style setting without review.

The upstream code license is awaiting the repository owner's choice.
Dependencies and fonts retain their own licenses.
