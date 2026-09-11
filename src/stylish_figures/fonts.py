"""Copy Matplotlib's matching fonts and their redistribution license."""

from pathlib import Path
import shutil

import matplotlib as mpl


def copy_fonts(directory) -> list[Path]:
    """Copy the four DejaVu Sans faces and license; do not install system fonts."""
    source = Path(mpl.get_data_path()) / "fonts/ttf"
    destination = Path(directory)
    names = [
        "DejaVuSans.ttf", "DejaVuSans-Bold.ttf", "DejaVuSans-Oblique.ttf",
        "DejaVuSans-BoldOblique.ttf", "LICENSE_DEJAVU",
    ]
    for name in names:
        if not (source / name).is_file():
            raise FileNotFoundError(source / name)
        target = destination / name
        if target.exists() and target.read_bytes() != (source / name).read_bytes():
            raise FileExistsError(f"Refusing to replace a different font/license: {target}")
    destination.mkdir(parents=True, exist_ok=True)
    for name in names:
        shutil.copy2(source / name, destination / name)
    return [destination / name for name in names]
