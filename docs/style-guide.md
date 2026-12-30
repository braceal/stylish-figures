# Style guide

The initial defaults come from existing quantumAllostery/pyQMMM plotting code
and subsequent figure review. This document records the selected conventions;
it does not claim every historical plot used exactly these settings.

## Typography

| Element | Starting point |
| --- | --- |
| Font | DejaVu Sans, using an actual bold face |
| Tick labels | 10 pt, bold |
| Axis labels and panel titles | 10 pt, bold |
| Legends | 9 pt; 7-9 pt where space is genuinely limited |
| Descriptive words | Sentence case: capitalise the first letter only, e.g. `Relative energy` or `Probability density` |
| Scientific names and symbols | Preserve correct case, primes, and units |

Capitalise the first letter of every axis label, colour-bar label, panel
title and legend entry. Leave the rest lowercase unless it is a proper noun,
a scientific name, or a symbol whose case carries meaning: `Relative energy`,
`Distance to Cys124`, `pH`, `Score of the newest substitution`. Sentence case
reads as a deliberate choice where all-lowercase reads as an oversight, and
it leaves genuine proper nouns visibly distinct.

This governs descriptive text, not data. A literal name keeps the case it
really has: the `sample*` and `sample*a` tick labels below are the names of
the samples, so they stay lowercase, as would a gene, a residue code or a
file name.

Keep labels concise. Put sample sizes, sampling methods, and detailed analysis
definitions in the figure caption rather than across the plotting area. Use
units in parentheses. Repeat x-axis labels under side-by-side panels when that
makes each panel easier to read. A shared y-axis label is often sufficient.

Use literal labels such as `sample*` and `sample*a`, not mathtext superscript
fragments, when the asterisk is part of a name. The font's native asterisk is
already raised. Genuine exponents are different: preserve their meaning and
use an appropriate Unicode character or mathtext when necessary.

## Palette

| Name | Hex | Typical role |
| --- | --- | --- |
| Blue | `#0000FF` | Primary comparison or trace |
| Red | `#FF0000` | Second comparison or trace |
| Orange | `#F68D28` | Additional category |
| Green | `#00C440` | Additional category; use this specific green |
| Gray | `#8C8C8C` | Neutral category |
| Light gray | `#DBDBDB` | Neutral bar fill |
| Black / white | `#000000` / `#FFFFFF` | Frames, text, references, open fills |

Keep the same category-to-color mapping across panels and related figures.
Where necessary, reinforce color with open/filled markers or line styles.
Do not automatically assign every available color to a small plot.

### Ordered series

Some categories sit on a scale rather than beside each other: model size,
concentration, dose, temperature, time point, training step. Scaling-law
figures are the common case. Give those a single hue ordered by lightness,
from `ordered_colors`, rather than the categorical palette above.

```python
for size, color in zip(sizes, ordered_colors(len(sizes))):
    ax.plot(x, y[size], color=color, label=size)
```

Four saturated hues say the categories differ in kind, and invite the reader
to look for a meaning in blue-versus-red that is not there. One hue ordered by
lightness says what is true: same measurement, different point on a scale. The
reader can then rank the lines without consulting the legend.

Four rules follow from that, and the last two matter more than they look:

- **Darkest for the largest or last category.** Weight tracks magnitude.
- **Keep every line solid.** A dashed line reads as a different *kind* of
  series, a reference or an earlier study, so dashing one member of an ordered
  set implies it is not one of the set. Separate by lightness instead.
- **Space the ramp by what overlaps, not evenly.** `ordered_colors` samples
  evenly, which is the right default. When two series run on top of each other
  and a third sits well away from both, widen the gap between the overlapping
  pair at the expense of the other. Equal spacing is not the goal; telling the
  lines apart is.
- **Order depth by the ramp,** so the darker line covers the lighter one where
  they coincide. A light line drawn over a dark one leaves what looks like a
  gap in the dark curve, as if data were missing; the reverse reads as one
  line passing behind another. Pass `zorder` explicitly; it is a tiebreaker
  for contested pixels, not an encoding a reader can decode, so do not explain
  it in the caption.

Beyond five series the steps grow too fine to tell apart. Split the figure, or
label the lines directly and drop the legend.

## Frames and ticks

- No grid lines, including faint grids inherited from another style.
- Black frames: 2 pt. Major ticks: 7 pt long, 2 pt wide, pointing inward.
- Show ticks on the top and right as well as the bottom and left.
- Tick-label padding: 5 pt. Minor ticks: 4 pt long, 1.2 pt wide when enabled.
- Choose tick intervals explicitly from the quantity and range; the style does
  not enable minor locators or impose a universal numerical interval.

For example, use `MultipleLocator(0.5)` and `MultipleLocator(0.25)` for a
compact distance axis when those intervals are meaningful. On parity plots,
use matching limits and ticks on x and y and an equal aspect ratio.

