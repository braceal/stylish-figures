# Exporting and troubleshooting

## Recommended workflow

1. Build the figure with the style applied. Use short, literal labels where possible.
2. Call `save_editable_figure(fig, "output/name")` for an editable SVG and a PNG
   rasterized from that same SVG. It operates on a copy and leaves the input
   figure open. This route requires `rsvg-convert` on `PATH`.
3. Install the matching fonts on the editing machine. Open the editable SVG in
   Affinity and compare it directly with the PNG at the same physical size.
4. Check bold weight, font size, symbols, label spacing, frame corners, and all
   plotted marks. Edit a label and change its size to confirm it is real text.
5. Record the application version, operating system, and result in the
   [validation record](validation.md).

The default raster resolution is 600 dpi. SVG paths and text remain vectors;
DPI only affects rasterized content and the PNG. `save_editable_figure` preserves
the fixed canvas by default (`bbox_inches=None`). The older `save_figure`,
`save_editable_svg`, and `save_outlined_svg` APIs retain their tight-crop defaults.
All support an explicit `bbox_inches` choice.

`save_editable_figure` creates only the selected editable SVG and PNG, without
an extra outlined version. `save_figure` remains available for the older
three-file workflow; its PNG comes directly from Matplotlib. Use that API or
`save_outlined_svg` when an outlined fallback is actually needed.

Install `librsvg2-bin` on Ubuntu or `librsvg` with Homebrew to obtain
`rsvg-convert`. A missing renderer raises an error before either output is
overwritten; there is no silent fallback to a potentially different PNG.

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
| Text became 75% size while geometry stayed correct in an Affinity round-trip | Keep a point-sized canvas and numerically matching viewBox; leave font sizes in px user units |
| A large gap opened between italic `r` and `= value` after font substitution | One right-anchored text object with adjacent flowing spans, not separate absolute positions |
| Panel names sat high despite `va="center"` | Lower only the visible name text 1 pt inside its existing box in the selected example |
| Many unnecessary nested containers made selection difficult | Unwrap id-only groups while preserving transforms, clipping, definitions, and referenced groups |
| A PNG looked correct but Affinity import did not | Compare the actual Affinity re-export with the source SVG; renderer checks alone were insufficient |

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
The older editable exporter uses the first font family named in the SVG.
`save_editable_figure` additionally names DejaVu's real regular/bold/oblique/
bold-oblique faces with a short family fallback. It preserves intentionally
chosen other fonts. Apply a known installed font rather than a long fallback list.

## Shared units and editable text adjustments

The failed export had a 537 x 225 pt canvas, a 716 x 300 viewBox, and 9/10 pt
font sizes. The supplied Affinity export changed those text sizes to 9/10 px
under a 0.75 transform, explaining the shrinkage. The working version uses
`width="537pt"`, `height="225pt"`, `viewBox="0 0 537 225"`, and 9/10 **px**
font sizes. Text and geometry use the same logical grid. Do not independently
rescale the geometry to make font values appear to be points in an editor.

For mixed-style labels, start with an ordinary Matplotlib text string and give
it a unique `gid`. Then pass the exact same text as consecutive styled runs:

```python
ax.annotate("r = 0.987", (0.93, 0.084), xycoords="axes fraction",
            ha="right", fontsize=9, gid="correlation")
ax.annotate("set A*", (0.18, 0.87), xycoords="axes fraction",
            ha="center", va="center", fontsize=10, gid="panel",
            bbox={"boxstyle": "square,pad=0.3", "facecolor": "none"})
save_editable_figure(
    fig, "output/comparison",
    text_runs={"correlation": [
        ("r", {"font-style": "italic"}),
        (" = 0.987", {"font-style": "normal"}),
    ]},
    text_offsets={"panel": (0, 1)},
)
```

Here the numeric value is illustrative; the gallery computes its correlations
from all plotted synthetic pairs. Runs may change family, style, or weight,
but their concatenation must exactly preserve the original label. No per-run
x/y offsets or fixed glyph widths are introduced. The parent alignment anchors
the whole label, allowing spacing to follow a substituted font naturally.

Offsets are `(dx, dy)` in SVG user units, with positive y downward. The shared
grid maps one such unit to one point on the output canvas. They move text only,
not its box. Offsets require unrotated text without inherited transforms;
unsupported cases fail rather than guessing. Neither option mutates the
Matplotlib artist. Use the returned PNG to review these export-only adjustments,
not an earlier Matplotlib screenshot. See the gallery for the full box-placement
and margin recipe. All final changes are scripted, including optical centering.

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

The reviewed Affinity SVGs used Helvetica because the editor substituted it;
the author had not deliberately changed the font. Do not silently adopt that
substitution as the style default. The intended font remains DejaVu Sans.

## What a renderer check can and cannot establish

`rsvg-convert` can catch missing text, symbol collisions, blank plots, clipping,
and unintended differences between exports. XML tests can confirm that labels
remain text and that frames are closed. Neither proves Affinity or Illustrator
will reconstruct the file correctly. Native import remains a separate test.
