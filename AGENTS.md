# Working on stylish-figures

- This is a small personal plotting reference. Prefer normal Matplotlib APIs.
- Read docs/style-guide.md and docs/exporting.md before changing defaults.
- Preserve the saturated palette, bold text, no-grid convention, and compact layouts.
- Use the selected parity example for borderless points, boxed names, and flowing
  italic statistics. Keep optical text offsets explicit, not global defaults.
- Preserve the shared SVG coordinate grid; do not convert px font sizes to pt
  under an enlarged viewBox. Render the editable preview from the actual SVG.
- Never include unpublished project data, manuscript figures, paths, or credentials.
- Do not choose observations or alter statistics to make a visualization look better.
- Keep native-editor confirmation distinct from XML checks or renderer checks.
- Editable text must stay text. Do not silently replace it with outlined glyphs.
- Unsupported notation should fail clearly; never discard a superscript or symbol.
- Add focused tests for export changes, including non-mutation of the input figure.
- Run `python -m pytest` and `python examples/gallery.py` after changes.
- Generate the checked-in gallery with `python examples/gallery.py --output docs/gallery`.
- Do not change the license, publish a package release, or migrate external projects
  without the owner's direction.
