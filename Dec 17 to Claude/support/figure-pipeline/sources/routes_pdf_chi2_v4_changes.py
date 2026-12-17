"""Source record of the v4 changes (not stand-alone). dx_leg=1.305 mm centres the INKED legend on the panel (b) frame (measured offset 0.046 mm on the saved 600 dpi image)."""

# ---- sample7 ----
def sample7(K_e=4,K_w=5,lon_split=91.0,frac_c=0.3,seed=20261120,s_hi_new=None,frac_north=1.0):
    sel=[]; info=[]; s_lo=s_of_lat(-39.9); s_hi=(tip_s if s_hi_new is None else s_hi_new)
    for i_,b0 in enumerate(np.arange(s_lo,s_hi,BW)):
        rng=np.random.default_rng([seed,i_]); north=(b0>=s_edge-1e-9)
        pool=POOL_N if north else POOL
        idx=np.where((s_end>=b0)&(s_end<b0+BW)&pool)[0]; mid_lon=float(np.interp(b0+BW/2,cum,lo7)); K=K_w if mid_lon<lon_split else K_e
        if len(idx)==0: info.append((b0,mid_lon,K,0,0,0,north)); continue
        P=RX[idx]; med=np.median(P,axis=0)
        dist=np.sqrt(((P[...,0]-med[None,:,0])*np.cos(np.radians(med[None,:,1])))**2+(P[...,1]-med[None,:,1])**2).mean(axis=1)
        ncen=len(idx) if north else max(1,int(np.ceil(frac_c*len(idx)))); cen=idx[np.argsort(dist)[:ncen]]
        take=rng.choice(cen,size=min(K,len(cen)),replace=False); sel.extend(take.tolist()); info.append((b0,mid_lon,K,len(idx),len(cen),len(take),north))
    return np.array(sorted(sel)),info


# ---- build8 ----
def build8(G3=7.55,Td=99.39,Ta=107.15,FH=109.2,dpi_meas=400,measure=True,dx_leg=0.0):
    y0=22.2; hc=37.6; hb=27.0; H_a=Ta-y0
    fig=plt.figure(figsize=(127*MM,FH*MM)); axf=lambda x,y,w,h: fig.add_axes([x/127,y/FH,w/127,h/FH])
    X0,WA,XS,WS,XC,WC=10.5,34.0,57.0,34.0,101.5,24.0
    axA=axf(X0,y0,WA,H_a); axC=axf(XC,y0,WC,Td-y0); axG=axf(XS,y0,WS,hc); bb_=y0+hc+G3; axB=axf(XS,bb_,WS,hb)
    scale=80.0/48.0; globals()['YLO']=8-H_a/scale
    draw_traj2(axA); draw_chi2(axC); draw_lat_lin(axB); draw_lat_log(axG)
    for a_,s_ in ((axA,'(a)'),(axB,'(b)'),(axG,'(c)'),(axC,'(d)')): label_in(a_,s_)
    hs=[Line2D([],[],**LSTY[k]) for k in ('dav','rep','fuel','wp')]
    leg=fig.legend(hs,LEG_TEXT,loc='upper left',bbox_to_anchor=(0.0,(bb_+hb+1.3+11.8)/FH),handlelength=2.0,handletextpad=0.5,labelspacing=0.3,borderaxespad=0,borderpad=0,fontsize=7,frameon=False)
    fig.canvas.draw(); s=25.4/fig.dpi; lb=leg.get_window_extent(); wleg=(lb.x1-lb.x0)*s
    leg.set_bbox_to_anchor(((XS+WS/2-wleg/2+dx_leg)/127,(bb_+hb+1.3+(lb.y1-lb.y0)*s)/FH),transform=fig.transFigure)
    ktop=11.2-0.3; rowh=3.55; kx=0.5+1.5*cw_mm
    k1=fig.legend([Line2D([],[],color=TR_COL,lw=0.9),white_circle_key()],['Sampled posterior routes','Lowest chi-squared route'],loc='upper left',bbox_to_anchor=(kx/127,ktop/FH),ncol=2,handlelength=1.8,handletextpad=0.5,columnspacing=1.1,borderaxespad=0,borderpad=0,fontsize=7,frameon=False)
    t=fig.text(kx/127,(ktop-rowh)/FH,'PDF density:',fontsize=7,ha='left',va='top'); tb=bbox_mm(fig,t,FH)
    k2=fig.legend([Patch(fc=str(TINT_N[0.5]),ec='k',lw=0.4),Patch(fc=str(TINT_N[0.9]),ec='k',lw=0.4),Patch(fc=str(TINT_N[0.99]),ec='k',lw=LW99),Line2D([],[],color='k',lw=0.5,ls=SA_LS)],['50 %','90 %','99 %','Searched area'],loc='upper left',bbox_to_anchor=((tb['x1']+1.2)/127,(ktop-rowh)/FH),ncol=4,handlelength=1.6,handletextpad=0.4,columnspacing=1.0,borderaxespad=0,borderpad=0,fontsize=7,frameon=False)
    k3=fig.legend([Patch(fc='0.86',ec='0.45',lw=0.6),Line2D([],[],color='0',lw=1.3),Line2D([],[],color='0',lw=0.9,ls=(0,(4,1.6)))],['Davey model + fuel: posterior density','Davey model + fuel: chi-squared','Davey model, no fuel: chi-squared'],loc='upper right',bbox_to_anchor=(125.8/127,ktop/FH),handlelength=1.6,handletextpad=0.5,labelspacing=0.3,borderaxespad=0,borderpad=0,fontsize=7,frameon=False)
    fig.canvas.draw()
    info=dict(FH=FH,leg=leg,axA=axA,axB=axB,axC=axC,axG=axG,k1=k1,k2=k2,k3=k3,t=t,wleg=wleg,H_a=H_a,ylo=YLO)
    return fig,info


