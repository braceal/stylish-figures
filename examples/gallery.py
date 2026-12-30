"""Build three small, deterministic examples using synthetic data only."""

from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties
from matplotlib.ticker import MultipleLocator
import numpy as np

from stylish_figures import COLORS, ordered_colors, save_figure, style_context


def bars(output):
    rng = np.random.default_rng(73)
    a = rng.normal([2.35, 2.65, 2.95], 0.14, (8, 3))
    b = a + rng.normal([0.12, -0.08, 0.06], 0.08, (8, 3))
    fig, ax = plt.subplots(figsize=(4.35, 3.0))
    x, width = np.arange(3), 0.30
    for values, offset, color, label in (
        (a, -width / 2, COLORS["blue"], "Method A"),
        (b, width / 2, COLORS["red"], "Method B"),
    ):
        ax.bar(
            x + offset, values.mean(axis=0), width=width,
            yerr=values.std(axis=0, ddof=1), color=color, edgecolor="black",
            linewidth=1.4, capsize=3,
            error_kw={"elinewidth": 1.3, "capthick": 1.3}, label=label,
        )
    ax.set_xticks(x, ["sample", "sample*", "sample*a"])
    ax.set_ylim(0, 3.6)
    ax.yaxis.set_major_locator(MultipleLocator(1))
    ax.yaxis.set_minor_locator(MultipleLocator(0.5))
    ax.set_ylabel(r"Distance ($\AA$)")
    fig.legend(*ax.get_legend_handles_labels(), loc="lower center", ncol=2)
    fig.subplots_adjust(left=0.17, right=0.985, bottom=0.25, top=0.97)
    save_figure(fig, output / "bars")
    plt.close(fig)


def parity(output):
    rng = np.random.default_rng(148)
    fig, axes = plt.subplots(1, 3, figsize=(537 / 72, 225 / 72), sharex=True, sharey=True)
    fig.patch.set_visible(False)
    colors = [COLORS[key] for key in ("gray", "blue", "red", "green")]
    font = FontProperties(family="DejaVu Sans", weight="bold", size=10)
    renderer = fig.canvas.get_renderer()
    handles = {}
    for panel, (ax, name) in enumerate(zip(axes, ("Set A", "Set A*", "Set A*a"))):
        ax.patch.set_visible(False)
        pairs = []
        for metric in (1, 2, 3, 0):
            x = 2.8 + metric * 3.7 + rng.normal(0, 0.4, 8)
            y = x + rng.normal(0.08 * panel, 0.28, len(x))
            pairs.extend(zip(x, y))
            artist = ax.scatter(
                x, y, s=22, color=colors[metric], edgecolors="none",
                linewidths=0, alpha=1.0, zorder=3 if metric == 1 else 2,
                clip_on=False,
            )
            handles[metric] = artist
        ax.plot([1.5, 17.5], [1.5, 17.5], color="black", linewidth=1.7,
                zorder=1, clip_on=False, solid_capstyle="butt")
        ax.set(xlim=(1.5, 17.5), ylim=(1.5, 17.5))
        ax.set_aspect("equal", adjustable="box")
        ax.set_xticks(np.arange(2, 18, 2))
        ax.set_yticks(np.arange(2, 18, 2))
        name_width = renderer.get_text_width_height_descent(name, font, ismath=False)[0] * 72 / fig.dpi
        ax.annotate(
            name, xy=(0.08, 0.87), xycoords="axes fraction",
            xytext=(name_width / 2 + 3, 0), textcoords="offset points",
            ha="center", va="center", fontsize=10,
            bbox={"boxstyle": "square,pad=0.3", "facecolor": "none",
                  "edgecolor": "black", "linewidth": 2},
        )
        r = np.corrcoef(np.asarray(pairs).T)[0, 1]
        # One text object: italic r (bold italic under the style), upright value.
        ax.annotate(
            rf"$\mathit{{r}}$ = {r:.3f}", xy=(0.93, 0.084), xycoords="axes fraction",
            ha="right", va="baseline", fontsize=9,
        )
        ax.set_xlabel("Reference distance (\u00c5)", fontsize=9, labelpad=3, ha="center")
    axes[0].set_ylabel("Computed distance (\u00c5)", fontsize=9, labelpad=3)
    order = (0, 2, 1, 3)
    fig.legend(
        [handles[i] for i in order], [f"Metric {i + 1}" for i in order],
        loc="upper left", bbox_to_anchor=(0.0703, 0.97), ncol=2,
        fontsize=9, handlelength=0.7, handletextpad=0.45, columnspacing=0.2,
        borderaxespad=0, borderpad=0, labelspacing=0.5,
    )
    fig.subplots_adjust(left=0.0703, right=0.9831, bottom=0.1357, top=0.834, wspace=0.06)
    save_figure(fig, output / "parity", bbox_inches=None)
    plt.close(fig)


