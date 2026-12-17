"""Extra figure options for the paper (data, method and results sections). Same deliverable set as figures_final.save."""
import os, sys, json, re, numpy as np, pandas as pd, matplotlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import figures_final as F, kernel_params as KP
MM = F.MM; WID = F.WID; RES = F.RES; FIG = F.FIG; W = F.W
CP = json.load(open(W + "/case-prior.json")); TB = pd.read_csv(W + "/prereg/test-b-kernel-vs-boeing.csv"); T = F.T
QN = {"a8_g": ("Largest 8-s mean downward acceleration in the build-up (g)", (0.15, 3.0)),
      "t15_s": ("Time from descent onset to 15,000 ft/min (s)", (5, 400)),
      "onset_delay_s": ("Delay from first flame-out to descent onset (s)", (8, 200))}
def fig_case_prior(jon=False):
    fig, axs = plt.subplots(3, 1, figsize=(WID if jon else 160 * MM, 118 * MM))
    for ax, (q, (lab, xl)), let in zip(axs, QN.items(), "abc"):
        x = np.exp(np.linspace(np.log(xl[0]), np.log(xl[1]), 400))
        for cls, ls, nm in (("noinput", "-", "Predictive, no effective crew input"), ("active", "--", "Predictive, crew input during the build-up")):
            if q == "onset_delay_s" and cls == "active": continue
            p = np.exp(KP.logpdf_predictive(CP, q, cls, x)) * x          # density of log value
            ax.plot(x, p / p.max(), color="0.0" if cls == "noinput" else "0.45", ls=ls, lw=1.0, label=nm)
        for d in CP["quantities"][q]["data"]:
            nm, cls, v = d[0], d[1], d[2]; boe = nm.startswith("Boeing")
            y = -0.12 if cls == "active" else (-0.26 if not boe else -0.40)
            ax.plot(v, y, marker="s" if boe else "o", ms=3.5, mfc="white" if cls == "active" else "black", mec="black", mew=0.6, ls="none", clip_on=False)
        ax.set_xscale("log"); ax.set_xlim(*xl); ax.set_ylim(-0.48, 1.05); ax.set_yticks([0, 0.5, 1.0]); ax.set_xlabel(lab)
        ax.axhline(0, color="0.8", lw=0.5); ax.set_ylabel("Relative density")
        ax.text(0.99, 0.95, f"({let})", transform=ax.transAxes, ha="right", va="top", fontsize=7)
        tk = {"a8_g": [0.2, 0.3, 0.5, 1, 2, 3], "t15_s": [10, 30, 100, 300], "onset_delay_s": [10, 20, 50, 100, 200]}[q]
        ax.set_xticks(tk); ax.set_xticklabels([f"{v:g}" for v in tk]); ax.xaxis.set_minor_formatter(matplotlib.ticker.NullFormatter())
    h = [Line2D([], [], color="0.0", lw=1.0, label="Predictive, no effective crew input"), Line2D([], [], color="0.45", ls="--", lw=1.0, label="Predictive, crew input during the build-up"),
         Line2D([], [], marker="o", mfc="white", mec="black", ls="none", ms=3.5, label="Accident case, crew input"), Line2D([], [], marker="o", mfc="black", mec="black", ls="none", ms=3.5, label="Accident case, no effective crew input"),
         Line2D([], [], marker="s", mfc="black", mec="black", ls="none", ms=3.5, label="Boeing 777 simulation, alternate power")]
    axs[-1].legend(handles=h, loc="upper center", bbox_to_anchor=(0.5, -0.38), ncol=2, frameon=False, fontsize=6)
    fig.tight_layout(); fig.subplots_adjust(bottom=0.2, hspace=0.75); fig._b0 = 0.2; fig._bj = 1.0; return fig
QB = {"time first flame-out to 15,000 ft/min (s)": "Time to\n15,000 ft/min (s)", "peak descent before arrest or sea (ft/min)": "Peak descent\nrate (ft/min)",
      "time first flame-out to the sea (s)": "Time to\nthe sea (s)", "ground distance loss to end (NM)": "Ground distance\nto the end (NM)"}
