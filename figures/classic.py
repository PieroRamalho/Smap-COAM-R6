"""Draw the manuscript figures from the checked, measured-data plot exports.

Usage: python figures/classic.py RUN/replica OUT
The two input folders under replica retain the layout of the level-1 exports.
"""
from argparse import ArgumentParser
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.ticker import NullLocator, ScalarFormatter
import numpy as np
import pandas as pd


def sans():
    """The journal asks for Helvetica or Arial. Liberation Sans has the widths of Arial."""
    for name in ("Arial", "Liberation Sans", "DejaVu Sans"):
        try:
            font_manager.findfont(name, fallback_to_default=False)
            return name
        except ValueError:
            continue


FONT = sans()
BLUE, OCHRE = "#1f4e79", "#b5651d"
SKY, GREEN, RED = "#2a78d6", "#139669", "#d85022"
# Design for a 119 mm printed column as well as the slightly wider sn-jnl draft.
WIDTH = 119 / 25.4
STYLE = {
    "font.family": FONT, "font.size": 8.5, "mathtext.fontset": "custom",
    "mathtext.rm": FONT, "mathtext.it": FONT + ":italic", "mathtext.bf": FONT + ":bold",
    "mathtext.cal": FONT, "mathtext.sf": FONT, "mathtext.tt": FONT,
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.linewidth": .55, "axes.titlesize": 9, "axes.titlepad": 4,
    "axes.labelpad": 2, "axes.axisbelow": True,
    "xtick.major.width": .55, "ytick.major.width": .55,
    "xtick.major.size": 2.5, "ytick.major.size": 2.5,
    "xtick.major.pad": 2, "ytick.major.pad": 2,
    "xtick.labelsize": 8.2, "ytick.labelsize": 8.2,
    "legend.frameon": False, "legend.fontsize": 8.2,
    "legend.borderaxespad": .20, "legend.handletextpad": .34,
    "legend.handlelength": 1.45, "legend.labelspacing": .22,
    "pdf.fonttype": 42, "pdf.use14corefonts": False,
    "path.simplify": False,
}


def read(root, stem, *, english=False):
    folder = "figures/data" if english else "figuras/dados"
    return pd.read_csv(root / folder / (stem + ".csv"), float_precision="round_trip")


def save(fig, out, name):
    for ext in ("pdf", "png"):
        fig.savefig(out / f"{name}.{ext}", bbox_inches="tight", pad_inches=.035,
                    dpi=210, facecolor="white")
    plt.close(fig)


