"""Redesigned figures for "Local-likelihood S-maps for proportions" (Ramalho and Rodrigues).

Reads only the plot-ready CSV files exported with the ARMA-EDM revision (figuras/dados and
figures/data). No model is refitted. Every figure is drawn at its final printed width
(text width 156 mm), so the font sizes below are the sizes on the page.

Usage:  python redesign.py --data DIR_WITH_figuras_dados --out OUTPUT_DIR
"""

from pathlib import Path
import argparse
import glob

import numpy as np
import pandas as pd
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from matplotlib.lines import Line2D
from matplotlib.patches import FancyBboxPatch, Rectangle
from matplotlib.ticker import PercentFormatter, MultipleLocator, FuncFormatter

HERE = Path(__file__).resolve().parent

# --- fonts: Latin Modern (the article's typeface), embedded as TrueType -------------------
for p in glob.glob(str(HERE / "fonts" / "lmtt_*.ttf")):
    fm.fontManager.addfont(p)

MM = 1 / 25.4
TEXTW = 156 * MM  # usable text width of the article

# --- colour roles (validated: blue/orange/green pass all-pairs CVD and 3:1 contrast) -------
INK = "#1a1a1a"      # primary text
INK2 = "#555555"     # secondary text
AXIS = "#8f8f8f"     # spines, ticks
GRID = "#e9e9e9"     # gridlines
STATE = "#1b64be"    # state weights (theta > 0): L
TIME = "#d9581a"     # calendar weights (H finite): T
RESID = "#008a6e"    # residual input (MA)
BOTH = "#1d2b4f"     # state and calendar together: J
GLOB = "#7a7a7a"     # global fit: G
MODEL = {"G": GLOB, "T": TIME, "L": STATE, "J": BOTH}

plt.rcParams.update(
    {
        "font.family": "LMRomanTT",
        "mathtext.fontset": "cm",
        "font.size": 8,
        "axes.titlesize": 8.5,
        "axes.labelsize": 8,
        "xtick.labelsize": 7.5,
        "ytick.labelsize": 7.5,
        "legend.fontsize": 7.5,
        "axes.edgecolor": AXIS,
        "axes.labelcolor": INK,
        "axes.linewidth": 0.6,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "xtick.color": AXIS,
        "ytick.color": AXIS,
        "xtick.labelcolor": INK2,
        "ytick.labelcolor": INK2,
        "xtick.major.width": 0.6,
        "ytick.major.width": 0.6,
        "xtick.major.size": 2.5,
        "ytick.major.size": 2.5,
        "text.color": INK,
        "legend.frameon": False,
        "pdf.fonttype": 42,
        "savefig.dpi": 300,
    }
)


def panel_title(ax, letter, text, x=0.0, y=1.04):
    ax.text(x, y, rf"$\mathbf{{{letter}}}$" + "  " + text, transform=ax.transAxes,
            ha="left", va="bottom", fontsize=8.5, color=INK)


def grid_y(ax):
    ax.grid(axis="y", color=GRID, lw=0.6, zorder=0)
    ax.set_axisbelow(True)


def save(fig, out, name):
    out.mkdir(parents=True, exist_ok=True)
    fig.savefig(out / f"{name}.pdf", bbox_inches="tight", pad_inches=0.02)
    fig.savefig(out / f"{name}.png", bbox_inches="tight", pad_inches=0.02, dpi=200)
    plt.close(fig)
    print("wrote", name)


