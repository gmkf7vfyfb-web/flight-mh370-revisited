"""Record of the functions that built the eight routes + impact PDF + chi-squared figures (20 Nov 2026). Source record, not a stand-alone script: it needs the session objects (route array RX, hand-off weights SUM, profiles, arcs).
Route sample: up to 10 routes per 0.5 deg band of end latitude (40 S to 25 S), pool = routes with at most one turn over 25 deg after vertex 6, central 30 % of each band by mean distance to the band median path, seed 20261120.
Base functions (draw_panel_a, arcs, descent chart, build helpers) are in chi2_routes_overview_figures_functions.py."""

# ---- draw_traj ----
def draw_traj(ax):
    _draw_traj_old(ax)
    # replace the 5th and 6th arcs by grey versions so that they cannot be confused with the searched-area outline
    for l in list(ax.lines):
        if l.get_zorder()==4.5 and l.get_color()!='k': l.remove()
    for k_,st in ARC_G.items():
        a=arc_xy(k_,-42,9.5); ax.plot(a[:,0],a[:,1],zorder=4.5,solid_capstyle='butt',**st)

# ---- draw_chi2 ----
def draw_chi2(ax):
    _old_chi2(ax); ax.set_ylabel('')

# ---- draw_td ----
def draw_td(ax,lev90=False):
    for D,lab,st in CURVES_Q:
        H,lev=HPD[D]
        if lev90: ax.contour(10**XC2,YC2,H.T,levels=[lev[0.9]],colors=[st['color']],linewidths=st['lw']*0.5,linestyles=[st['ls']],zorder=3)
        ax.contour(10**XC2,YC2,H.T,levels=[lev[0.5]],colors=[st['color']],linewidths=st['lw']*1.1,linestyles=[st['ls']],zorder=4)
        ax.plot([MED[D][0]],[MED[D][1]],marker='o',ms=2.4,mfc=st['color'],mec='white',mew=0.3,zorder=6,ls='none')
    ax.axhline(0,color='0.5',lw=0.5,ls=(0,(2,2)),zorder=1)
    ax.set_xscale('log'); ax.set_xlim(25,3000); ax.set_ylim(-30,90); ax.set_xticks([30,100,300,1000]); ax.set_xticklabels(['30','100','300','1000']); ax.minorticks_off(); ax.set_yticks([-20,0,30,60,90])
    style_small(ax,'Time to impact (s)','Distance from the 7th arc (NM)')

# ---- draw_pdfmap ----
def draw_pdfmap(ax,D):
    d,lev=contours_for(D); big=d.max()*1.01
    for p in (0.99,0.9,0.5):
        l=lev[p]; m=d>=l; k=clean_mask(m); d2=d.copy(); d2[m&~k]=0.0
        ax.contourf(E.XC,E.YC,d2,levels=[l,big],colors=[str(TINT_N[p])],zorder=2); ax.contour(E.XC,E.YC,d2,levels=[l],colors='k',linewidths=(0.5 if p==0.5 else 0.35),zorder=3)
    for s in SA_SEGS: ax.plot(s[:,0],s[:,1],color='k',ls=SA_LS,lw=0.5,zorder=8)
    ax.plot(ARC_LON,ARC_LAT,color='k',lw=0.5,zorder=9)
    ax.set_xlim(LON0,LON1); ax.set_ylim(-40.5,-23.0); ax.xaxis.set_major_locator(MultipleLocator(5)); ax.xaxis.set_minor_locator(MultipleLocator(1)); ax.xaxis.set_major_formatter(FuncFormatter(flon))
    ax.yaxis.set_major_locator(MultipleLocator(5)); ax.yaxis.set_minor_locator(MultipleLocator(1)); ax.yaxis.set_major_formatter(FuncFormatter(flat))
    ax.grid(True,which='major',color='0.85',lw=0.3,zorder=0.5); ax.set_axisbelow(True); ax.tick_params(labelsize=7,length=2.2,width=0.5,pad=1.2)
    for sp in ('top','right'): ax.spines[sp].set_visible(True)

