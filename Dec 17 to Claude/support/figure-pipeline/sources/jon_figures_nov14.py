
"""Journal of Navigation figures for the final ocean drift run (14 Nov 2026), built on the project helper jon_helper.py
(Times New Roman serif, 8 pt labels, 7 pt ticks and legends, no top/right spines, greyscale, 127 mm wide,
no title or notes on the image, '(a)' panel letters, caption beneath in a separate file; files written by save_jon)."""
import sys, os, numpy as np, pandas as pd
sys.path.insert(0, "out")
import jon_helper as J
import matplotlib as mpl; mpl.use("Agg")
import matplotlib.pyplot as plt, matplotlib.ticker as mt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
OUT="out/"; OD="out/jon"; os.makedirs(OD,exist_ok=True)
W=127.0; MM=1/25.4
BM=pd.read_csv(OUT+"final-drift-composite-band-means.csv"); CORE=pd.read_csv(OUT+"final-drift-core-density.csv")
DA=pd.read_csv(OUT+"final-drift-alone-density.csv"); PR=pd.read_csv(OUT+"final-drift-latitude-profile.csv")
FL=pd.read_csv(OUT+"final-drift-first-look-coast-summary.csv"); AU=pd.read_csv(OUT+"final-drift-australia-group-summary.csv")
ORDER=["Perth to Augusta","Réunion","Mauritius and Rodrigues","Southern Mozambique","South coast of South Africa","North-east Madagascar","Pemba (Tanzania)"]
LEG=dict(zip(ORDER,["Perth to Augusta (Australia)"]+ORDER[1:]))
MK=dict(zip(ORDER,["o","s","^","v","D","P","X"])); GREY=dict(zip(ORDER,["black","0.25","0.40","0.55","0.35","0.50","0.62"]))
LSA=dict(zip(ORDER,["-","--",":","-.",(0,(5,1.5)),(0,(1,1)),(0,(3,1,1,1))]))
LBL_SHADE="Satellite and flight data only"; LBL_D1="Drift model standalone (two ocean models)"; LBL_D2="Two ocean models and no finds on Australian coasts"
LBL_D2_050=LBL_D2+" (relative probability 0.5)"; LBL_D2_100=LBL_D2+" (relative probability 1.0)"
ROW=3.6
def grey_ok(path):
    a,b=J.greyscale_check(path); assert a==0 and b==0,(path,a,b); return True
def band2(df,latcol):
    return np.floor((-df[latcol]-19.0)/2.0)*2.0+20.0
