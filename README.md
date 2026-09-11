# stylish-figures

David Kastner's evolving reference for scientific figure style and reliable
editing workflows. The starting point is the plotting style used in
quantumAllostery and pyQMMM, plus the SVG export fixes worked out in Affinity.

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
    ax.set_xlabel("time (ps)")
    ax.set_ylabel("distance (\u00c5)")
    save_figure(fig, "figures/distance")
    plt.close(fig)
```

This creates `distance.png`, `distance_editable.svg`, and
`distance_outlined.svg`. The exporter works on a copy of the figure; it does
not select data, change error bars, or modify the original figure.

## The current defaults

- Bold DejaVu Sans, normally 10 pt, including ticks and axis labels.
- Saturated blue, red, orange, and green; black or restrained gray when useful.
- No grid lines. Black 2 pt frames and inward ticks on all four sides.
- Lowercase descriptive labels, with correct scientific symbols and names.
- Compact panels, clear units, consistent axes, and legends outside data when needed.
- Editable text as the primary editing format; outlined SVG as the visual fallback.

These are starting defaults, not rigid rules for every figure. See the
[style guide](docs/style-guide.md) for exact values and deliberate exceptions.

## Documentation

- [Style guide](docs/style-guide.md): typography, palette, ticks, layout, and plot conventions.
- [Exporting and troubleshooting](docs/exporting.md): what worked, what failed, and why.
- [Example gallery](docs/gallery.md): synthetic data, scripts, PNGs, and both SVG variants.
- [Validation record](docs/validation.md): automated checks versus actual editor tests.

**Affinity status:** the underlying editable-text approach was confirmed by the
user on a real figure. The reusable package and synthetic gallery still need
their own native-editor check. Illustrator has not been separately validated.
An SVG looking correct in a browser is not proof that it will import correctly.

## Fonts on the editing machine

```python
from stylish_figures import copy_fonts
copy_fonts("fonts")
```

This copies Matplotlib's DejaVu Sans fonts and their license into a folder; it
does not install fonts. Install matching fonts on the machine running Affinity
to avoid substitution. Font files are not checked into this repository.

## Growing this reference

For a new convention or export fix, add one small reproducible example, update
the relevant guide, and add a regression test. Keep only the chosen example
versions. Use synthetic or explicitly public data, never unpublished results.
Do not turn a one-figure exception into a global style setting without review.

The initial code license is awaiting the repository owner's choice.
Dependencies and copied fonts retain their own licenses.