# ---- draw_lat_strip ----
def draw_lat_strip(ax):
    for i,k in enumerate(('dav','rep','fuel')):
        y=2-i; s=LST[k]; st=LSTY[k]; col=st['color']
        x1=min(s['q975'],-32.0); ax.plot([s['q025'],x1],[y,y],color=col,lw=0.6,ls=('-' if k!='dav' else (0,(3,1.5))),solid_capstyle='butt')
        if s['q975']>-32.0: ax.plot([-32.0],[y],marker='>',ms=3,color=col,mec=col)
        ax.plot([s['q25'],s['q75']],[y,y],color=col,lw=2.6,solid_capstyle='butt'); ax.plot([s['med']],[y],'o',ms=2.8,mfc='white',mec=col,mew=0.6,zorder=5)
        ax.plot([s['peak'],s['peak']],[y-0.32,y+0.32],color=col,lw=0.6)
    ax.set_xlim(-42,-32); ax.set_ylim(-0.6,2.6); ax.axis('off')

# ---- draw_lat_lin ----
def draw_lat_lin(ax):
    for k in ('dav','rep','fuel'): ax.plot(lat,dfv[CURV[k]].values,zorder=3,**LSTY[k])
    ax.set_xlim(-42,-32); ax.set_ylim(0,0.6); ax.set_xticks([-40,-38,-36,-34,-32]); ax.set_xticklabels(['40°','38°','36°','34°','32°']); ax.set_yticks([0,0.2,0.4,0.6]); ax.set_yticklabels(['0','0.2','0.4','0.6'])
    style_small(ax,'Latitude (° S)','Density (per degree)')

# ---- draw_lat_log ----
def draw_lat_log(ax):
    _dl_old(ax); ax.set_yticks([1e-4,1e-2,1]); ax.set_yticklabels(['0.0001','0.01','1'])

# ---- build3 (layout, keys, panel letters): source not available in this kernel (could not get source code) ----

# ---- pick_final (route sampling) ----
def pick_final(K=10,frac=0.3,seed=20261120):
    rng=np.random.default_rng(seed); sel=[]; info=[]
    for lo,hi in zip(edges[:-1],edges[1:]):
        idx=np.where((elat>=lo)&(elat<hi)&POOL)[0]
        if len(idx)==0: continue
        P=RX[idx]; med=np.median(P,axis=0)
        dist=np.sqrt(((P[...,0]-med[None,:,0])*np.cos(np.radians(med[None,:,1])))**2+(P[...,1]-med[None,:,1])**2).mean(axis=1)
        cen=idx[dist<=np.quantile(dist,frac)]; take=rng.choice(cen,size=min(K,len(cen)),replace=False); sel.extend(take.tolist()); info.append((float(lo),len(idx),len(cen),len(take)))
    return np.array(sorted(sel)),info

# ---- hpd_grid ----
def hpd_grid(D,sig=2.0):
    ok=np.isfinite(T_imp)&np.isfinite(ARCD)&(SUM[D]['w']>0)
    H,_,_=np.histogram2d(np.log10(np.clip(T_imp[ok],1,None)),ARCD[ok],bins=[TX,TY],weights=SUM[D]['w'][ok]); H=gaussian_filter(H,sig); H/=H.sum()
    srt=np.sort(H.ravel())[::-1]; cs=np.cumsum(srt); lev={p:srt[np.searchsorted(cs,p)] for p in (0.5,0.9)}
    return H,lev

# ---- full_caption ----
def full_caption(order,content):
    if order=='L1': LA,LB,S1,S2='a','b','c','d'
    else: LA,S1,S2,LB='a','b','c','d'
    parts={LA:capA(LA),LB:capB(LB)}
    if content=='C1': parts[S1]=capTD(S1); parts[S2]=capDesc(S2)
    elif content=='C2': parts[S1]=capTime(S1); parts[S2]=capDist(S2)
    elif content=='C3': parts[S1]=capMaps(S1,S2)
    else: parts[S1]=capLat(S1,S2)
    return NB_(''.join(parts[k] for k in sorted(parts))+'Provisional.')