# ------------------------------------------------------------------ composite (7 coasts, one line per coast) with optional density axis
def comp_fig(dscale=None,drift=False,ylim_top=8.8):
    J.jon_style()
    show_d = dscale is not None
    n_c=5; n_d=(0 if not show_d else (4 if drift else 2))
    LEG_H=(0.5+(n_c-1)*ROW+2+(n_d-1)*ROW+3) if show_d else 0
    AX_H=88; BOT=12; LEFT=14; RIGHT=(18 if show_d else 3)
    H=BOT+AX_H+LEG_H+(2 if not show_d else 0)
    fig=plt.figure(figsize=(W*MM,H*MM)); rect=[LEFT/W,BOT/H,(W-LEFT-RIGHT)/W,AX_H/H]
    ax_l=fig.add_axes(rect)
    if show_d:
        ax_s=fig.add_axes(rect); ax_d=fig.add_axes(rect)
        for a in (ax_l,ax_d): a.patch.set_alpha(0)
        ax_s.set_zorder(1); ax_l.set_zorder(2); ax_d.set_zorder(3)
        xc=CORE.latitude_S.values; y=CORE.density_per_degree.values.copy()
        base=1e-4 if dscale=="log" else 0.0
        if dscale=="log": y=np.maximum(y,1e-4)
        ax_s.fill_between(xc,base,y,color="0.86",lw=0,zorder=1); ax_s.plot(xc,y,color="0.55",lw=0.5,zorder=1)
        for a in (ax_s,ax_d):
            if dscale=="log": a.set_yscale("log"); a.set_ylim(1e-4,2.0)
            else: a.set_ylim(0,0.60)
        for k,ls in (("finds_only","-"),("finds_and_australia",(0,(4,2)))):
            if drift: ax_d.plot(DA.band_centre_S,DA[k],color="black",lw=1.4,ls=ls,zorder=4)
        for a in (ax_s,ax_d): a.set_xlim(18.5,41.5)
        ax_s.spines[["top","left","bottom"]].set_visible(False); ax_s.spines["right"].set_visible(True); ax_s.spines["right"].set_color("0.55")
        ax_s.xaxis.set_visible(False); ax_s.yaxis.tick_right(); ax_s.yaxis.set_label_position("right")
        ax_s.set_ylabel("Probability density of the impact latitude (per degree)"); ax_s.tick_params(axis="y",colors="0.25")
        if dscale=="log": ax_s.yaxis.set_major_locator(mt.LogLocator(base=10,numticks=8)); ax_s.yaxis.set_minor_locator(mt.NullLocator())
        ax_d.yaxis.set_visible(False); ax_d.xaxis.set_visible(False); ax_d.spines[:].set_visible(False)
    for s in ORDER:
        d=BM[BM.coast==s].sort_values("release_latitude_band_centre_degS"); f=(s=="Perth to Augusta")
        ax_l.plot(d.release_latitude_band_centre_degS,d.equal_weight_mean_pct,color=GREY[s],lw=1.8 if f else 0.8,ls=LSA[s],marker=MK[s],ms=4.2 if f else 3.0,zorder=5 if f else 3)
    ax_l.set_xlim(18.5,41.5); ax_l.set_ylim(0,ylim_top); ax_l.set_yticks(range(0,9)); ax_l.set_xticks([20,25,30,35,40])
    ax_l.set_xlabel("Release latitude (°S)"); ax_l.set_ylabel("Share of released debris ashore (%)")
    hs=[Line2D([0],[0],color=GREY[s],lw=1.8 if s==ORDER[0] else 0.8,ls=LSA[s],marker=MK[s],ms=4.2 if s==ORDER[0] else 3.0,label=LEG[s]) for s in ORDER]
    if not show_d:
        ax_l.set_ylim(0,9.3); ax_l.legend(handles=hs,loc="upper left",ncol=2,frameon=False,handlelength=2.6,columnspacing=1.2,labelspacing=0.3,borderaxespad=0.1)
    else:
        fig.legend(handles=hs,loc="upper left",bbox_to_anchor=(0.008,1-0.5/H),ncol=2,frameon=False,handlelength=2.6,columnspacing=1.2,labelspacing=0.3)
        dh=[Patch(facecolor="0.86",edgecolor="0.55",lw=0.5,label=LBL_SHADE)]
        if drift: dh+=[Line2D([0],[0],color="black",lw=1.4,ls="-",label=LBL_D1),Line2D([0],[0],color="black",lw=1.4,ls=(0,(4,2)),label=LBL_D2)]
        fig.legend(handles=dh,loc="upper left",bbox_to_anchor=(0.008,1-(0.5+(n_c-1)*ROW+2)/H),ncol=1,frameon=False,handlelength=2.6,labelspacing=0.3)
    return fig
# ------------------------------------------------------------------ chart 2 / 3: two likelihood curves + density axis, peaks labelled
def curve(variant):
    d=PR[(PR.variant==variant)&(PR.models=="mix")&(PR["sample"]=="all")].dropna(subset=["rel_ln_likelihood"]); return d.band_centre_S.values,d.rel_ln_likelihood.values