# ---- measure8 ----
def measure8(fig,info,dpi=400):
    FH=info['FH']; buf=io.BytesIO(); fig.savefig(buf,format='png',dpi=dpi); buf.seek(0); a=np.asarray(Image.open(buf).convert('L'),dtype=float)/255; pm=a.shape[1]/127.0
    def groups(x0,x1,ytop,ybot,thr=0.6,gap=2):
        sub=a[int((FH-ytop)*pm):int((FH-ybot)*pm),int(x0*pm):int(x1*pm)]; r=np.where((sub<thr).any(axis=1))[0]; off0=int((FH-ytop)*pm)
        if len(r)==0: return []
        g=[]; s0=r[0]; p0=r[0]
        for v in r[1:]:
            if v-p0>gap: g.append((s0,p0)); s0=v
            p0=v
        g.append((s0,p0)); return [(FH-(q[1]+off0+1)/pm,FH-(q[0]+off0)/pm) for q in g]   # (bottom, top) in mm
    leg=info['leg']; fig.canvas.draw(); t0_=leg.get_texts()[0].get_window_extent(); sx=25.4/fig.dpi; x0t=t0_.x0*sx
    out={}
    gD=groups(x0t+0.05,x0t+1.5,FH,FH-12)       # the capital D of the first row: flat bottom = baseline
    out['legend_baseline']=gD[0][0]; out['legend_D_top']=gD[0][1]
    gR=groups(x0t,x0t+30,FH,FH-12); out['legend_row_top']=gR[0][1]
    xc=(info['axC'].get_position().x0+info['axC'].get_position().x1)/2*127
    gS=groups(xc-5.0,xc+5.0,FH,FH-14); out['smallest_baseline']=gS[0][0]; out['smallest_top']=gS[0][1]
    xa=(info['axA'].get_position().x0+0.4*(info['axA'].get_position().x1-info['axA'].get_position().x0))*127
    gA=groups(xa,xa+8,FH,FH-12); out['a_frame_top']=gA[0][1]
    # gap between b xlabel ink bottom and 37.2 text ink top (x range of the 37.2 text)
    xb=127*(info['axB'].get_position().x0+0.5*(info['axB'].get_position().x1-info['axB'].get_position().x0))
    bpos=info['axB'].get_position(); ybot_b=bpos.y0*FH; yg=groups(xb-7,xb+3,ybot_b+0.3,ybot_b-12)
    out['b_groups']=[(round(u,2),round(v,2)) for u,v in yg]
    return out