# =========================================================================================
# 0. The design space as a cube
# =========================================================================================
def cube(data, out):
    V = pd.read_csv(data / "0_vertices.csv")
    E = pd.read_csv(data / "0_arestas.csv")
    ex, ey = np.array([4.2, 0.0]), np.array([0.0, 2.2])      # time, state
    ez = np.array([1.75, 1.15])                               # residual (oblique)
    pos = {r.procedure: r.time * ex + r.state * ey + r.residual * ez for r in V.itertuples()}
    desc = {
        "G": "global AR", "Gr": "global ARMA", "T": "time-weighted AR",
        "Tr": "time-weighted ARMA", "L": "S-map, beta or ZIB", "Lr": "S-map + residual",
        "J": "state + time", "Jr": "state + time + residual",
    }
    lab = {"G": "G", "Gr": "G_r", "T": "T", "Tr": "T_r", "L": "L", "Lr": "L_r", "J": "J",
           "Jr": "J_r"}
    col = {"time": TIME, "state": STATE, "residual": RESID}
    fig, ax = plt.subplots(figsize=(TEXTW * 0.9, 3.35))
    ax.set_aspect("equal")
    ax.axis("off")
    for r in E.itertuples():
        a, b = pos[r.first], pos[r.second]
        main = bool(r.in_original_table_3)
        ax.plot([a[0], b[0]], [a[1], b[1]], color=col[r.axis], lw=2.6 if main else 1.1,
                solid_capstyle="round", zorder=2, ls="-" if main else (0, (4, 2.2)))
    a, b = pos["L"], pos["Gr"]
    ax.plot([a[0], b[0]], [a[1], b[1]], color=INK2, lw=0.9, ls=(0, (1, 2)), zorder=1)
    ax.text(0.1, 1.55, r"$L$ vs $G_r$", fontsize=6.8, color=INK2, ha="left",
            va="center", zorder=5)
    bw, bh = 1.95, 0.62
    for k, p in pos.items():
        ax.add_patch(FancyBboxPatch((p[0] - bw / 2, p[1] - bh / 2), bw, bh,
                                    boxstyle="round,pad=0.0,rounding_size=0.1",
                                    fc="white", ec=INK, lw=0.8, zorder=4))
        ax.text(p[0], p[1] + 0.12, rf"${lab[k]}$", ha="center", va="center", fontsize=10,
                zorder=5)
        ax.text(p[0], p[1] - 0.15, desc[k], ha="center", va="center", fontsize=6.4,
                color=INK2, zorder=5)
    # arrows naming the axes, outside the cube
    def arrow(p0, p1, c, text, off, ha):
        ax.annotate("", xy=p1, xytext=p0, arrowprops=dict(arrowstyle="-|>", color=c, lw=1.0,
                                                           mutation_scale=7))
        m = (np.array(p0) + np.array(p1)) / 2 + np.array(off)
        ax.text(m[0], m[1], text, color=INK, fontsize=7.3, ha=ha, va="center")
    arrow((0.95, -0.72), (3.25, -0.72), TIME, r"calendar weights ($H<\infty$)", (0, -0.24),
          "center")
    arrow((-1.15, 0.45), (-1.15, 1.75), STATE, "state\nweights\n" + r"($\theta>0$)",
          (-0.12, 0), "right")
    arrow((5.25, -0.2), (6.1, 0.36), RESID, "past forecast\nerror (MA input)", (0.18, -0.12),
          "left")
    h = [Line2D([], [], color=INK, lw=2.6), Line2D([], [], color=INK, lw=1.1, ls=(0, (4, 2.2))),
         Line2D([], [], color=INK2, lw=0.9, ls=(0, (1, 2)))]
    ax.legend(h, ["contrast listed in Table 3", "other edge", "diagonal (Table 6)"],
              loc="lower right", bbox_to_anchor=(1.0, -0.06), fontsize=7, ncol=1,
              handlelength=2.4)
    ax.set_xlim(-2.4, 7.4)
    ax.set_ylim(-1.25, 3.75)
    save(fig, out, "models")


