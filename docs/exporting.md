# Exporting

## Outputs

```python
paths = save_figure(fig, "output/comparison")
# {"png": Path("output/comparison.png"), "pdf": Path("output/comparison.pdf")}
```

| File | Use |
| --- | --- |
| `name.png` | 300 dpi raster for slides, documents, READMEs, and quick sharing |
| `name.pdf` | Vector figure for print and journal submission; scales without blurring |

Both files come from the same Matplotlib figure with `fig.savefig`. Both render
in memory before either file is written, so a failure does not leave one
updated and the other stale. The figure is not closed or modified.

Use a suffix-free stem. `save_figure` raises an error for `"comparison.png"`.

## Fonts in the PDF

The style sets `pdf.fonttype: 42`, so the PDF embeds the actual DejaVu Sans
TrueType faces. Text stays text (selectable and searchable) and looks the same
on machines without DejaVu Sans installed. Nothing needs to be installed on the
machine that opens the file.

PDF metadata omits the creation date, so rerunning a script on unchanged data
produces a byte-identical PDF.

## Canvas size

`bbox_inches="tight"` (the default) crops to the drawn content, including a
legend outside the axes. Pass `bbox_inches=None` to keep the exact figure size,
for example when a journal fixes the column width and the layout has already
been set with `subplots_adjust`. A global `savefig.bbox` rcParam does not
override this choice.

The default resolution is 300 dpi. It affects the PNG and any rasterized
artists in the PDF; vector paths and text in the PDF are resolution-independent.

## Labels and symbols

Prefer literal strings: `sample*`, `sample*a`, or `distance (Å)`, where
Python turns `Å` into the Angstrom character. When the asterisk is part of
a name, keep it literal rather than writing a mathtext superscript.

Matplotlib mathtext works in both outputs, for example
`r"relative $\Delta G$ (kcal/mol)"` or `r"$\mathit{r}$ = 0.987"`. With the
style's bold default, `$\mathit{r}$` renders as DejaVu Sans Bold Oblique. On
first use Matplotlib may log `findfont: Failed to find font weight bold for
cmr10` and similar; those are its math fonts lacking a bold face, not a problem
with the label text.

Keep a mixed-style label such as an italic `r` with an upright value in one
text object, so its spacing follows the font rather than hand-placed pieces.

## Frames and styles

The exporter does not apply the visual style retroactively. Font weights,
colors, point opacity, line widths, and data limits remain the caller's
choices. Apply the style with `style_context()` before creating the figure.
