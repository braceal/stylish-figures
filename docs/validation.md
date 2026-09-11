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

Record application/version, OS, installed font faces, file names, and observed
differences here. Add a small synthetic regression example for any failure.