LBL_D1F="Finds only (drift model standalone, two ocean models)"
DOT=(0,(1.2,1.6))
def metric_pdf_fig(variants):
    """Log-likelihood lines (left axis) with the Davey+fuel density as grey shading (right axis).
    variants: list of (key, linestyle, marker, legend label). Right axis is cut so that the density peak
    sits at the height of the likelihood maxima (left value 0)."""
    J.jon_style()
    n=len(variants); AX_H=84; BOT=12; LEFT=14; RIGHT=18; LEG_H=0.5+(n+1)*ROW+4; H=BOT+AX_H+LEG_H
    YL=(-6.3,0.7); LAB=0.20                                   # left axis limits; label height above the maxima (left units)
    fig=plt.figure(figsize=(W*MM,H*MM)); rect=[LEFT/W,BOT/H,(W-LEFT-RIGHT)/W,AX_H/H]
    ax_s=fig.add_axes(rect); ax=fig.add_axes(rect); ax.patch.set_alpha(0); ax_s.set_zorder(1); ax.set_zorder(2)
    xc=CORE.latitude_S.values; y=CORE.density_per_degree.values
    frac0=(0-YL[0])/(YL[1]-YL[0]); top=y.max()/frac0           # density peak at the height of left value 0
    ax_s.fill_between(xc,0,y,color="0.86",lw=0,zorder=1); ax_s.plot(xc,y,color="0.6",lw=0.5,zorder=1)
    ax_s.set_ylim(0,top); ax_s.set_yticks([0,0.1,0.2,0.3]); ax_s.set_xlim(23,41)
    ax_s.spines[["top","left","bottom"]].set_visible(False); ax_s.spines["right"].set_visible(True); ax_s.spines["right"].set_color("0.55")
    ax_s.xaxis.set_visible(False); ax_s.yaxis.tick_right(); ax_s.yaxis.set_label_position("right"); ax_s.tick_params(axis="y",colors="0.25")
    ax_s.set_ylabel("Probability density of the impact latitude (per degree)")
    peaks={}; hs=[Patch(facecolor="0.86",edgecolor="0.6",lw=0.5,label=LBL_SHADE)]; labelled=set()
    for var,ls,mk,lab in variants:
        x,v=curve(var); k=int(np.argmax(v)); peaks[var]=float(x[k])
        ax.plot(x,v,color="black",lw=1.5,ls=ls,zorder=4)
        filled=(var=="off")
        ax.plot([x[k]],[0],marker=mk[0],ms=mk[1],color="black",markerfacecolor="black" if filled else "white",markeredgewidth=1.0,zorder=(6 if mk[0]=="s" else 7))
        if round(x[k],1) not in labelled:
            labelled.add(round(x[k],1)); ax.text(x[k],LAB,f"{x[k]:.1f} °S",ha="center",va="bottom",fontsize=7,color="0.35")
        hs.append(Line2D([0],[0],color="black",lw=1.5,ls=ls,marker=mk[0],ms=mk[1],markerfacecolor="black" if filled else "white",markeredgewidth=1.0,label=lab))
    pk=float(xc[np.argmax(y)])
    ax_s.text(pk,top*(LAB-YL[0])/(YL[1]-YL[0]),f"{pk:.1f} °S",ha="center",va="bottom",fontsize=7,color="0.35")   # same height as the other labels
    ax.set_xlim(23,41); ax.set_ylim(*YL); ax.set_xticks([25,30,35,40]); ax.set_yticks(range(-6,1))
    ax.set_xlabel("Release latitude (°S)"); ax.set_ylabel("Log-likelihood relative to its maximum")
    fig.legend(handles=hs,loc="upper left",bbox_to_anchor=(0.008,1-0.5/H),ncol=1,frameon=False,handlelength=3.0,labelspacing=0.3)
    return fig,peaks,pk,top