def lines(output):
    fig, axes = plt.subplots(1, 2, figsize=(6.6, 2.7), sharey=True)
    profiles = [([0, 4, 1, 9, -2], [0, 3, 2, 8, -1]), ([0, 6, 2, 10, -1], [0, 5, 1, 8, 0])]
    for panel, (ax, values, color) in enumerate(zip(axes, profiles, [COLORS["blue"], COLORS["red"]])):
        for y, line, face, label in (
            (values[0], "--", "white", r"$\omega$model / setting 1"),
            (values[1], "-", color, r"$\omega$model / setting 2"),
        ):
            ax.plot(
                range(5), y, color=color, linestyle=line, linewidth=2.2,
                marker="o", markersize=5, markerfacecolor=face,
                markeredgecolor=color, markeredgewidth=1.2, label=label,
            )
        ax.set_xticks(range(5), ["A", "B", "C", "D", "E"])
        ax.set_xlim(-0.35, 4.35)
        ax.set_ylim(-5, 12)
        ax.yaxis.set_major_locator(MultipleLocator(5))
        ax.set_title(f"Condition {'AB'[panel]}", pad=7)
        ax.set_xlabel("Coordinate")
    axes[0].set_ylabel(r"Relative $\Delta G$ (kcal/mol)")
    fig.legend(
        *axes[0].get_legend_handles_labels(), loc="lower center",
        bbox_to_anchor=(0.57, 0.02), ncol=2, fontsize=8,
    )
    fig.subplots_adjust(left=0.15, right=0.985, bottom=0.32, top=0.85, wspace=0.13)
    save_figure(fig, output / "lines", bbox_inches=None)
    plt.close(fig)


def scaling(output):
    """Four model sizes on one ramp: an ordered series, not four categories."""
    rng = np.random.default_rng(11)
    tokens = np.logspace(0, 2, 40)
    sizes = ["70M", "160M", "410M", "1.4B"]
    # The middle two sit close together on purpose: the pair a reader has
    # to separate is the pair the ramp has to spend its contrast on.
    floors, scales = [1.72, 1.46, 1.41, 1.12], [2.3, 2.0, 1.95, 1.7]
    fig, ax = plt.subplots(figsize=(4.35, 3.0))
    colors = ordered_colors(len(sizes))
    for depth, (size, floor, scale, color) in enumerate(
        zip(sizes, floors, scales, colors)
    ):
        loss = floor + scale * tokens ** -0.34 + rng.normal(0, 0.004, tokens.size)
        # Depth follows the ramp, so the darker line is the one that stays
        # whole where two curves coincide.
        ax.plot(tokens, loss, color=color, linewidth=2.2, zorder=2 + depth,
                label=size)
    ax.set_xscale("log")
    ax.set_xlim(1, 100)
    ax.set_ylim(1, 4.2)
    ax.yaxis.set_major_locator(MultipleLocator(1))
    ax.yaxis.set_minor_locator(MultipleLocator(0.5))
    ax.set_xlabel("Training tokens (B)")
    ax.set_ylabel("Validation loss")
    ax.legend(title="Parameters", fontsize=9, title_fontsize=9)
    fig.tight_layout()
    save_figure(fig, output / "scaling")
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path(__file__).parent / "output")
    args = parser.parse_args()
    with style_context():
        for plot in (bars, parity, lines, scaling):
            plot(args.output)
    print(args.output.resolve())


if __name__ == "__main__":
    main()