# ---- gap_b_c ----
def gap_b_c(fig,info,FH,dpi=500):
    buf=io.BytesIO(); fig.savefig(buf,format='png',dpi=dpi); buf.seek(0); a=np.asarray(Image.open(buf).convert('L'),dtype=float)/255; pm=a.shape[1]/127.0
    bp=info['axB'].get_position(); ybot=bp.y0*FH; xb=127*(bp.x0+0.5*(bp.x1-bp.x0))
    sub=a[int((FH-(ybot+0.3))*pm):int((FH-(ybot-12))*pm),int((xb-7)*pm):int((xb+3)*pm)]; r=np.where((sub<0.6).any(axis=1))[0]; off0=int((FH-(ybot+0.3))*pm)
    g=[]; s0=r[0]; p0=r[0]
    for v in r[1:]:
        if v-p0>2: g.append((s0,p0)); s0=v
        p0=v
    g.append((s0,p0)); gg=[(FH-(q[1]+off0+1)/pm,FH-(q[0]+off0)/pm) for q in g]
    return gg   # list of (bottom, top) mm


# ---- draw_traj ----
def draw_traj(ax):
    ax.set_xlim(85,105); ax.set_ylim(YLO,8)
    for p in LANDP:
        xy=np.asarray(p.exterior.coords); ax.fill(xy[:,0],xy[:,1],facecolor='0.94',edgecolor='0.5',lw=0.3,zorder=1)
    d,lev=contours_for('D7'); big=d.max()*1.01; masked={}
    for p in (0.99,0.9,0.5):
        l=lev[p]; m=d>=l; k=clean_mask(m); d2=d.copy(); d2[m&~k]=0.0; masked[p]=(l,d2); ax.contourf(E.XC,E.YC,d2,levels=[l,big],colors=[str(TINT_N[p])],zorder=1.5)
    lc=LineCollection(list(SELR),colors=[TR_COL],linewidths=TR_LW,zorder=2.5); lc.set_rasterized(True); ax.add_collection(lc)
    for p,lw_ in ((0.99,LW99),(0.9,LW90),(0.5,LW50)):
        l,d2=masked[p]; ax.contour(E.XC,E.YC,d2,levels=[l],colors='k',linewidths=lw_,zorder=3)
    for s in SA_SEGS: ax.plot(s[:,0],s[:,1],color='k',ls=SA_LS,lw=0.5,zorder=4)
    a=arc_xy('m0019b'); ax.plot(a[:,0],a[:,1],color='k',lw=0.6,zorder=4.5)
    for k_,st in ARC_G.items():
        a=arc_xy(k_); ax.plot(a[:,0],a[:,1],zorder=4.5,solid_capstyle='butt',**st)
    ax.plot(RAD_BEST[:,0],RAD_BEST[:,1],color='0',lw=0.9,zorder=5,path_effects=[pe.Stroke(linewidth=2.2,foreground='white'),pe.Normal()])
    for (k_,t_),x_,y_ in zip(MARK.items(),bx,by):
        ax.plot([x_],[y_],'o',ms=2.6,mfc='white',mec='k',mew=0.6,zorder=8); ax.text(x_+0.9,y_,k_,fontsize=6.5,ha='left',va='center',zorder=9,path_effects=[pe.withStroke(linewidth=1.6,foreground='white')])
    ax.xaxis.set_major_locator(MultipleLocator(10)); ax.xaxis.set_minor_locator(MultipleLocator(5)); ax.yaxis.set_major_locator(MultipleLocator(10)); ax.yaxis.set_minor_locator(MultipleLocator(5))
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v,p: f"{v:.0f}° E")); ax.yaxis.set_major_formatter(FuncFormatter(lat_lab))
    ax.grid(True,which='major',color='0.86',lw=0.3,zorder=0.5); ax.set_axisbelow(True)
    for sp in ('top','right'): ax.spines[sp].set_visible(True)
    ax.tick_params(labelsize=7,length=2.2,width=0.5,pad=1.2); ax.set_ylabel('Latitude',fontsize=8,labelpad=2-0.5*LHT_8/25.4*72); ax.set_xlabel('Longitude',fontsize=8,labelpad=2)


# ---- legend_ink ----
def legend_ink(path):
    a=np.asarray(Image.open(path).convert('L'),dtype=float)/255; pm_=a.shape[1]/127.0; FH2=a.shape[0]/pm_
    band=a[int((FH2-107.6)*pm_):int((FH2-98.3)*pm_), int(46*pm_):int(100*pm_)]; c=np.where((band<0.6).any(axis=0))[0]
    return 46+c.min()/pm_, 46+(c.max()+1)/pm_