V0=("off","-",("o",4.5),LBL_D1F)
V050=("r050",(0,(4,2)),("o",4.5),LBL_D2_050)
V100=("r100",(0,(4,2)),("o",4.5),LBL_D2_100)
V100a=("r100",DOT,("s",6.0),LBL_D2_100)
# ------------------------------------------------------------------ old standalone metric chart (with halves and 1.92 line)
def metric_halves_fig():
    J.jon_style(); AX_H=88; BOT=12; LEFT=14; RIGHT=3; LEG_H=0.5+4*ROW+3; H=BOT+AX_H+LEG_H
    fig=plt.figure(figsize=(W*MM,H*MM)); ax=fig.add_axes([LEFT/W,BOT/H,(W-LEFT-RIGHT)/W,AX_H/H])
    sty={"off":"-","r050":(0,(4,2))}
    for v in ("off","r050"):
        for h in ("a","b"):
            d=PR[(PR.variant==v)&(PR.models=="mix")&(PR["sample"]==h)].dropna(subset=["rel_ln_likelihood"]); ax.plot(d.band_centre_S,d.rel_ln_likelihood,lw=0.5,ls=sty[v],color="0.2",zorder=2)
        x,y=curve(v); ax.plot(x,y,lw=1.6,ls=sty[v],color="black",zorder=4); k=int(np.argmax(y))
        ax.plot([x[k]],[0],marker="o",ms=4.8,color="black",markerfacecolor="white" if v!="off" else "black",markeredgewidth=1.0,zorder=6)
    ax.axhline(-1.92,color="0.45",lw=0.7,ls=":",zorder=1)
    ax.set_xlim(23,41); ax.set_ylim(-5.3,0.6); ax.set_xticks([25,30,35,40]); ax.set_yticks(range(-5,1))
    ax.set_xlabel("Release latitude (°S)"); ax.set_ylabel("Log-likelihood relative to its maximum")
    hs=[Line2D([0],[0],color="black",lw=1.6,marker="o",ms=4.8,label=LBL_D1),Line2D([0],[0],color="black",lw=1.6,ls=(0,(4,2)),marker="o",ms=4.8,markerfacecolor="white",markeredgewidth=1.0,label=LBL_D2),
        Line2D([0],[0],color="0.2",lw=0.5,label="Two halves of the ocean realisations (each relative to its own maximum)"),Line2D([0],[0],color="0.45",lw=0.7,ls=":",label="1.92 below the maximum")]
    fig.legend(handles=hs,loc="upper left",bbox_to_anchor=(0.008,1-0.5/H),ncol=1,frameon=False,handlelength=2.6,labelspacing=0.3)
    return fig
# ------------------------------------------------------------------ six-panel share-by-latitude figures
def six_panel(data,items,col_pct,col_model="model",col_lat="lat"):
    J.jon_style(); H=146; fig,axs=plt.subplots(3,2,figsize=(W*MM,H*MM),sharex=True)
    for ax,(key,mask),L in zip(axs.flat,items,"abcdef"):
        d=data[mask(data)].copy(); d["lat_s"]=-d[col_lat]; d["pct"]=d[col_pct]*100; d["b2"]=band2(d,col_lat)
        for mdl,col,ls,mk,z in (("globcurrent","black","-","o",4),("glorys12","0.45","--","s",3)):
            dm=d[d[col_model]==mdl]; ax.scatter(dm.lat_s,dm.pct,s=2.5,color=col,alpha=0.2,linewidths=0,zorder=1)
            b=dm.groupby("b2").pct.mean(); ax.plot(b.index,b.values,color=col,lw=1.0,ls=ls,marker=mk,ms=2.8,zorder=z)
        ax.set_ylim(0,None); ax.set_xlim(18.5,41.5); ax.set_xticks([20,25,30,35,40]); J.letter(ax,f"({L})",dx=-0.02,dy=1.01)
    for ax in axs[:,0]: ax.set_ylabel("Share of debris (%)")
    for ax in axs[-1,:]: ax.set_xlabel("Release latitude (°S)")
    hs=[Line2D([0],[0],color="black",lw=1.0,marker="o",ms=2.8,label="GlobCurrent ocean model"),Line2D([0],[0],color="0.45",lw=1.0,ls="--",marker="s",ms=2.8,label="GLORYS12 ocean model")]
    fig.legend(handles=hs,loc="upper center",ncol=2,frameon=False,bbox_to_anchor=(0.5,1.0),handlelength=2.4,columnspacing=1.5)
    fig.tight_layout(rect=(0,0,1,0.955),h_pad=0.9,w_pad=0.8); return fig