# =========================================================================================
# 1. One measured microbial forecast
# =========================================================================================
def neighbourhood(data, out):
    S = pd.read_csv(data / "1_serie_alvo.csv")
    P = pd.read_csv(data / "1_previsoes.csv").set_index("model")
    C = pd.read_csv(data / "1_cdf.csv")
    W = pd.read_csv(data / "1_pesos_diarios_Jr.csv")
    B = pd.read_csv(data / "1_biblioteca.csv")
    B = B[B.model == "Jr"]
    issue, target = int(S.loc[S.issue, "day"].iloc[0]), int(S.loc[S.target, "day"].iloc[0])
    obs = float(P.loc["G", "observed"])
    jr = P.loc["Jr"]
    theta, H, E, tau = float(jr.theta), float(jr.H), int(jr.E), int(jr.tau)

    fig = plt.figure(figsize=(TEXTW, 4.55))
    gs = fig.add_gridspec(2, 2, hspace=0.62, wspace=0.28, left=0.07, right=0.99,
                          bottom=0.09, top=0.93)

    # ---- A: history up to the issue, with delay coordinates -------------------------------
    ax = fig.add_subplot(gs[0, 0])
    h = S[S.day <= issue].copy()
    y = h.abundance.where(h.measured == 1)
    ax.plot(h.day, y, color=INK2, lw=1.0, zorder=2)
    zero = h[(h.measured == 1) & (h.abundance == 0)]
    ax.plot(zero.day, zero.abundance, ls="none", marker="o", ms=2.0, color=INK2, zorder=3)
    miss = h[h.measured == 0]
    for d in miss.day:
        ax.axvspan(d - 0.5, d + 0.5, color="#d9d9d9", lw=0, zorder=1)
    lag = h[h.highlighted == 1].sort_values("day", ascending=False)
    names = [r"$a_t$", r"$a_{t-2}$", r"$a_{t-4}$"]
    for (d, v), nm in zip(zip(lag.day, lag.abundance), names):
        ax.plot(d, v, marker="o", ms=4.6, color=BOTH, zorder=4)
        ax.text(d - 0.6, v + 0.07, nm, ha="right", va="bottom", fontsize=7.5)
    ax.plot(target, obs, marker="*", ms=7, mfc="white", mec=INK, mew=0.8, zorder=4)
    ax.text(target + 1.3, obs, f"day {target}\n(target)", fontsize=6.8, color=INK2,
            ha="left", va="center")
    ax.axvline(issue, color=AXIS, lw=0.6, ls=(0, (2, 2)), zorder=1)
    ax.text(issue - 0.8, 0.03, f"issue, day {issue}", rotation=90, ha="right", va="bottom",
            fontsize=7, color=INK2)
    ax.set_xlim(0.5, target + 8.5)
    ax.set_ylim(-0.03, 1.02)
    ax.yaxis.set_major_formatter(PercentFormatter(1.0, decimals=0))
    ax.set_xlabel("Day of the experiment")
    ax.set_ylabel("Relative abundance")
    grid_y(ax)
    ax.text(0.03, 0.55, "zeros: points on the axis\nmissing samples: grey bands",
            transform=ax.transAxes, fontsize=6.8, color=INK2, va="top")
    panel_title(ax, "A", rf"Delay coordinates ($E={E}$, $\tau={tau}$ days)")

    # ---- B: state kernel with the distribution of library distances ----------------------
    ax = fig.add_subplot(gs[0, 1])
    d = np.linspace(0, 3.3, 300)
    ax.plot(d, np.exp(-2 * theta * d), color=STATE, lw=1.6, zorder=3)
    rd = B.relative_distance.to_numpy()
    ax.plot(rd, np.full_like(rd, -0.045), ls="none", marker="|", ms=4, mew=0.4,
            color=STATE, alpha=0.35, zorder=2)
    ax.axvline(1.0, color=AXIS, lw=0.6, ls=(0, (2, 2)))
    ax.text(1.04, 0.86, "mean distance", fontsize=7, color=INK2, va="center")
    ax.text(2.0, 0.42, rf"$\exp(-2\theta d_i/\bar d)$, $\theta={theta:.2f}$",
            fontsize=7.5, color=INK, ha="left")
    ax.text(3.28, 0.035, f"{len(rd)} library rows", fontsize=7, color=INK2, ha="right",
            va="bottom")
    ax.set_xlim(0, 3.3)
    ax.set_ylim(-0.09, 1.04)
    ax.set_xlabel(r"Distance to the query state / mean distance, $d_i/\bar d$")
    ax.set_ylabel("State weight")
    grid_y(ax)
    panel_title(ax, "B", "State kernel")

    # ---- C: daily weight shares, three stacked strips ------------------------------------
    sub = gs[1, 0].subgridspec(3, 1, hspace=0.18)
    m = {"state_pct": "m_state", "time_pct": "m_time", "both_pct": "m_both"}
    S1 = pd.read_csv(data.parent.parent / "figures" / "data" / "1_settings.csv").iloc[0]
    rows = [("state_pct", STATE, "state only", float(S1.m_state)),
            ("time_pct", TIME, f"calendar only ($H={H:.0f}$ d)", float(S1.m_time)),
            ("both_pct", BOTH, r"both ($J_r$)", float(S1.m_both))]
    ymax = max(W[c].max() for c, *_ in rows) * 1.12
    for i, (c, colr, name, mm) in enumerate(rows):
        a = fig.add_subplot(sub[i])
        a.bar(W.day, W[c], width=1.0, color=colr, lw=0, zorder=2)
        a.axvline(issue, color=AXIS, lw=0.6, ls=(0, (2, 2)), zorder=1)
        a.set_ylim(0, ymax)
        a.set_xlim(0.5, 110.5)
        a.yaxis.set_major_locator(MultipleLocator(2))
        a.text(0.015, 0.92, f"{name}, $m={mm:.0f}$", transform=a.transAxes, fontsize=7.2,
               va="top", ha="left")
        grid_y(a)
        if i < 2:
            a.tick_params(labelbottom=False)
        else:
            a.set_xlabel("Day of the library target")
        if i == 1:
            a.set_ylabel("Share of weight (%)")
        if i == 0:
            panel_title(a, "C", "Library weight by day (seven replicates pooled)", y=1.12)

    # ---- D: predictive CDFs (positive part) and the point mass at zero ------------------
    sub = gs[1, 1].subgridspec(1, 2, width_ratios=[3.3, 1], wspace=0.42)
    ax = fig.add_subplot(sub[0])
    styles = {"G": (GLOB, "-", 1.3), "J": (BOTH, "-", 1.3), "Jr": (RESID, (0, (4, 1.6)), 1.5)}
    lbl = {"G": "$G$", "J": "$J$", "Jr": "$J_r$"}
    z = C.z.to_numpy()
    for k, (colr, ls, lw) in styles.items():
        ax.plot(z, C[k].to_numpy(), color=colr, ls=ls, lw=lw, zorder=3,
                label=f"{lbl[k]}  {P.loc[k, 'crps']:.3f}")
    ax.axvline(obs, color=INK, lw=0.6, ls=(0, (2, 2)), zorder=2)
    ax.text(obs - 0.012, 0.03, "observed", fontsize=6.8, color=INK2, rotation=90,
            va="bottom", ha="right")
    ax.set_xlim(0.45, 1.0)
    ax.set_ylim(0, 1.02)
    ax.set_xlabel(f"Abundance on day {target}")
    ax.set_ylabel("Predictive CDF")
    grid_y(ax)
    ax.legend(loc="lower right", bbox_to_anchor=(1.0, 0.02), fontsize=7, handlelength=1.6,
              borderaxespad=0.1, title="CRPS", title_fontsize=7, handletextpad=0.4)
    panel_title(ax, "D", "Predictive distributions", y=1.04)
    axj = fig.add_subplot(sub[1])
    for i, k in enumerate(["G", "J", "Jr"]):
        colr, ls, lw = styles[k]
        pi = float(P.loc[k, "pi"])
        axj.bar(i, pi, width=0.55, color=colr, lw=0)
    axj.set_xticks([0, 1, 2], ["$G$", "$J$", "$J_r$"])
    axj.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v * 100:.2f}"))
    axj.yaxis.set_major_locator(MultipleLocator(0.0005))
    axj.set_ylim(0, 0.0013)
    axj.set_ylabel(r"Jump at zero, $\hat\pi$ (%)", labelpad=2)
    grid_y(axj)
    save(fig, out, "neighbourhood")