def neighbourhood(root):
    """Keep missing observations as gaps and Kish sizes at the library-row level."""
    cfg = read(root, "1_settings", english=True).iloc[0]
    obs = read(root, "1_serie_alvo")
    history = obs[obs.day <= cfg.day]
    coords = history[history.highlighted == 1]
    lib = read(root, "1_biblioteca").query("model == 'Jr'")
    weights = read(root, "1_pesos_diarios_Jr")
    cdf = read(root, "1_cdf")
    fits = read(root, "1_previsoes").set_index("model")
    observed = fits.loc["Jr", "observed"]
    assert obs.loc[obs.target, "abundance"].item() == observed
    assert history.loc[history.measured == 0, "abundance"].isna().all()
    assert coords.day.tolist() == sorted(cfg.day - cfg.tau * np.arange(int(cfg.E)))

    # The worked example in the long manuscript used light gridlines and sans type.
    fig, axes = plt.subplots(2, 2, figsize=(WIDTH, 4.18))
    fig.subplots_adjust(left=.092, right=.975, top=.94, bottom=.098,
                        wspace=.40, hspace=.49)
    for ax in axes.flat:
        ax.grid(color="#e4e3dd", linewidth=.45)
        ax.tick_params(colors="#474743")
        for spine in ax.spines.values():
            spine.set_color("#5f5e5a")

    ax = axes[0, 0]
    ax.plot(history.day, 100*history.abundance, "o-", color=BLUE, lw=.6,
            ms=1.65, markeredgewidth=0)
    seen = coords.measured == 1
    ax.scatter(coords.day[seen], 100*coords.abundance[seen], marker="D", s=15, c=RED, ec="white",
               lw=.55, zorder=4)
    ax.scatter(coords.day[~seen], 100*coords.delay_value[~seen], marker="D", s=13, c="white", ec=RED,
               lw=.8, zorder=4)
    ax.set(title="(a) Delay coordinates", xlabel="Day of experiment",
           ylabel="Relative abundance (%)", xlim=(0, 61), ylim=(-4, 84),
           xticks=np.arange(0, 61, 10), yticks=np.arange(0, 81, 20))
    ax.text(.045, .90, rf"$E = {int(cfg.E)},\ \tau = {int(cfg.tau)}$ day" + ("s" if cfg.tau > 1 else ""),
            transform=ax.transAxes, va="top")

    ax = axes[0, 1]
    ax.scatter(lib.relative_distance, lib.state, s=5, color=SKY, alpha=.60, lw=0)
    ax.set(title="(b) State kernel", xlabel="Distance / mean distance",
           ylabel="State weight", xlim=(-.07, 3.25), ylim=(-.04, 1.04),
           xticks=np.arange(4), yticks=np.linspace(0, 1, 6))
    ax.text(.95, .90, rf"$\theta = {cfg.theta:.2f}$",
            transform=ax.transAxes, ha="right", va="top")

    ax = axes[1, 0]
    # End the issue-day line above the peak and below the legend.
    ax.axvline(cfg.day, ymax=.64, color=".25", ls=":", lw=.75)
    for key, desc, colour, style in (("state", "State", SKY, (0, (4, 1.5, 1, 1.5))),
                                      ("time", "Time", GREEN, "--"),
                                      ("both", "Joint", RED, "-")):
        m = cfg["m_" + key]
        np.testing.assert_allclose(lib[key].sum()**2 / (lib[key]**2).sum(), m)
        y = weights[key + "_pct"]
        np.testing.assert_allclose(y.sum(), 100)
        ax.plot(weights.day, y, color=colour, ls=style, lw=.87,
                label=rf"{desc}, $m = {m:.1f}$")
    ax.set(title="(c) Daily weights", xlabel="Library day",
           ylabel="Weight (%)", xlim=(0, 110), ylim=(-.15, 9.4),
           xticks=np.arange(0, 101, 20), yticks=np.arange(0, 9, 2))
    ax.legend(loc="upper left", borderpad=.12, labelspacing=.15)

    ax = axes[1, 1]
    ax.axvline(observed, color=".25", ls=":", lw=.8)
    ax.text(observed+.018, .07, "Observed", fontsize=8.2, rotation=90, va="bottom")
    for key, label, colour, style in (("G", r"Global $G$", SKY, "-"),
                                       ("J", r"Joint $J$", GREEN, "-."),
                                       ("Jr", r"Joint MA $J_r$", RED, "--")):
        np.testing.assert_allclose(cdf[key].iloc[0], fits.loc[key, "pi"])
        # Include the discontinuity at zero even when it is smaller than a point.
        ax.plot(np.r_[0, cdf.z], np.r_[0, cdf[key]], lw=1.05, color=colour,
                ls=style, label=label)
    ax.set(title="(d) One-day forecast", xlabel="Next-day relative abundance",
           ylabel="Predictive CDF", xlim=(-.01, 1.01), ylim=(-.035, 1.045),
           xticks=np.linspace(0, 1, 6), yticks=np.linspace(0, 1, 6))
    ax.legend(loc="upper left")
    return fig


def omitted(root):
    """The same axes in both panels allow direct comparisons under law M."""
    x = read(root, "2_coordenadas").query("law == 'M'")
    fig, axes = plt.subplots(1, 2, figsize=(WIDTH, 2.38), sharex=True, sharey=True)
    fig.subplots_adjust(left=.102, right=.985, top=.91, bottom=.174, wspace=.12)
    for ax, model, title in zip(axes, ("L", "Lr"),
                               (r"(a) State only, $L$", r"(b) State and residual, $L_r$")):
        data = x[x.local == model]
        assert len(data) == data.panel.nunique() == 32
        special = (data.x_vs_G_pct < 0) & (data.y_vs_Gr_pct > 0)
        np.testing.assert_array_equal(special, data.upper_left)
        ax.axhline(0, color="black", lw=.6)
        ax.axvline(0, color=".35", lw=.65, ls=":")
        for group, marker, face, edge, size in (
            (~special, "o", "none", BLUE, 14), (special, "^", OCHRE, OCHRE, 18)
        ):
            points = data[group]
            ax.scatter(points.x_vs_G_pct, points.y_vs_Gr_pct, marker=marker,
                       s=size, facecolor=face, edgecolor=edge, lw=.8, zorder=3)
        ax.set(title=title, xlim=(-9, 13), ylim=(-6, 15),
               xticks=np.arange(-8, 13, 4), yticks=np.arange(-4, 13, 4))
    axes[0].set_ylabel("CRPS change vs global ARMA (%)")
    fig.supxlabel("CRPS change vs global AR (%)", x=.545, y=.005, fontsize=8.5)
    return fig


