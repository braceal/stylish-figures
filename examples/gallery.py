"""Build three small, deterministic examples using synthetic data only."""

from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import MultipleLocator
import numpy as np

from stylish_figures import COLORS, save_figure, style_context


def bars(output):
    rng = np.random.default_rng(73)
    a = rng.normal([2.35, 2.65, 2.95], 0.14, (8, 3))
    b = a + rng.normal([0.12, -0.08, 0.06], 0.08, (8, 3))
    fig, ax = plt.subplots(figsize=(4.35, 3.0))
    x, width = np.arange(3), 0.30
    for values, offset, color, label in (
        (a, -width / 2, COLORS["blue"], "method A"),
        (b, width / 2, COLORS["red"], "method B"),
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
    ax.set_ylabel(r"distance ($\AA$)")
    fig.legend(*ax.get_legend_handles_labels(), loc="lower center", ncol=2)
    fig.subplots_adjust(left=0.17, right=0.985, bottom=0.25, top=0.97)
    save_figure(fig, output / "bars")
    plt.close(fig)


def parity(output):
    rng = np.random.default_rng(148)
    fig, axes = plt.subplots(1, 3, figsize=(7.4, 3.3), sharey=True)
    colors = [COLORS[key] for key in ("blue", "red", "orange", "green")]
    handles = {}
    for panel, ax in enumerate(axes):
        for metric in (1, 2, 3, 0):
            x = 2.8 + metric * 3.7 + rng.normal(0, 0.4, 8)
            y = x + rng.normal(0.08 * panel, 0.28, len(x))
            artist = ax.scatter(
                x, y, s=22, color=colors[metric], edgecolor="black",
                linewidths=0.1, alpha=1.0, zorder=2,
            )
            handles[metric] = artist
        ax.plot([1.5, 17.5], [1.5, 17.5], color="black", linewidth=1.7, zorder=1)
        ax.set(xlim=(1.5, 17.5), ylim=(1.5, 17.5))
        ax.set_aspect("equal", adjustable="box")
        ax.set_xticks(np.arange(2, 18, 2))
        ax.set_yticks(np.arange(2, 18, 2))
        ax.set_title(f"sample {'ABC'[panel]}", pad=7)
        ax.set_xlabel(r"reference distance ($\AA$)", fontsize=9)
    axes[0].set_ylabel(r"computed distance ($\AA$)", fontsize=9)
    fig.legend(
        [handles[i] for i in range(4)], [f"metric {i + 1}" for i in range(4)],
        loc="upper center", ncol=4, fontsize=8, handletextpad=0.3,
    )
    fig.subplots_adjust(left=0.08, right=0.99, bottom=0.17, top=0.80, wspace=0.08)
    save_figure(fig, output / "parity")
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
        ax.set_title(f"condition {'AB'[panel]}", pad=7)
        ax.set_xlabel("coordinate")
    axes[0].set_ylabel(r"relative $\Delta G$ (kcal/mol)")
    fig.legend(
        *axes[0].get_legend_handles_labels(), loc="lower center",
        bbox_to_anchor=(0.57, 0.02), ncol=2, fontsize=8,
    )
    fig.subplots_adjust(left=0.15, right=0.985, bottom=0.32, top=0.85, wspace=0.13)
    save_figure(fig, output / "lines", bbox_inches=None)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path(__file__).parent / "output")
    args = parser.parse_args()
    with style_context():
        for plot in (bars, parity, lines):
            plot(args.output)
    print(args.output.resolve())


if __name__ == "__main__":
    main()