# =========================================================================================
# 2. Simulation M: local fits against two global benchmarks
# =========================================================================================
def omitted(data, out):
    D = pd.read_csv(data / "2_coordenadas.csv")
    D = D[D.law == "M"]
    M = pd.read_csv(data / "2_medias_ep.csv")
    M = M[M.law == "M"]
    lim_lo = min(D.x_vs_G_pct.min(), D.y_vs_Gr_pct.min()) - 0.8
    lim_hi = max(D.x_vs_G_pct.max(), D.y_vs_Gr_pct.max()) + 0.8
    fig, axes = plt.subplots(1, 2, figsize=(TEXTW, 2.95), sharex=True, sharey=True)
    for ax, (loc, letter, title) in zip(axes, [("L", "A", "State weights, $L$"),
                                               ("Lr", "B", "State weights and residual, $L_r$")]):
        d = D[D.local == loc]
        x, y = d.x_vs_G_pct.to_numpy(), d.y_vs_Gr_pct.to_numpy()
        ul = d.upper_left.to_numpy() == 1
        ax.axhline(0, color=AXIS, lw=0.7, zorder=1)
        ax.axvline(0, color=AXIS, lw=0.7, zorder=1)
        ax.add_patch(Rectangle((lim_lo, 0), -lim_lo, lim_hi, color="#f6efe9", lw=0, zorder=0))
        ax.scatter(x[~ul], y[~ul], s=16, facecolor="white", edgecolor=INK2, lw=0.7, zorder=3,
                   label="other outcome")
        ax.scatter(x[ul], y[ul], s=20, marker="^", color=TIME, lw=0, zorder=4,
                   label="beats global AR, loses to global ARMA")
        mx = M[(M.local == loc) & (M.reference == "G")].iloc[0]
        my = M[(M.local == loc) & (M.reference == "Gr")].iloc[0]
        ax.errorbar(mx.mean_panel_pct, my.mean_panel_pct, xerr=mx.se_panel_pct,
                    yerr=my.se_panel_pct, color=INK, lw=1.0, capsize=2, zorder=5,
                    marker="s", ms=3, mfc=INK, label="mean $\\pm$ s.e. over 32 panels")
        # quadrant counts
        q = {"UL": ((x < 0) & (y > 0)).sum(), "UR": ((x > 0) & (y > 0)).sum(),
             "LL": ((x < 0) & (y < 0)).sum(), "LR": ((x > 0) & (y < 0)).sum()}
        ties = int(((x == 0) | (y == 0)).sum())
        pad = 0.35
        ax.text(lim_lo + pad, lim_hi - pad, f"{q['UL']} panels", ha="left", va="top",
                fontsize=7, color=INK2)
        ax.text(lim_hi - pad, lim_hi - pad, f"{q['UR']}", ha="right", va="top", fontsize=7,
                color=INK2)
        ax.text(lim_lo + pad, lim_lo + pad, f"{q['LL']}", ha="left", va="bottom", fontsize=7,
                color=INK2)
        ax.text(lim_hi - pad, lim_lo + pad, f"{q['LR']}" + (f"  (on an axis: {ties})" if ties else ""),
                ha="right", va="bottom", fontsize=7, color=INK2)
        ax.set_xlim(lim_lo, lim_hi)
        ax.set_ylim(lim_lo, lim_hi)
        ax.set_aspect("equal")
        ax.set_xlabel("Change in mean CRPS vs global AR, $G$ (%)")
        ax.grid(color=GRID, lw=0.5, zorder=0)
        ax.set_axisbelow(True)
        panel_title(ax, letter, title)
    axes[0].set_ylabel("Change vs global ARMA, $G_r$ (%)")
    h, l = axes[0].get_legend_handles_labels()
    fig.legend(h, l, loc="lower center", ncol=3, bbox_to_anchor=(0.53, -0.04),
               fontsize=7.5, handletextpad=0.4, columnspacing=1.4)
    fig.subplots_adjust(left=0.08, right=0.99, top=0.9, bottom=0.25, wspace=0.12)
    save(fig, out, "omitted")


