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

[Editable SVG](gallery/bars_editable.svg) | [Outlined SVG](gallery/bars_outlined.svg)

## Parity panels

![Parity panels](gallery/parity.png)

Three panels, four color-coded metrics, eight synthetic pairs per metric in
each panel. All 96 pairs are included. Both axes use the same limits and ticks;
the black line is equality. Markers have no edges; blue's higher drawing order
keeps it in front at overlaps. The two-column legend is outside the data.

This is the selected compact reference: 9 pt axis labels/legend/statistics,
10 pt ticks and boxed names, repeated centered x labels, and a 1 pt optical
name adjustment. Each italic `r` and its upright value is a single flowing
text object. Each correlation pools that panel's 32 synthetic pairs; it is not
a per-category correlation or a claim of absolute agreement.

The PNG is rasterized from the editable SVG at 600 dpi. The superseded outlined
parity example was removed; the two other examples still demonstrate optional
outlined exports. Native import of this regenerated example remains unverified.

[Editable SVG](gallery/parity_editable.svg)

## Line comparisons

![Line comparisons](gallery/lines.png)

Two synthetic energy profiles per panel, with open/dashed and filled/solid
encodings for the two model settings. This example exercises Greek symbols,
negative tick labels, an external legend, and a fixed canvas. The values are
illustrative, not computed reaction energies or barrier predictions.

[Editable SVG](gallery/lines_editable.svg) | [Outlined SVG](gallery/lines_outlined.svg)
