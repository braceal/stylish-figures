# Validation record

Keep automated evidence separate from native-editor evidence. Do not replace
an editor test with a browser screenshot and call the import validated.

## Initial evidence: 2026-09-10

| Item | Status |
| --- | --- |
| Underlying outlined-label approach | User confirmed correct appearance in Affinity |
| Underlying editable bar figure | User confirmed after single-family fonts, natural-flow labels, a closed frame, and literal asterisks were applied |
| Additional source-workflow figures | Exported and checked in rsvg; native import not separately confirmed |
| This package's synthetic examples | Automated and renderer checks; native import still needs confirmation |
| Illustrator | Not separately tested; earlier conversation shorthand referred to Affinity |
| Editable PDF | Bold styling was lost on Affinity import despite genuine embedded bold fonts |

The original environment used Python 3.9.15, Matplotlib 3.6.3, lxml 4.9.2,
tinycss2 1.2.1, and rsvg-convert 2.58.0. The exact Affinity product version and
editing-machine operating system were not recorded. Do not infer them.

Local checks of this package:

| Environment | Result |
| --- | --- |
| Python 3.9.15 / Matplotlib 3.6.3 / NumPy 1.24.1 | 21 tests passed; reference gallery generated |
| Python 3.12 / Matplotlib 3.11.1 / NumPy 2.5.3 | 21 tests passed; gallery generated |
| Package build | Source distribution and wheel built; packaged style file included |

The newer Matplotlib emitted font-weight warnings while initializing STIX
fallback fonts for mathtext. The actual gallery labels use DejaVu Sans bold
faces, verified in the SVG attributes and rendered output. The warning was
not suppressed. This observation is not a native-editor validation.

## Parity workflow update: 2026-09-12

The user approved the source workflow's editable parity figure after the font
unit correction, flowing correlation labels, compact layout, and 1 pt optical
name adjustment. Affinity 3.2.3 was recorded in the supplied export metadata;
the editing-machine OS was not recorded. The approved figure was generated
entirely by code, not manually edited after export.

The failed Affinity re-export provided direct evidence of a 0.75 text scale
and automatic Helvetica substitution. Helvetica was not an intentional author
font change. The working fix retains the intended DejaVu fonts on a shared
canvas/text grid. See [exporting.md](exporting.md) for the exact unit conventions.

This update ports that recipe into `save_editable_figure()` and replaces the
synthetic parity example. Native approval of the source figure is **not** a
native-editor test of this package or its regenerated gallery. Illustrator
remains untested. No source-workflow data or figures are included in this repo.

| Update check | Result |
| --- | --- |
| Python 3.9.15 / Matplotlib 3.6.3 / NumPy 1.24.1 | 30 tests passed; all three examples generated |
| Python 3.12.3 / Matplotlib 3.11.1 / NumPy 2.5.3 | 30 tests passed; all three examples generated |
| Local integration with the approved source layout | New API's 600 dpi PNG was pixel-for-pixel identical to the approved PNG; inputs and outputs kept outside this repo |
| Package build | Source distribution and wheel built with setuptools 65.3.0; new API and packaged style file verified |

The newer environment still emitted the previously noted mathtext fallback-font
warnings. SVG checks confirmed the selected DejaVu bold/bold-oblique faces.

## Automated coverage

- Style values, palette, and restoration of temporary rcParams.
- Real text, explicit font weight/family, native asterisk labels, Greek/Angstrom symbols.
- Legacy font shorthand and newer longhand SVG serialization.
- Coalescing per-glyph spans without leaking italic styling into following text.
- Single-path frames; explicit opt-out for custom axes.
- No changes to caller data, labels, spines, or path effects; repeatable exports.
- Clear errors for unsupported math instead of damaged labels.
- Outlined fallback with direct label paths, not glyph references.
- Font copying with the accompanying license and overwrite protection.
- Optional independent rendering when `rsvg-convert` is available.
- One-grid canvas/font units; real named bold and bold-oblique faces.
- Single-object, flowing correlation labels with upright values and no fixed glyph offsets.
- Optical text movement without changes to box paths, plot geometry, or caller artists.
- An SVG-derived PNG with matching pixels and 600 dpi metadata, no extra outlined file.
- Preserved clipping, transforms, definitions, and referenced groups during flattening.
- Clear errors for missing renderers, unknown artist IDs, or text runs that change labels.
- The selected synthetic layout: all pairs included, no marker edges, blue in front,
  matching axes, compact legend, computed correlations, and centered x labels.

GitHub Actions runs the suite in a legacy Matplotlib environment and a newer
one. A configured workflow is not a claim that its latest run passed; inspect
the run result. The gallery uses deterministic synthetic data only.

## Next native import check

Open the three editable SVGs linked from the [gallery](gallery.md) in Affinity:

- Confirm every tick, title, legend, and axis label has the intended weight.
- Select `sample*` and `sample*a` as single text objects.
- Check Angstrom and Greek symbols, spaces, and any minus signs.
- Inspect all frame corners, markers, reference lines, and error bars.
- Change a label's font and size, then export and compare it with the reference.
- On the parity example, check that each boxed name is vertically centered,
  each x label is centered, and each italic `r` stays attached to its value.

Record application/version, OS, installed font faces, file names, and observed
differences here. Add a small synthetic regression example for any failure.