# ---- capA ----
def capA(L):
    return (f"({L}) Sampled posterior routes of the Davey model with the fuel model (Run J, from 18:01:49 UTC to 00:19:37 UTC) with the probability of the impact position when only the two 00:19 timing values are used (BTO, the burst timing offset) and the searched area. "
     f"Routes: up to ten for each 0.5° of the latitude at which the route reaches the 7th arc, from 40° S to 25° S ({len(SELI)} routes), taken from the central 30 % of the routes of each band (those closest to the median route of the band) and leaving out the 7.4 % of all routes that have more than one turn of over 25° after about 18:50 UTC. "
     "The numbers are equal along the arc and are not in proportion to the probability. All routes are drawn in one grey (positions every 10 minutes; the last 8 minutes drawn straight to 00:19:37). "
     f"Black line with circles: the route with the lowest chi-squared ({best:.1f}) and its positions at 19:41, 20:41, 21:41, 22:41, 23:15 and 00:11 UTC. "
     "Grey regions: the smallest regions that hold 50 %, 90 % and 99 % of the probability of the impact position. Dashed black line: searched area. "
     "The arcs are satellite timing arcs at 34,000 ft (5th arc 22:41 UTC, dotted; 6th arc 00:11 UTC, dashed; 7th arc 00:19 UTC, solid black). ")

# ---- capTD ----
def capTD(L): return (f"({L}) Time to impact after the 00:19:29 UTC message and distance of the impact from the 7th arc at sea level (positive: east of the arc, away from the satellite), for four treatments of the 00:19 satellite data. "
     "Each line encloses the smallest region that holds 50 % of the probability; the dot is the median. BTO is the burst timing offset and BFO the burst frequency offset; R600 BFO is the frequency value of the first message at 00:19:29 UTC. ")

# ---- capMaps ----
def capMaps(L1_,L2_): return (f"({L1_}) and ({L2_}) Probability of the impact position of the Davey model with the fuel model, using the two 00:19 timing values only (BTO, the burst timing offset) ({L1_}) and the two timings with both 00:19 frequencies and the Holland bias added to both (BFO, the burst frequency offset) ({L2_}). "
     f"Each grey region is the smallest region that holds 50 %, 90 % or 99 % of the probability. The 90 % regions cover about {r3(AREAS[0.9][1])} km² in ({L1_}) and {r3(AREA10_90)} km² in ({L2_}). Solid line: the 7th arc at sea level. Dashed line: the searched area. ")

# ---- capLat ----
def capLat(L1_,L2_): return (f"({L1_}) and ({L2_}) Probability density of the latitude of the aircraft at 00:19 UTC, on a linear scale ({L1_}) and a logarithmic scale ({L2_}). "
     "Dashed black: Davey et al. (2016), Fig. 10.3. Solid grey: this study's reproduction of the Davey model. Solid black: the Davey model with the fuel model, conditional on engine power at 00:11, with radar observations and burst frequency offset (BFO) noise of 4.32 Hz. "
     f"Dash-dot black, shown in ({L2_}) only: the waypoint/airway conditional hypothesis with the same fuel model, condition, radar observations and BFO noise. Upper strip of ({L1_}): median (open circle), middle 50 % (thick bar), 95 % range (thin line; arrow where it continues north of 32° S) and peak (vertical tick) of Davey et al. (top row), the reproduction (middle row) and the fuel model (bottom row). "
     f"In ({L2_}) the main mode is near 37.2° S, a second mode is near 36.1° S and a third mode lies at 25–28° S. ")

# ---- turn counting ----
# hd_all = headings(RX); dh_all = wrapped heading change at vertices 1..37; nturn = (abs(dh_all[:,5:36]) > 25).sum(axis=1); POOL = nturn <= 1