# =========================================================================================
# 3. Microbial contrasts grouped by component, with every series shown
# =========================================================================================
def micro_effects(data, out):
    C = pd.read_csv(data / "3_contrastes.csv")
    Sx = pd.read_csv(data.parent.parent / "figures" / "data" / "3_series.csv")
    rows = [  # (original_row, label, component)
        (1, "State in the classical S-map", "state"),
        (3, r"State after time ($J$ vs $T$)", "state"),
        (6, r"State after time and MA ($J_r$ vs $T_r$)", "state"),
        (2, r"Time in ZIB–AR ($T$ vs $G$)", "time"),
        (4, r"MA in the global model ($G_r$ vs $G$)", "residual"),
        (5, r"MA in the local model ($J_r$ vs $J$)", "residual"),
        (7, r"$J_r$ vs classical S-map", "benchmark"),
    ]
    groups = {"state": ("State weights", STATE), "time": ("Calendar weights", TIME),
              "residual": ("Residual input (MA)", RESID), "benchmark": ("Benchmark", BOTH)}
    ypos, gy, y = [], {}, 0.0
    order = ["state", "time", "residual", "benchmark"]
    for g in order:
        gy[g] = y
        y += 0.55
        for r in rows:
            if r[2] == g:
                ypos.append((r, y))
                y += 1.0
        y += 0.25
    ymax = y
    days = [1, 3, 7]
    fig, axes = plt.subplots(1, 3, figsize=(TEXTW, 3.7), sharey=True)
    lo = Sx.change_pct.min() - 1
    hi = Sx.change_pct.max() + 1
    rng = np.random.default_rng(20261218)
    for ax, h in zip(axes, days):
        ax.patch.set_alpha(0)
        ax.axvline(0, color=AXIS, lw=0.7, zorder=1)
        for (orow, label, comp), yy in ypos:
            c = C[(C.days == h) & (C.original_row == orow)].iloc[0]
            s = Sx[(Sx.days == h) & (Sx.row == orow)].change_pct.to_numpy()
            jit = rng.uniform(-0.17, 0.17, len(s))
            sc = s
            ax.scatter(sc, yy + jit, s=3.5, color=groups[comp][1], alpha=0.28, lw=0, zorder=2)
            ax.plot([c.q25, c.q75], [yy, yy], color=groups[comp][1], lw=2.2,
                    solid_capstyle="butt", zorder=3)
            neg = c.median_pct < 0
            ax.plot(c.median_pct, yy, marker="o", ms=4.6, mfc=groups[comp][1] if neg else "white",
                    mec=groups[comp][1], mew=1.1, zorder=4)
            ax.text(hi + (hi - lo) * 0.03, yy, f"{int(c.W)}", fontsize=7, va="center",
                    ha="left", color=INK)
        ax.set_xlim(lo - 1, hi + (hi - lo) * 0.13)
        ax.set_title(f"{h} day" + ("s" if h > 1 else ""), fontsize=8.5, loc="left", pad=3)
        ax.text(hi + (hi - lo) * 0.03, gy["state"] + 0.12, "W/45", fontsize=7, ha="left", va="center",
                color=INK2, style="italic")
        ax.grid(axis="x", color=GRID, lw=0.5, zorder=0)
        ax.set_axisbelow(True)
        ax.spines["left"].set_visible(False)
        ax.tick_params(axis="y", length=0)
    axes[0].set_ylim(ymax, -0.35)
    axes[0].set_yticks([yy for _, yy in ypos], [r[1] for r, _ in ypos])
    axes[0].tick_params(axis="y", labelcolor=INK)
    for g in order:
        axes[0].text(-0.03, gy[g] + 0.12, groups[g][0], transform=axes[0].get_yaxis_transform(),
                     ha="right", va="center", fontsize=7.6, fontweight="bold", color=INK)

    fig.supxlabel("Change in mean CRPS within series (%), first vs second procedure",
                  fontsize=8, y=0.015)
    fig.subplots_adjust(left=0.33, right=0.995, top=0.93, bottom=0.13, wspace=0.1)
    save(fig, out, "micro_effects")