FL_NAMES=["Reunion","Mauritius and Rodrigues","Southern Mozambique","South coast of South Africa","North-east Madagascar","Pemba (Tanzania)"]
def findcoast_fig(): return six_panel(FL,[(n,(lambda d,n=n:d.coast==n)) for n in FL_NAMES],"cum_by_2017-12-31")
AU_GROUPS=["all","inner","wa_inner","south_inner","outer","remote"]
def australia_fig(): return six_panel(AU,[(g,(lambda d,g=g:d.group==g)) for g in AU_GROUPS],"d_2017_12_31")
# ------------------------------------------------------------------ captions and working notes
SHARE=("Each of 140 release points (28 arc latitudes, five cross-arc positions) released 6,250 pieces in each of 32 ocean-current realisations at 00:19:37 UTC on 8 March 2014. The debris has the drift response measured for the Réunion flaperon.")
LINES=("Thick line: Perth to Augusta, Western Australia. Thin lines: the six coasts where debris was found, namely Réunion, Mauritius and Rodrigues, southern Mozambique, the south coast of South Africa, north-east Madagascar and Pemba, Tanzania. Each line is the mean of two ocean models (GlobCurrent and GLORYS12, equal weight) in bands of 2 degrees of release latitude. ")
TAIL=("The standard error from the 32 realisations is 2 to 4 % of each find-coast value and 6 % of the Perth to Augusta value. The southernmost release point is at 40.5 °S; 0.02 % of the density lies further south. No delay before discovery and no weight on release points are applied.")
DENS="The density is that of the Davey model with the fuel model, smoothed with a Gaussian of 0.5 degree standard deviation. "
LIKE=("For each band of 1 degree of release latitude, the likelihood is the mean over the impact positions of the Davey model with the fuel model, and then the mean over two ocean models (GlobCurrent and GLORYS12, equal weight). Bands with fewer than 200 effective impact samples are not shown. The evidence table, the mean delay of 60 days and the wide ranges of wind factor are the built-in settings of the drift model; this is not the final scoring.")
def cap_pdf(tiers,extra=""):
    return ("Figure. Log-likelihood of the nine debris finds against release latitude on the seventh arc, relative to its maximum (lines, left axis), and probability density of the impact latitude (grey shading, right axis). "
      "Solid line: finds only. Dashed line: finds, and no finds on Australian coasts, with the relative probability of a find on Australian coasts, compared with the find coasts, set as follows ("+tiers+"). "+extra+"Circles mark the maxima of the lines; the numbers give the latitude of each peak, including the peak of the density. "+DENS+LIKE)
