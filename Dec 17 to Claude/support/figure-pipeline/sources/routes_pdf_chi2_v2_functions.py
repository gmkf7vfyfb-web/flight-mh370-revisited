"""Source record of the functions added for fig-routes-pdf-chi2-right-latitude-densities-v2 (not stand-alone)."""

# ---- sample6 ----
def sample6(K_e=4,K_w=5,lon_split=91.0,frac_c=0.3,seed=20261120):
    s_lo=s_of_lat(-39.9); s_hi=s_of_lat(-25.5); sel=[]; info=[]
    for i_,b0 in enumerate(np.arange(s_lo,s_hi,BW)):
        rng=np.random.default_rng([seed,i_])
        idx=np.where((s_end>=b0)&(s_end<b0+BW)&POOL)[0]; mid_lon=float(np.interp(b0+BW/2,cum,lo7)); K=K_w if mid_lon<lon_split else K_e
        if len(idx)==0: info.append((b0,mid_lon,K,0,0,0)); continue
        P=RX[idx]; med=np.median(P,axis=0)
        dist=np.sqrt(((P[...,0]-med[None,:,0])*np.cos(np.radians(med[None,:,1])))**2+(P[...,1]-med[None,:,1])**2).mean(axis=1)
        ncen=max(1,int(np.ceil(frac_c*len(idx)))); cen=idx[np.argsort(dist)[:ncen]]
        take=rng.choice(cen,size=min(K,len(cen)),replace=False); sel.extend(take.tolist()); info.append((b0,mid_lon,K,len(idx),len(cen),len(take)))
    return np.array(sorted(sel)),info

# ---- find_spot2 ----
def find_spot2(text,fs,key,side=None,max_d=3.5,clear=0.14,lat_pref=None,xr=(85.5,104.7),yr=(-39.5,7.5),step=0.2):
    w,h=text_mm(text,fs); wd,hd=w*DX,h*DY
    own=arcs_g[key]; others=unary_union([g for k,g in arcs_g.items() if k!=key]+[OBST_ALL]); near=own.buffer(max_d); best=None
    for x in np.arange(xr[0],xr[1]-wd,step):
        for y in np.arange(yr[0],yr[1]-hd,step):
            b=box(x,y,x+wd,y+hd)
            if not near.intersects(b): continue
            if side is not None:
                lon_arc=lon_on_circle(y+hd/2,ARC_R[key]); 
                if side=='E' and x<lon_arc: continue
                if side=='W' and x+wd>lon_arc: continue
            if b.distance(own)<clear or b.distance(others)<clear or b.intersects(own): continue
            sc=b.distance(own)+(0.0 if lat_pref is None else 0.03*abs(y+hd/2-lat_pref))
            if best is None or sc<best[0]: best=(sc,x,y,wd,hd,b.distance(own))
    return best

# ---- draw_traj2 ----
def draw_traj2(ax):
    draw_traj(ax)
    for k,txt in (('7th','7th\narc'),('6th','6th arc'),('5th','5th arc')):
        r=LAB[k]; ax.text(r[1],r[2],txt,fontsize=FSL,ha='left',va='bottom',linespacing=0.95,zorder=9,color='k')

# ---- white_circle_key ----
def white_circle_key(color='0',lw=1.0): return Line2D([],[],color=color,lw=lw,marker='o',ms=2.8,mfc='white',mec='k',mew=0.6)

# ---- bbox_mm ----
def bbox_mm(fig,artist,FH):
    fig.canvas.draw(); bb=artist.get_window_extent(); s=25.4/fig.dpi; return dict(x0=bb.x0*s,x1=bb.x1*s,y0=bb.y0*s,y1=bb.y1*s)

# ---- build5 ----

