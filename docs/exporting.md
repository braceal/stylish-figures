# Exporting and troubleshooting

## Recommended workflow

1. Build the figure with the style applied. Use short, literal labels where possible.
2. Call `save_figure(fig, "output/name")` for a PNG reference, editable SVG, and
   outlined SVG. It operates on a copy and leaves the input figure open.
3. Install the matching fonts on the editing machine. Open the editable SVG in
   Affinity and compare it directly with the PNG at the same physical size.
4. Check bold weight, font size, symbols, label spacing, frame corners, and all
   plotted marks. Edit a label and change its size to confirm it is real text.
5. Record the application version, operating system, and result in the
   [validation record](validation.md).

The default raster resolution is 600 dpi. SVG paths and text remain vectors;
DPI only affects rasterized content and the PNG. `bbox_inches="tight"` is the
default. Pass `bbox_inches=None` to retain the figure's fixed canvas.

## What each file is for

| File | Use | Limitation |
| --- | --- | --- |
| `name.png` | Appearance reference and raster delivery | Text is not editable |
| `name_editable.svg` | Editing labels, font size, and plot objects | Needs matching fonts and an editor check |
| `name_outlined.svg` | Visual fallback with vector labels | Labels are paths, not editable text |

PDF is not the recommended editable format here. In our tests, an embedded
TrueType PDF contained genuine bold fonts but Affinity still lost bold on
import. The cause of that PDF behavior was not confirmed. Embedding a font is
not the same as validating editable import.

## Lessons preserved from the debugging

| Attempt or symptom | What we retained |
| --- | --- |
| Raw SVG with `svg.fonttype="none"` changed text styling on import | Explicit longhand font properties instead of CSS `font` shorthand |
| Some labels stayed bold while others did not | One named font family per text run, without a long fallback list |
| `svg.fonttype="path"` still produced collapsed characters | For the outlined fallback, apply `patheffects.Normal()` so complete labels become direct paths |
| Absolute positions on every mathtext run caused gaps and detached pieces | Natural-flow inline text for single-baseline symbols |
| Newer mathtext output split runs into individual glyphs | Merge adjacent equivalent styles and explicitly reset normal/italic styling between runs |
| Relative-offset superscripts still detached or moved below labels | Names containing an asterisk become one literal text string |
| Four separate frame edges produced corner artifacts | One closed rectangular path per ordinary panel |
| A label reappeared as literal math markup during drawing | Replace the axis formatter's categorical labels, not only the transient Text artist |

These are observations and adopted fixes, not a claim that every version of
Affinity has the same bugs. Matplotlib's upstream
[issue #20910](https://github.com/matplotlib/matplotlib/issues/20910) and
[fix #28504](https://github.com/matplotlib/matplotlib/pull/28504) document related
font-shorthand and glyph-positioning problems. Newer Matplotlib versions already
address parts of the issue; this package also preserves the later label/frame fixes.

## Labels and symbols

Prefer `sample*`, `sample*a`, or `distance (\u00c5)` as Python strings. In the last
example Python converts `\u00c5` into the Angstrom character.
The exporter also handles simple inline math such as `r"distance ($\AA$)"`,
`r"relative $\Delta G$ (kcal/mol)"`, and `r"$\omega$model"`.

For an existing script with a superscript embedded in a name, use explicit
whole-label replacements:

```python
save_figure(
    fig,
    "output/comparison",
    label_replacements={r"sample$^*$": "sample*", r"sample$^*$a": "sample*a"},
)
```

Do not rewrite a genuine exponent as ordinary baseline text. Multi-baseline
math (superscripts, subscripts, fractions, stacked notation) deliberately raises
an error in the editable exporter. Use a correct native Unicode character,
edit that notation in the target application, or call `save_outlined_svg()`.
The package does not silently flatten mathematical meaning.

External TeX rendering and editable labels with path effects are not supported.
The SVG normalization is for Matplotlib output, not arbitrary third-party SVGs.

## Frames and existing styles

Closed-frame replacement supports ordinary, complete, uniform rectangular
axes. For intentionally hidden or offset spines, nonrectangular axes, or
colorbars, pass `closed_frames=False` to preserve their geometry. That opt-out
does not claim those cases have been validated in Affinity.

The export functions do not apply the visual style retroactively. Font weights,
colors, point opacity, line widths, and data limits remain the caller's choices.
The editable exporter uses the first font family named in the SVG, so apply
the single-family default or choose a known installed font explicitly.

## Fonts

`copy_fonts("fonts")` copies the regular, bold, oblique, and bold-oblique DejaVu
Sans font files from the active Matplotlib installation, together with
`LICENSE_DEJAVU`. It does not download or install anything, and refuses to
overwrite a different font file with the same name. Keep the license with any
redistributed font files. SVGs reference these fonts; they do not embed them.

Affinity's [PDF import documentation](https://affinity.help/designer2/en-US.lproj/pages/GetStarted/importPDF.html)
describes missing-font substitution and the fidelity/editability tradeoff.
Check installed fonts and the font/style actually selected in the editor rather
than assuming a visually similar substitute is the same face.

## What a renderer check can and cannot establish

`rsvg-convert` can catch missing text, symbol collisions, blank plots, clipping,
and unintended differences between exports. XML tests can confirm that labels
remain text and that frames are closed. Neither proves Affinity or Illustrator
will reconstruct the file correctly. Native import remains a separate test.