def fig_test_b(jon=False):
    fig, axs = plt.subplots(1, 4, figsize=(WID if jon else 160 * MM, 66 * MM), sharey=True)
    tgt = TB["target"].str.replace('"', "")
    for ax, (k, lab), let in zip(axs, QB.items(), "abcd"):
        sub = TB[tgt == k]
        for j, (_, r) in enumerate(sub.iterrows()):
            ax.plot([r.kernel_q05, r.kernel_q95], [j, j], color="0.5", lw=2.0, solid_capstyle="butt")
            ax.plot(r.kernel_q50, j, marker="|", color="black", ms=7)
            ax.plot(r.observed, j, marker="x" if r.inside_90 else "X", color="black", ms=5 if r.inside_90 else 6, mew=1.0)
        ax.set_yticks(range(len(sub))); ax.set_yticklabels([f"Simulation {int(s)}" for s in sub.simulation]); ax.set_ylim(-0.6, len(sub) - 0.4)
        ax.set_xlabel(lab, fontsize=7); ax.text(0.98, 1.02, f"({let})", transform=ax.transAxes, ha="right", va="bottom", fontsize=7)
        ax.tick_params(axis="x", labelsize=6)
    h = [Line2D([], [], color="0.5", lw=2.0, label="Model, central 90 %"), Line2D([], [], color="black", marker="|", ls="none", ms=7, label="Model median"),
         Line2D([], [], color="black", marker="x", ls="none", ms=5, label="Boeing simulation (inside)"), Line2D([], [], color="black", marker="X", ls="none", ms=6, label="Boeing simulation (outside)")]
    axs[1].legend(handles=h, loc="upper center", bbox_to_anchor=(1.06, -0.42), ncol=2, frameon=False, fontsize=6)
    fig.tight_layout(); fig.subplots_adjust(bottom=0.40, wspace=0.12); fig._b0 = 0.40; fig._bj = 1.15; return fig
ORD = ["D13", "D0", "D7", "D8", "D9", "D10", "D14", "D11", "D12"]
NM = {"D13": "No data after 00:11", "D0": "Log-on event only", "D7": "Both 00:19 timings", "D8": "Timings + first frequency", "D9": "Both frequencies as recorded",
      "D10": "Both frequencies, Holland offset", "D14": "Holland offset, zero floor", "D11": "Offset on second frequency", "D12": "Offset on second frequency, zero floor"}
def fig_latitude_intervals(jon=False):
    fig, ax = plt.subplots(figsize=(WID if jon else 160 * MM, 70 * MM))
    for k, (fam, off, mk, nmf) in enumerate((("Davey model + fuel", -0.15, "o", "Davey model with the fuel model"), ("Waypoints", 0.15, "s", "Waypoint model"))):
        S = T[(T["route family"] == fam)].set_index("code")
        for i, D in enumerate(ORD):
            r = S.loc[D]; y = i + off
            ax.plot([-r["latitude q95"], -r["latitude q5"]], [y, y], color="0.55" if k else "0.0", lw=1.0)
            ax.plot(-r["latitude q50"], y, marker=mk, color="0.55" if k else "0.0", ms=3.5, ls="none", label=nmf if i == 0 else None)
    ax.set_yticks(range(len(ORD))); ax.set_yticklabels([NM[d] for d in ORD]); ax.invert_yaxis(); ax.invert_xaxis()
    ax.set_xlabel("Impact latitude (deg S): median and central 90 %"); ax.legend(loc="upper center", bbox_to_anchor=(0.4, -0.18), ncol=2, frameon=False, fontsize=6)
    fig.tight_layout(); fig.subplots_adjust(bottom=0.26); fig._b0 = 0.26; fig._bj = 0.75; return fig
def parse_iv(s):
    m = re.findall(r"[-+]?\d+\.\d+", str(s)); return [float(x) for x in m] if len(m) == 3 else None