## Layout

Use fixed physical dimensions in inches. A compact single panel often starts
near 4.35 x 3.0 in; a three-panel row near 7.4 x 3.3 in. These are examples,
not publication-size requirements. Check the intended final printed size.

Reduce wasted whitespace between panels and between labels and axes, but leave
enough room that tick labels and legends do not collide. A figure-level legend
above or below the panels is often better than placing it over the data.
Use `subplots_adjust` for explicit layouts or a layout engine consistently;
do not stack competing automatic layout adjustments.

When panels are stacked vertically, line up their y-axis labels. Each label
otherwise sits just past its own tick labels, so `3.25` and `3.5`, or `0.03`
and `2.2`, leave the labels at different distances from the axes. Align each
column after the ticks and labels are final:

```python
for col in range(axes.shape[1]):
    fig.align_ylabels(axes[:, col])
```

`fig.align_labels()` aligns both x and y labels across the whole figure. A
single panel, or a row sharing one y label, needs neither.

## Plot conventions

**Parity plots:** black equality line; small markers with **no outlines**.
Set both `edgecolors="none"` and `linewidths=0`, including legend handles.
Even a 0.1 pt edge was visibly wrong in the reviewed figure. Use opaque markers
for small datasets. In the selected example, blue has higher `zorder` so it
remains in front where categories overlap.
Dense clouds may benefit from low alpha, chosen explicitly for that dataset.
Do not use one default alpha for everything. Keep all included observations;
opacity is a visual choice, not a sampling rule. Report what each point means.

**Paired bars:** use a clear pair of colors or an open/filled comparison. Start
bar axes at zero unless there is an explicit, justified alternative. Define
the error bars and the independent sampling unit in the caption; SD, SEM, and
confidence intervals are not interchangeable. Do not add individual points
unless they improve the intended comparison.

**Line plots:** use approximately 2 pt lines, with direct, stable category
colors; for categories with an inherent order, see [Ordered
series](#ordered-series). Explain dashed lines and reference lines in the
caption. Do not add
decorative diagonal hatching or extra lines that resemble error bars.

**Statistics:** choose appropriate precision and meaningful ranges. Correlation
does not measure agreement by itself, especially across widely separated
categories. Data inclusion, uncertainty, and scientific interpretation belong
to the analysis, not to the styling package.

## Applying the defaults

Prefer `with style_context():` for notebooks and reusable code. Use
`apply_style()` when a script should adopt the settings globally. Both accept
a dictionary of rcParam overrides. Apply the style before constructing artists.
The standalone file is `src/stylish_figures/styles/default.mplstyle`.

Save figures with `save_figure`, described in [exporting.md](exporting.md),
which writes a 600 dpi PNG and a vector PDF.

## Approved compact parity recipe

The source workflow's final layout was approved on 2026-09-12. The
[synthetic example](../examples/gallery.py) reproduces the visual conventions,
not the source data, labels, or scientific results.

| Element | Selected setting |
| --- | --- |
| Canvas | 537 x 225 pt, or `(537 / 72, 225 / 72)` inches |
| Panels | Three equal-aspect panels, shared limits and matching x/y ticks |
| Margins | left 0.0703, right 0.9831, bottom 0.1357, top 0.834; `wspace=0.06` |
| Axes | Repeated, horizontally centered 9 pt x labels; one 9 pt y label; label pad 3 pt |
| Tick labels | 10 pt; 2-unit intervals in this example, not a universal interval |
| Panel names | Literal strings, 10 pt, centered inside tight unfilled black boxes |
| Name placement | Axes anchor `(0.08, 0.87)`, equal left insets, square padding 0.3 |
| Statistics | 9 pt, lower right at `(0.93, 0.084)`, right aligned; italic `r`, upright `= value` |
| Legend | Two columns above the first panel, 9 pt, no frame; gray/blue then red/green |
| Markers | Size 22 pt squared, alpha 1, no edges; blue at zorder 3, other colors at 2 |
| Equality line | Black, 1.7 pt, behind the points |

The two font sizes are deliberate hierarchy, not accidental export scaling.
Box padding is a fraction of font size in Matplotlib, not points.

Use one text object for each axis label, including its upright Angstrom symbol.
Keep each name and its asterisk in one string. Keep `r = value` in one text
object (`r"$\mathit{r}$ = 0.987"`), not separate, absolutely positioned labels.
For a two-column legend Matplotlib fills columns first: the example orders
handles `[0, 2, 1, 3]` to obtain rows `[0, 1]` and `[2, 3]`.

Sample counts, point definitions, and methods belong in the caption. Three
decimal places for `r` were chosen for this example; precision must remain
appropriate for the analysis. A large pooled correlation can coexist with
within-category discrepancies and does not establish absolute agreement.
