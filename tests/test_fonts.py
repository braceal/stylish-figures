import pytest

from stylish_figures import copy_fonts


def test_fonts_include_license_and_repeat_without_changes(tmp_path):
    outputs = copy_fonts(tmp_path / "fonts")
    assert {p.name for p in outputs} == {
        "DejaVuSans.ttf", "DejaVuSans-Bold.ttf", "DejaVuSans-Oblique.ttf",
        "DejaVuSans-BoldOblique.ttf", "LICENSE_DEJAVU",
    }
    assert all(p.stat().st_size > 0 for p in outputs)
    assert "Permission" in (tmp_path / "fonts/LICENSE_DEJAVU").read_text()
    assert outputs == copy_fonts(tmp_path / "fonts")


def test_different_existing_font_is_not_overwritten(tmp_path):
    target = tmp_path / "DejaVuSans-Bold.ttf"
    target.write_bytes(b"different font")
    with pytest.raises(FileExistsError):
        copy_fonts(tmp_path)
    assert target.read_bytes() == b"different font"
    assert not (tmp_path / "DejaVuSans.ttf").exists()
