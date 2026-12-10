# Working on stylish-figures

- This is a small personal plotting reference. Prefer normal Matplotlib APIs.
- Read docs/style-guide.md and docs/exporting.md before changing defaults.
- Preserve the saturated palette, bold text, no-grid convention, and compact layouts.
- Use the selected parity example for borderless points, boxed names, and italic
  statistics. Keep figure-specific adjustments explicit, not global defaults.
- Align y-axis labels of vertically stacked panels with `fig.align_ylabels`.
- Export with `save_figure`: a 300 dpi PNG and a vector PDF with embedded fonts.
- Never include unpublished project data, manuscript figures, paths, or credentials.
- Do not choose observations or alter statistics to make a visualization look better.
- PDF text must stay text (`pdf.fonttype: 42`). Do not rasterize or outline labels.
- Unsupported notation should fail clearly; never discard a superscript or symbol.
- Add focused tests for export changes, including non-mutation of the input figure.
- This fork dropped the upstream Affinity/SVG workflow; do not reintroduce it.
- Run `python -m pytest` and `python examples/gallery.py` after changes.
- Generate the checked-in gallery with `python examples/gallery.py --output docs/gallery`.
- Do not change the license, publish a package release, or migrate external projects
  without the owner's direction.
