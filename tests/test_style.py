import matplotlib as mpl
from matplotlib.colors import to_hex
import matplotlib.pyplot as plt

from stylish_figures import COLORS, apply_style, style_context


def test_style_defaults_and_palette():
    with style_context():
        assert mpl.rcParams["font.family"] == ["DejaVu Sans"]
        assert mpl.rcParams["font.weight"] == "bold"
        assert mpl.rcParams["axes.labelweight"] == "bold"
        assert mpl.rcParams["font.size"] == 10
        assert mpl.rcParams["axes.linewidth"] == 2
        assert mpl.rcParams["xtick.major.size"] == 7
        assert mpl.rcParams["ytick.minor.width"] == 1.2
        assert mpl.rcParams["xtick.top"] and mpl.rcParams["ytick.right"]
        assert not mpl.rcParams["axes.grid"]
        cycle = mpl.rcParams["axes.prop_cycle"].by_key()["color"]
        assert [to_hex(c).upper() for c in cycle] == [COLORS[k] for k in ("blue", "red", "orange", "green")]
        assert COLORS["green"] == "#00C440"


def test_context_restores_overrides_and_preexisting_grid():
    with mpl.rc_context({"axes.grid": True, "font.size": 17}):
        with style_context({"font.size": 12}):
            assert mpl.rcParams["font.size"] == 12
            fig, ax = plt.subplots()
            ax.plot([0, 1], [0, 1])
            assert not any(line.get_visible() for line in ax.get_xgridlines())
            plt.close(fig)
        assert mpl.rcParams["font.size"] == 17
        assert mpl.rcParams["axes.grid"]


def test_global_apply_is_explicit():
    with mpl.rc_context():
        apply_style({"axes.linewidth": 1.8})
        assert mpl.rcParams["axes.linewidth"] == 1.8