# =========================================================================================
# 4. Stored energy: CRPS relative to the global AR at four horizons
# =========================================================================================
def energy(data, out):
    R = pd.read_csv(data / "4_resumo.csv")
    W = pd.read_csv(data.parent.parent / "energia" / "contrasts.csv")
    hz = [(1, "month", "1 month (93 targets)"), (7, "day", "7 days (405)"),
          (30, "day", "30 days (401)"), (60, "day", "60 days (397)")]
    procs = [("G", "$G$ global AR", GLOB, "o", True), ("T", "$T$ time", TIME, "o", True),
             ("L", "$L$ state", STATE, "o", True), ("J", "$J$ state + time", BOTH, "o", True),
             ("Gr", "$G_r$ global ARMA", GLOB, "o", False),
             ("Tr", "$T_r$ time + MA", TIME, "o", False),
             ("Lr", "$L_r$ state + MA", STATE, "o", False),
             ("Jr", "$J_r$ state + time + MA", BOTH, "o", False),
             ("classical", "classical S-map", INK, "x", True),
             ("BARMA_21", r"seasonal $\beta$ARMA(2,1)", RESID, "D", True)]
    fig = plt.figure(figsize=(TEXTW, 5.3))
    gs = fig.add_gridspec(2, 4, height_ratios=[1.8, 1], hspace=0.5, wspace=0.12,
                          left=0.2, right=0.995, top=0.94, bottom=0.08)
    yy = {p[0]: i for i, p in enumerate(procs)}
    axes = [fig.add_subplot(gs[0, i]) for i in range(4)]
    for ax, (h, unit, title) in zip(axes, hz):
        r = R[(R.h == h) & (R.unit == unit)].set_index("display")
        ax.patch.set_alpha(0)
        ax.axhspan(3.5, 7.5, color="#f4f4f4", lw=0, zorder=0)
        ax.axvline(0, color=AXIS, lw=0.7, zorder=1)
        vals = [float(r.loc[k, "change_vs_G_pct"]) for k, *_ in procs if k in r.index]
        span = max(abs(min(vals)), abs(max(vals)), 2.0)
        for key, name, colr, mk, filled in procs:
            if key not in r.index:
                continue
            v = float(r.loc[key, "change_vs_G_pct"])
            ax.plot([0, v], [yy[key], yy[key]], color=colr, lw=0.6, alpha=0.5, zorder=2)
            if mk == "x":
                ax.plot(v, yy[key], marker="x", ms=4.5, mew=1.1, color=colr, zorder=3)
            else:
                ax.plot(v, yy[key], marker=mk, ms=4.6 if mk == "o" else 4.2,
                        mfc=colr if filled else "white", mec=colr, mew=1.1, zorder=3, ls="none")
            off = 0.07 * span
            ax.text(v + off if v >= 0 else v - off, yy[key], f"{v:+.1f}", fontsize=6.3,
                    va="center", ha="left" if v >= 0 else "right", color=INK2)
        ax.set_xlim(min(min(vals), 0) - 0.35 * span, max(max(vals), 0) + 0.35 * span)
        ax.set_title(title, fontsize=8.5, loc="left", pad=3)
        ax.grid(axis="x", color=GRID, lw=0.5, zorder=0)
        ax.set_axisbelow(True)
        ax.spines["left"].set_visible(False)
        ax.tick_params(axis="y", length=0)
        ax.set_ylim(len(procs) + 0.15, -0.6)
        if ax is axes[0]:
            ax.set_yticks(range(len(procs)), [p[1] for p in procs])
            ax.tick_params(axis="y", labelcolor=INK)
            sm = float(r.loc["L", "mean_crps_pp"])
            ba = float(r.loc["BARMA_21", "mean_crps_pp"])
            ax.text(float(r.loc["BARMA_21", "change_vs_G_pct"]), yy["BARMA_21"] + 0.62,
                    f"{100 * (ba / sm - 1):.2f}% vs best S-map",
                    fontsize=6.3, color=INK2, ha="left", va="center")
        else:
            ax.set_yticks(range(len(procs)), [""] * len(procs))
    axes[0].text(0.0, 1.13, r"$\mathbf{A}$" + "  Test years 2019\u20132026 (validation in 2018)",
                 transform=axes[0].transAxes, fontsize=8.5, ha="left", va="bottom")
    y0 = axes[0].get_position().y0
    fig.text(0.6, y0 - 0.045, r"Change in mean test CRPS relative to $G$ (%)", ha="center",
             va="top", fontsize=8)
    # ---- B: the same daily search validated on other windows ---------------------------
    B = W[W.family == "B"]
    wins = ["2015-2015", "2016-2016", "2017-2017", "2018-2018", "2015-2018"]
    wlab = {"2015-2015": "2015", "2016-2016": "2016", "2017-2017": "2017",
            "2018-2018": "2018 (main)", "2015-2018": "2015\u20132018"}
    axb = [fig.add_subplot(gs[1, i + 1]) for i in range(3)]
    mk = {"T": (TIME, "o"), "L": (STATE, "o"), "J": (BOTH, "D")}
    for ax, h in zip(axb, [7, 30, 60]):
        ax.axvline(0, color=AXIS, lw=0.7, zorder=1)
        for j, w in enumerate(wins):
            ax.axhline(j, color=GRID, lw=0.5, zorder=0)
            for k, (c, m) in mk.items():
                v = float(B[(B.window == w) & (B.h == h) & (B.model == k)].delta.iloc[0])
                ax.plot(v, j + {"T": -0.2, "L": 0.0, "J": 0.2}[k], marker=m, ms=3.8 if m == "o" else 3.4,
                        color=c, ls="none", zorder=3)
        ax.set_ylim(len(wins) - 0.5, -0.5)
        ax.set_title(f"{h} days", fontsize=8.5, loc="left", pad=3)
        ax.spines["left"].set_visible(False)
        ax.tick_params(axis="y", length=0)
        ax.grid(axis="x", color=GRID, lw=0.5, zorder=0)
        ax.set_axisbelow(True)
        if ax is axb[0]:
            ax.set_yticks(range(len(wins)), [wlab[w] for w in wins])
            ax.tick_params(axis="y", labelcolor=INK)
            ax.text(-0.42, 1.18, r"$\mathbf{B}$" + "  Same daily search, other validation windows",
                    transform=ax.transAxes, fontsize=8.5, ha="left", va="bottom")
        else:
            ax.set_yticks(range(len(wins)), [""] * len(wins))
    hl = [Line2D([], [], marker="o", color=TIME, ls="none", ms=3.8, label="$T$"),
          Line2D([], [], marker="o", color=STATE, ls="none", ms=3.8, label="$L$"),
          Line2D([], [], marker="D", color=BOTH, ls="none", ms=3.4, label="$J$")]
    fig.legend(handles=hl, loc="lower left", bbox_to_anchor=(0.02, 0.1), fontsize=7.5,
               title="change vs $G$ of\nthe same window", title_fontsize=7, ncol=1)
    fig.text(0.6, 0.005, "Change in mean test CRPS relative to $G$ of the same window (%)",
             ha="center", fontsize=8)
    save(fig, out, "energy")