def micro_effects(root):
    """Horizontal boxes, individual observations and exact, unshifted CRPS changes."""
    series = read(root, "3_series", english=True)
    checks = read(root, "3_contrastes").dropna(subset=["original_row"])
    labels = series.groupby("row", sort=True).comparison.first().replace({
        "State in the classical S-map": "S-map vs linear",
        "Time in ZIB–AR": r"Time ($T$ vs $G$)",
        "State after time": r"State ($J$ vs $T$)",
        "MA in the global model": r"MA ($G_r$ vs $G$)",
        "MA in the local model": r"MA ($J_r$ vs $J$)",
        "State after time and MA": r"State ($J_r$ vs $T_r$)",
        "Local MA vs classical S-map": r"$J_r$ vs S-map",
    })
    fig, axes = plt.subplots(1, 3, figsize=(WIDTH, 3.25), sharex=True, sharey=True)
    fig.subplots_adjust(left=.224, right=.987, top=.93, bottom=.14, wspace=.15)
    for ax, panel, days in zip(axes, "abc", (1, 3, 7)):
        ax.set_title(f"({panel}) {days} " + ("day" if days == 1 else "days"))
        ax.set_xscale("symlog", linthresh=10, linscale=.62)
        ax.set(xlim=(-80, 150), ylim=(len(labels)+.55, .45))
        ax.set_xticks([-40, 0, 40])
        ax.xaxis.set_major_formatter(ScalarFormatter())
        ax.xaxis.set_minor_locator(NullLocator())
        ax.set_yticks(labels.index, labels.values, fontsize=8.3)
        ax.axvline(0, color=".25", lw=.6, zorder=1)
        for row in labels.index:
            data = series[(series.days == days) & (series.row == row)].sort_values("series")
            ref = checks[(checks.days == days) & (checks.original_row == row)]
            assert len(ref) == 1
            ref = ref.iloc[0]
            assert (data["first"] == ref["first"]).all() and (data.second == ref.second).all()
            assert len(data) == data.series.nunique() == ref.n_series == 45
            values = data.change_pct.to_numpy()
            lo, med, hi = np.quantile(values, [.25, .50, .75])
            np.testing.assert_allclose([lo, med, hi], [ref.q25, ref.median_pct, ref.q75],
                                       atol=1e-13, rtol=1e-10)
            colour = BLUE if med < 0 else OCHRE
            # Each series has the same vertical offset throughout. Never jitter x.
            offset = .46 * (((np.arange(len(values)) * 17) % len(values)) /
                            (len(values) - 1) - .5)
            ax.barh(row, hi - lo, left=lo, height=.57, color=colour, alpha=.25, zorder=2)
            ax.scatter(values, row + offset, marker="o" if med < 0 else "^",
                       color=colour, s=3.2 if med < 0 else 5, alpha=.82,
                       linewidths=0, zorder=3)
            ax.vlines(med, row-.29, row+.29, colors="black", lw=1.05, zorder=4)
    fig.supxlabel("Change in mean CRPS by target series (%)", y=.005, fontsize=8.7)
    return fig


def render(root, out):
    out.mkdir(parents=True, exist_ok=True)
    with plt.rc_context(STYLE):
        save(neighbourhood(root), out, "neighbourhood")
        save(omitted(root), out, "omitted")
        save(micro_effects(root), out, "micro_effects")


if __name__ == "__main__":
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("replica", type=Path)
    cli.add_argument("out", type=Path)
    args = cli.parse_args()
    render(args.replica, args.out)