CAP={
 "lat-metric-pdf-all":("Figure. Log-likelihood of the nine debris finds against release latitude on the seventh arc, relative to its maximum (lines, left axis), and probability density of the impact latitude (grey shading, right axis). Solid line: finds only, ignoring Australian coasts. Dashed line and dotted line: finds, and no finds on Australian coasts, with the relative probability of a find on Australian coasts, compared with the find coasts, set as follows. Dashed line: populated coast 0.5, regional coast 0.15, remote coast 0. Dotted line: populated coast 1.0, regional coast 0.3, remote coast 0. Markers show the maxima of the lines (the two Australian lines have the same maximum); the numbers give the latitude of each peak, including the peak of the density. "+DENS+LIKE),
 "lat-metric-pdf-r050":cap_pdf("populated coast 0.5, regional coast 0.15, remote coast 0"),
 "lat-metric-pdf-r100":cap_pdf("populated coast 1.0, regional coast 0.3, remote coast 0","The populated coast, including Perth to Augusta, is as likely to yield a find as the find coasts. "),
 "lat-lin":"Figure. Share of released debris that came ashore on seven coasts by 31 December 2017 (lines, left axis), and probability density of the impact latitude (grey shading, right axis, linear scale), against latitude on the seventh arc. "+LINES+SHARE+" "+DENS+TAIL,
 "lat-log":"Figure. Share of released debris that came ashore on seven coasts by 31 December 2017 (lines, left axis), and probability density of the impact latitude (grey shading, right axis, logarithmic scale), against latitude on the seventh arc. "+LINES+SHARE+" "+DENS+TAIL,
 "lat-metric":("Figure. Log-likelihood of the nine debris finds against release latitude on the seventh arc, relative to its maximum. Solid line: finds only. Dashed line: finds, and no finds on Australian coasts, with detection on Australian coasts set relative to the find coasts (populated coast 0.5, regional coast 0.15, remote coast 0). Circles mark the maxima. Thin lines: the two halves of the ocean realisations, each relative to its own maximum. Dotted line: 1.92 below the maximum. "+LIKE),
 "lat-comb_lin":("Figure. Share of released debris that came ashore on seven coasts by 31 December 2017 (lines, left axis), with probability densities of the impact latitude (right axis, linear scale), against latitude on the seventh arc. Grey shading: Davey model with the fuel model. Black solid line: density implied by the debris finds alone. Black dashed line: density implied by the debris finds and by no finds on Australian coasts (detection on Australian coasts set relative to the find coasts: populated coast 0.5, regional coast 0.15, remote coast 0). Each of the two black lines is the likelihood of the nine finds against release latitude in bands of 1 degree, normalised to integrate to 1 over 24 to 40 °S. "+LINES+SHARE+" "+TAIL.replace("; 0.02 % of the density lies further south","")+" The evidence table, delay and wind-factor ranges are the built-in settings of the drift model; this is not the final scoring."),
 "composite-mean":("Figure. Share of released debris that came ashore on seven coasts by 31 December 2017, against release latitude on the seventh arc. Thick line: Perth to Augusta, Western Australia, the populated Australian coast that receives most debris. Thin lines: the six coasts where debris was found, namely Réunion, Mauritius and Rodrigues, southern Mozambique, the south coast of South Africa, north-east Madagascar and Pemba, Tanzania. Each line is the mean of two ocean models (GlobCurrent and GLORYS12, equal weight) in bands of 2 degrees of release latitude. "+SHARE+" The standard error from the 32 realisations is 2 to 4 % of each find-coast value and 6 % of the Perth to Augusta value. The southernmost release point is at 40.5 °S. No delay before discovery and no weight on release points are applied."),
 "first-look-find-coasts":("Figure. Share of released debris that came ashore on each of six coasts by 31 December 2017, against release latitude on the seventh arc. (a) Réunion; (b) Mauritius and Rodrigues; (c) southern Mozambique; (d) south coast of South Africa; (e) north-east Madagascar; (f) Pemba, Tanzania. The debris has the drift response measured for the Réunion flaperon. Each of 140 release points (28 arc latitudes, five cross-arc positions) released 6,250 pieces in each of 32 ocean-current realisations at 00:19:37 UTC on 8 March 2014. Faint symbols show single release points. Lines show the mean in bands of 2 degrees of release latitude. Solid black: GlobCurrent ocean model. Dashed grey: GLORYS12 ocean model. Each panel has its own vertical scale. The standard error from the 32 realisations is 3 to 5 % of each plotted value. No delay before discovery and no weight on release points are applied."),
 "first-look-australia":("Figure. Share of released debris that came ashore on Australian coasts by 31 December 2017, against release latitude on the seventh arc. (a) All Australian coast boxes; (b) populated coast; (c) Perth to Augusta; (d) Adelaide, Melbourne and Hobart areas; (e) regional coast; (f) remote coast, including Christmas and Cocos Islands. Coast classes follow Australian Bureau of Statistics remoteness areas; (c) and (d) are parts of (b). No debris reached the populated east-coast boxes of New South Wales and Queensland. The debris has the drift response measured for the Réunion flaperon. Each of 140 release points (28 arc latitudes, five cross-arc positions) released 6,250 pieces in each of 32 ocean-current realisations at 00:19:37 UTC on 8 March 2014. Faint symbols show single release points. Lines show the mean in bands of 2 degrees of release latitude. Solid black: GlobCurrent ocean model. Dashed grey: GLORYS12 ocean model. Each panel has its own vertical scale. The standard error from the 32 realisations is 6 to 17 % of each plotted value. The southernmost release point is at 40.5 °S. No delay before discovery and no weight on release points are applied."),
}
CAP["lat-comb_log"]=CAP["lat-comb_lin"].replace("right axis, linear scale","right axis, logarithmic scale")
N_RUN=("Final ocean drift run, transport stage only; flaperon-type debris; 140 release points on the seventh arc (28 arc latitudes x 5 cross-arc positions, -100 to +100 NM), 19.8 to 40.5 S; 32 ocean-current realisations x 6,250 pieces per point; released 00:19:37 UTC 8 Mar 2014; tracked to 31 Dec 2017. First beaching inside the provisional coast boxes; no refloating, no delay, no detection weights, no weight on release points; not scored. ")
N_DENS=("Shading: Davey model + fuel, headline treatment (log-on event only, no 00:19 measurement); 501,102 weighted samples, Kish effective size 154,519, median 36.4 S; 0.25-degree bins smoothed with a Gaussian of 0.5-degree standard deviation. ")
N_LIK=("Likelihood: the drift model's built-in log-likelihood of nine finds (compiled-in evidence table, no identity weights, mean delay 60 d, 50 km kernel, wide wind-factor sampling ranges used as priors for the eight non-flaperon finds), interpolated to the Davey+fuel samples (inverse distance squared, 6 nearest of 140 release points), core-weighted mean in 1-degree bands with core effective size >= 200, equal-weight mean of the two ocean models. Dashed: ruled relative Australian detection levels (ratio {r}: populated {p}, regional {q}, remote 0 of the find-coast level). Not the final scoring: ruled identity weights, delay and the frozen wind prior are not applied. ")
SRC="Source: deskstar runs/final-<model>-1..20 and eof-final-handoff-df.npz, summarised 14 Nov 2026 (jon_figures_nov14.py, latitude_metric.py)."
WORK={
 "lat-metric-pdf-all":N_DENS+N_LIK.format(r="0.5 (dashed) and 1.0 (dotted)",p="0.5 and 1.0",q="0.15 and 0.3")+SRC,
 "lat-metric-pdf-r050":N_DENS+N_LIK.format(r="0.5",p="0.5",q="0.15")+SRC,
 "lat-metric-pdf-r100":N_DENS+N_LIK.format(r="1.0",p="1.0",q="0.3")+SRC,
 "lat-metric":N_LIK.format(r="0.5",p="0.5",q="0.15")+"Thin lines: the two halves of the ocean realisations. "+SRC,
 "lat-lin":N_RUN+N_DENS+SRC,"lat-log":N_RUN+N_DENS+SRC,
 "lat-comb_lin":N_RUN+N_DENS+"Black lines (right axis): the finds likelihood, normalised over 24 to 40 S. "+N_LIK.format(r="0.5",p="0.5",q="0.15")+SRC,
 "composite-mean":N_RUN+"Lines: equal-weight mean of GlobCurrent and GLORYS12 in 2-degree bands; six provisional find boxes and the Perth-to-Augusta box. "+SRC,
 "first-look-find-coasts":N_RUN+"Six provisional find boxes. "+SRC,"first-look-australia":N_RUN+"Ten Australian coast boxes (ABS remoteness tiers, provisional). "+SRC}