def build5(XS=57.0,WS=34.0,XLEG=48.0):
    TOP,H,BOT_AX,KEYH=10.0,80.0,11.0,11.2; FH=TOP+H+BOT_AX+KEYH; y0=KEYH+BOT_AX
    fig=plt.figure(figsize=(127*MM,FH*MM)); axf=lambda x,y,w,h: fig.add_axes([x/127,y/FH,w/127,h/FH])
    X0,WA,XC,WC=10.5,34.0,101.5,24.0
    axA=axf(X0,y0,WA,H); axC=axf(XC,y0,WC,H); draw_traj2(axA); draw_chi2(axC)
    lab=bbox_mm(fig,axC.xaxis.label,FH); ytop=lab['y1']
    hs=[Line2D([],[],**LSTY[k]) for k in ('dav','rep','fuel','wp')]; ls=['Davey et al. (2016), Fig. 10.3','This study: Davey model reproduced','This study: Davey model + fuel model','This study: waypoint/airway hypothesis']
    leg=fig.legend(hs,ls,loc='upper left',bbox_to_anchor=(XLEG/127,ytop/FH),handlelength=2.0,handletextpad=0.5,labelspacing=0.3,borderaxespad=0,borderpad=0,fontsize=7,frameon=False)
    lb=bbox_mm(fig,leg,FH); hleg=lb['y1']-lb['y0']
    btop=ytop-hleg-1.3; hb=27.0; G3=10.5; hc=btop-hb-G3-y0
    axB=axf(XS,btop-hb,WS,hb); axG=axf(XS,y0,WS,hc); draw_lat_lin(axB); draw_lat_log(axG)
    for a_,s_ in ((axA,'(a)'),(axB,'(b)'),(axG,'(c)'),(axC,'(d)')): label_in(a_,s_)
    ktop=KEYH-0.3; rowh=3.55
    k1=fig.legend([Line2D([],[],color=TR_COL,lw=0.9),white_circle_key()],['Sampled posterior routes','Lowest chi-squared route'],loc='upper left',bbox_to_anchor=(0.5/127,ktop/FH),ncol=2,handlelength=1.8,handletextpad=0.5,columnspacing=1.1,borderaxespad=0,borderpad=0,fontsize=7,frameon=False)
    t=fig.text(0.5/127,(ktop-rowh)/FH,'PDF density:',fontsize=7,ha='left',va='top'); tb=bbox_mm(fig,t,FH)
    k2=fig.legend([Patch(fc=str(TINT_N[0.5]),ec='k',lw=0.4),Patch(fc=str(TINT_N[0.9]),ec='k',lw=0.4),Patch(fc=str(TINT_N[0.99]),ec='k',lw=0.4),Line2D([],[],color='k',lw=0.5,ls=SA_LS)],['50 %','90 %','99 %','Searched area'],loc='upper left',bbox_to_anchor=((tb['x1']+1.2)/127,(ktop-rowh)/FH),ncol=4,handlelength=1.6,handletextpad=0.4,columnspacing=1.0,borderaxespad=0,borderpad=0,fontsize=7,frameon=False)
    k3=fig.legend([Patch(fc='0.86',ec='0.45',lw=0.6),Line2D([],[],color='0',lw=1.3),Line2D([],[],color='0',lw=0.9,ls=(0,(4,1.6)))],['Davey model + fuel: posterior density','Davey model + fuel: chi-squared','Davey model, no fuel: chi-squared'],loc='upper right',bbox_to_anchor=(125.8/127,ktop/FH),handlelength=1.6,handletextpad=0.5,labelspacing=0.3,borderaxespad=0,borderpad=0,fontsize=7,frameon=False)
    fig.canvas.draw(); s=25.4/fig.dpi
    ext={n:(lambda b:(round(b.x0*s,1),round(b.x1*s,1),round(b.y0*s,1),round(b.y1*s,1)))(a.get_window_extent()) for n,a in (('davey_block',leg),('row1',k1),('row2_legend',k2),('chi_key',k3),('chi_label',axC.xaxis.label),('axC',axC),('axA',axA),('axB',axB),('axG',axG))}
    return fig,dict(FH=FH,hc=hc,btop=btop,hleg=hleg,ext=ext)