# =========================================================================================
# 5. Supplementary: Kish size over (theta, H)
# =========================================================================================
def support(data, out):
    A = pd.read_csv(data / "1_m_theta_H.csv")
    E4 = pd.read_csv(data / "4_m_theta_H.csv")
    fig, axes = plt.subplots(1, 2, figsize=(TEXTW, 2.6))
    # microbial query: m against theta for several half-lives
    ax = axes[0]
    Hs = [h for h in [2.0, 5.0, 10.0, 20.0, 50.0] if h in set(A.H)]
    shades = plt.cm.Greys(np.linspace(0.35, 0.85, len(Hs)))
    for hcol, Hh in zip(shades, Hs):
        a = A[A.H == Hh].sort_values("theta")
        ax.plot(a.theta, a.m, color=hcol, lw=1.1, label=f"$H={Hh:.0f}$ d")
    inf = A[np.isinf(A.H)].sort_values("theta") if np.isinf(A.H).any() else None
    if inf is not None and len(inf):
        ax.plot(inf.theta, inf.m, color=STATE, lw=1.4, label=r"$H=\infty$")
    sel = A[A.selected.notna()]
    for r in sel.itertuples():
        ax.plot(r.theta, r.m, marker="o", ms=4, mfc="white", mec=INK, mew=0.9, zorder=5)
        ax.annotate(f"${r.selected[0]}_{{{r.selected[1:]}}}$" if len(r.selected) > 1 else f"${r.selected}$",
                    (r.theta, r.m), xytext=(4, 4), textcoords="offset points", fontsize=7)
    ax.set_yscale("log")
    ax.set_yticks([20, 50, 100, 200, 500], ["20", "50", "100", "200", "500"])
    ax.yaxis.set_minor_formatter(FuncFormatter(lambda v, _: ""))
    ax.set_xlabel(r"State localisation $\theta$")
    ax.set_ylabel("Kish size $m$")
    ax.legend(fontsize=6.5, ncol=2, handlelength=1.5)
    grid_y(ax)
    panel_title(ax, "A", "Microbial query of the illustrated forecast")
    ax = axes[1]
    for (h, colr) in zip(sorted(E4.h.unique()), ["#9dc8f7", "#519ced", "#1b64be", "#0e3d7e"]):
        e = E4[E4.h == h]
        Hmin = sorted(e.H.unique())
        for Hh, ls in zip(Hmin[:2], ["-", (0, (3, 1.5))]):
            ee = e[e.H == Hh].sort_values("theta")
            unit = ee.time_unit.iloc[0]
            ax.plot(ee.theta, ee.m, color=colr, lw=1.1, ls=ls,
                    label=f"h={h} {unit[:1]}, H={'∞' if np.isinf(Hh) else int(Hh)}")
    ax.set_yscale("log")
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:g}"))
    ax.set_xlabel(r"State localisation $\theta$")
    grid_y(ax)
    ax.legend(fontsize=6, ncol=2, handlelength=1.6)
    panel_title(ax, "B", "Energy, first test issue")
    fig.subplots_adjust(left=0.08, right=0.99, top=0.88, bottom=0.17, wspace=0.25)
    save(fig, out, "support")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default=str(HERE / "data" / "figuras" / "dados"))
    ap.add_argument("--out", default=str(HERE / "output"))
    ap.add_argument("--only", default="")
    a = ap.parse_args()
    data, out = Path(a.data), Path(a.out)
    jobs = {"cube": cube, "neighbourhood": neighbourhood, "omitted": omitted,
            "micro": micro_effects, "energy": energy, "support": support}
    for k, f in jobs.items():
        if not a.only or k in a.only.split(","):
            f(data, out)