def fig_evidence(jon=False):
    fig, ax = plt.subplots(figsize=(WID if jon else 160 * MM, 52 * MM))
    Ds = ["D10", "D14", "D11", "D12"]
    for k, (fam, off, mk) in enumerate((("Davey model + fuel", -0.15, "o"), ("Waypoints", 0.15, "s"))):
        S = T[T["route family"] == fam].set_index("code")
        for i, D in enumerate(Ds):
            v = parse_iv(S.loc[D, "ln Z relative to first treatment of the same group"]); y = i + off
            ax.plot([v[1], v[2]], [y, y], color="0.55" if k else "0.0", lw=1.0); ax.plot(v[0], y, marker=mk, color="0.55" if k else "0.0", ms=3.5, ls="none",
                    label=("Davey model with the fuel model" if not k else "Waypoint model") if i == 0 else None)
    ax.axvline(0, color="0.6", lw=0.6); ax.set_yticks(range(len(Ds))); ax.set_yticklabels([NM[d] for d in Ds]); ax.invert_yaxis()
    ax.set_xlabel("Log evidence against both frequencies as recorded (nat): estimate and 90 % seed interval")
    ax.legend(loc="upper center", bbox_to_anchor=(0.35, -0.3), ncol=2, frameon=False, fontsize=6)
    fig.tight_layout(); fig.subplots_adjust(bottom=0.36); fig._b0 = 0.36; fig._bj = 0.8; return fig
def fig_descent_0037(jon=False):
    fig, ax = plt.subplots(figsize=(WID if jon else 160 * MM, 62 * MM))
    sty = {"D7": ("0.55", "--"), "D8": ("0.35", (0, (5, 1, 1, 1))), "D9": ("0.0", "-"), "D10": ("0.0", (0, (3, 1)))}
    for D, (c, ls) in sty.items():
        v = np.sort(F.draws("df", D)[:, 7]); ax.plot(v / 1000, np.arange(1, len(v) + 1) / len(v), color=c, ls=ls, lw=1.0, label=NM[D])
    ax.axvline(10, color="0.75", lw=0.6); ax.set_xlim(-2, 50); ax.set_xlabel("Descent rate at 00:19:37 (thousand ft/min)"); ax.set_ylabel("Cumulative share")
    ax.legend(loc="upper center", bbox_to_anchor=(0.45, -0.22), ncol=2, frameon=False, fontsize=6)
    fig.tight_layout(); fig.subplots_adjust(bottom=0.32); fig._b0 = 0.32; fig._bj = 0.8; return fig
FIGS = [("eof-case-prior", fig_case_prior,
         "Build-up quantities of the real dive cases and the Boeing 777 simulations, with the fitted predictive distributions: (a) largest 8-s mean downward acceleration during the build-up; (b) time from descent onset to 15,000 ft/min; (c) delay from the first flame-out to descent onset (no-input class only). Open circles: crew input during the build-up; filled circles: no effective crew input; filled squares: Boeing 777 alternate-power simulations.",
         "Each point is one real dive or one Boeing simulation. The lines show the fitted distributions used to draw the no-pilot dives."),
        ("eof-test-b", fig_test_b,
         "Leave-one-out check of the dive model against each Boeing 777 alternate-power simulation: (a) time from the first flame-out to 15,000 ft/min; (b) peak descent rate before the arrest or the sea; (c) time from the first flame-out to the sea; (d) ground distance to the end. Grey bars show the central 90 % of the model fitted without that simulation; crosses show the simulation. Fifteen of sixteen values lie inside.",
         "The model is fitted without one Boeing simulation and then predicts it. Fifteen of sixteen values fall inside the model range."),
        ("eof-latitude-intervals", fig_latitude_intervals,
         "Median and central 90 % of the impact latitude under each treatment of the 00:19 data, for the Davey model with the fuel model (circles) and the waypoint model (squares).",
         "Each line shows where 90 % of the impacts fall along the arc for one use of the 00:19 data."),
        ("eof-evidence", fig_evidence,
         "Log evidence of four treatments that use both 00:19 frequencies, relative to both frequencies as recorded, with 90 % seed intervals. Positive values favour the treatment. Only treatments with the same data are compared.",
         "Holland's start-up offset fits the 00:19 data better than the frequencies as recorded; an offset on the second frequency only fits worse."),
        ("eof-descent-0037", fig_descent_0037,
         "Cumulative distribution of the descent rate at 00:19:37, Davey model with the fuel model, under four treatments of the 00:19 data. The vertical line marks 10,000 ft/min.",
         "When both frequencies are used, every path is descending faster than 10,000 ft/min at 00:19:37.")]
if __name__ == "__main__":
    for name, fn, cap, plain in FIGS:
        F.save(fn(False), name, cap, F.COMMON_P + " " + plain, F.COMMON_T, lambda fn=fn: fn(True)); print("saved", name)