WORK["lat-comb_log"]=WORK["lat-comb_lin"]
def build_all():
    out={}
    def put(name,fig):
        files=J.save_jon(fig,name,CAP[name],WORK[name],outdir=OD); plt.close(fig); grey_ok(f"{OD}/{name}-word.png"); out[name]=files
    fig,pk1,pkd,top=metric_pdf_fig([V0,V050]); put("lat-metric-pdf-r050",fig); out["peaks_r050"]=(pk1,pkd,top)
    fig,pk2,_,_=metric_pdf_fig([V0,V100]); put("lat-metric-pdf-r100",fig); out["peaks_r100"]=pk2
    fig,pk3,_,_=metric_pdf_fig([V0,V050,V100a]); put("lat-metric-pdf-all",fig); out["peaks_all"]=pk3
    put("lat-lin",comp_fig("linear",False)); put("lat-log",comp_fig("log",False)); put("lat-metric",metric_halves_fig())
    put("lat-comb_lin",comp_fig("linear",True)); put("lat-comb_log",comp_fig("log",True))
    put("composite-mean",comp_fig(None,False,ylim_top=9.3)); put("first-look-find-coasts",findcoast_fig()); put("first-look-australia",australia_fig())
    return out
if __name__=="__main__":
    r=build_all(); print(r["peaks_r050"],r["peaks_r100"])
