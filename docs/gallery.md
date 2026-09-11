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
the black line is equality. Blue is drawn last to put it in front at overlaps.

[Editable SVG](gallery/parity_editable.svg) | [Outlined SVG](gallery/parity_outlined.svg)

## Line comparisons

![Line comparisons](gallery/lines.png)

Two synthetic energy profiles per panel, with open/dashed and filled/solid
encodings for the two model settings. This example exercises Greek symbols,
negative tick labels, an external legend, and a fixed canvas. The values are
illustrative, not computed reaction energies or barrier predictions.

[Editable SVG](gallery/lines_editable.svg) | [Outlined SVG](gallery/lines_outlined.svg)
