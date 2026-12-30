# Example gallery

All observations here are synthetic. Nothing is extracted from a manuscript,
trajectory, calculation, or experiment. Regenerate with:

```bash
python examples/gallery.py --output docs/gallery
```

## Paired bars

![Paired bars](gallery/bars.png)

Two methods evaluated on eight synthetic observations per category. Bars show
the arithmetic mean; error bars show sample SD (`ddof=1`), not SEM. This example
checks literal asterisks, bold labels, units, and a closed frame.

[PDF](gallery/bars.pdf)

## Parity panels

![Parity panels](gallery/parity.png)

Three panels, four color-coded metrics, eight synthetic pairs per metric in
each panel. All 96 pairs are included. Both axes use the same limits and ticks;
the black line is equality. Markers have no edges; blue's higher drawing order
keeps it in front at overlaps. The two-column legend is outside the data.

This is the selected compact reference: 9 pt axis labels/legend/statistics,
10 pt ticks and boxed names, and repeated centered x labels. Each italic `r`
and its upright value is a single mathtext label (`$\mathit{r}$ = 0.998`).
Each correlation pools that panel's 32 synthetic pairs; it is not a
per-category correlation or a claim of absolute agreement.

[PDF](gallery/parity.pdf)

## Line comparisons

![Line comparisons](gallery/lines.png)

Two synthetic energy profiles per panel, with open/dashed and filled/solid
encodings for the two model settings. This example exercises Greek symbols,
negative tick labels, an external legend, and a fixed canvas. Its legend entries begin with a lowercase mathtext omega, the case of which carries meaning, so sentence case does not apply to them. The values are
illustrative, not computed reaction energies or barrier predictions.

[PDF](gallery/lines.pdf)

## Scaling curves

![Scaling curves](gallery/scaling.png)

Four synthetic model sizes, coloured by `ordered_colors(4)`. The categories
are a scale rather than four kinds, so they take one hue ordered by lightness
and the reader can rank the curves without the legend. Every line is solid: a
dashed member of an ordered set reads as a reference rather than one of the
set. Depth follows the ramp, so where the 160M and 410M curves cross, the
darker one stays whole instead of showing a gap where the lighter line
crosses it. The losses are illustrative and are not measurements of any model.

[PDF](gallery/scaling.pdf)
