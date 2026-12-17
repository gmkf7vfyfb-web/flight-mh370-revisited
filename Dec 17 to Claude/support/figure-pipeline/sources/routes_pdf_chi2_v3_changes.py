"""Source record of the v3 changes (not stand-alone): route grey levels, heavier 99 % contour edge (0.7 pt, v2 0.35), shortened key texts. Other functions: routes_pdf_chi2_v2_functions.py"""
GREYS=[("light",0.55),("lighter",0.67),("lightest",0.78)]  # opaque, 0.3 pt; v2 used 0.40
LW99,LW90,LW50=0.7,0.35,0.5

# ---- draw_traj ----
def draw_traj(ax):
    ax.set_xlim(85,105); ax.set_ylim(-40,8)
    for p in LANDP:
        xy=np.asarray(p.exterior.coords); ax.fill(xy[:,0],xy[:,1],facecolor='0.94',edgecolor='0.5',lw=0.3,zorder=1)
    d,lev=contours_for('D7'); big=d.max()*1.01
    masked={}
    for p in (0.99,0.9,0.5):
        l=lev[p]; m=d>=l; k=clean_mask(m); d2=d.copy(); d2[m&~k]=0.0; masked[p]=(l,d2)
        ax.contourf(E.XC,E.YC,d2,levels=[l,big],colors=[str(TINT_N[p])],zorder=1.5)
    lc=LineCollection(list(SELR),colors=[TR_COL],linewidths=TR_LW,zorder=2.5); lc.set_rasterized(True); ax.add_collection(lc)
    for p,lw_ in ((0.99,LW99),(0.9,LW90),(0.5,LW50)):
        l,d2=masked[p]; ax.contour(E.XC,E.YC,d2,levels=[l],colors='k',linewidths=lw_,zorder=3)
    for s in SA_SEGS: ax.plot(s[:,0],s[:,1],color='k',ls=SA_LS,lw=0.5,zorder=4)
    for k_,st in ARC_ST.items():
        a=arc_xy(k_,-42,9.5)
        if k_=='m0019b': ax.plot(a[:,0],a[:,1],color='k',lw=0.6,zorder=4.5)
        else: pass
    for k_,st in ARC_G.items():
        a=arc_xy(k_,-42,9.5); ax.plot(a[:,0],a[:,1],zorder=4.5,solid_capstyle='butt',**st)
    ax.plot(RAD_BEST[:,0],RAD_BEST[:,1],color='0',lw=0.9,zorder=5,path_effects=[pe.Stroke(linewidth=2.2,foreground='white'),pe.Normal()])
    for (k_,t_),x_,y_ in zip(MARK.items(),bx,by):
        ax.plot([x_],[y_],'o',ms=2.6,mfc='white',mec='k',mew=0.6,zorder=8)
        ax.text(x_+0.9,y_,k_,fontsize=6.5,ha='left',va='center',zorder=9,path_effects=[pe.withStroke(linewidth=1.6,foreground='white')])
    ax.xaxis.set_major_locator(MultipleLocator(10)); ax.xaxis.set_minor_locator(MultipleLocator(5)); ax.yaxis.set_major_locator(MultipleLocator(10)); ax.yaxis.set_minor_locator(MultipleLocator(5))
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v,p: f"{v:.0f}° E")); ax.yaxis.set_major_formatter(FuncFormatter(lat_lab))
    ax.grid(True,which='major',color='0.86',lw=0.3,zorder=0.5); ax.set_axisbelow(True)
    for sp in ('top','right'): ax.spines[sp].set_visible(True)
    ax.tick_params(labelsize=7,length=2.2,width=0.5,pad=1.2); ax.set_ylabel('Latitude',fontsize=8,labelpad=2); ax.set_xlabel('Longitude',fontsize=8,labelpad=2)

# ---- build5 (key text and 99 % key edge changed) ----

def build5(XS=57.0,WS=34.0,XLEG=48.0):
    TOP,H,BOT_AX,KEYH=10.0,80.0,11.0,11.2; FH=TOP+H+BOT_AX+KEYH; y0=KEYH+BOT_AX
    fig=plt.figure(figsize=(127*MM,FH*MM)); axf=lambda x,y,w,h: fig.add_axes([x/127,y/FH,w/127,h/FH])
    X0,WA,XC,WC=10.5,34.0,101.5,24.0
    axA=axf(X0,y0,WA,H); axC=axf(XC,y0,WC,H); draw_traj2(axA); draw_chi2(axC)
    lab=bbox_mm(fig,axC.xaxis.label,FH); ytop=lab['y1']
    hs=[Line2D([],[],**LSTY[k]) for k in ('dav','rep','fuel','wp')]; ls=['Davey et al. (2016), Fig. 10.3','Davey model reproduced','Davey model + fuel model','Waypoint/airway hypothesis']
    leg=fig.legend(hs,ls,loc='upper left',bbox_to_anchor=(XLEG/127,ytop/FH),handlelength=2.0,handletextpad=0.5,labelspacing=0.3,borderaxespad=0,borderpad=0,fontsize=7,frameon=False)
    lb=bbox_mm(fig,leg,FH); hleg=lb['y1']-lb['y0']
    btop=ytop-hleg-1.3; hb=27.0; G3=10.5; hc=btop-hb-G3-y0
    axB=axf(XS,btop-hb,WS,hb); axG=axf(XS,y0,WS,hc); draw_lat_lin(axB); draw_lat_log(axG)
    for a_,s_ in ((axA,'(a)'),(axB,'(b)'),(axG,'(c)'),(axC,'(d)')): label_in(a_,s_)
    ktop=KEYH-0.3; rowh=3.55
    k1=fig.legend([Line2D([],[],color=TR_COL,lw=0.9),white_circle_key()],['Sampled posterior routes','Lowest chi-squared route'],loc='upper left',bbox_to_anchor=(0.5/127,ktop/FH),ncol=2,handlelength=1.8,handletextpad=0.5,columnspacing=1.1,borderaxespad=0,borderpad=0,fontsize=7,frameon=False)
    t=fig.text(0.5/127,(ktop-rowh)/FH,'PDF density:',fontsize=7,ha='left',va='top'); tb=bbox_mm(fig,t,FH)
    k2=fig.legend([Patch(fc=str(TINT_N[0.5]),ec='k',lw=0.4),Patch(fc=str(TINT_N[0.9]),ec='k',lw=0.4),Patch(fc=str(TINT_N[0.99]),ec='k',lw=LW99),Line2D([],[],color='k',lw=0.5,ls=SA_LS)],['50 %','90 %','99 %','Searched area'],loc='upper left',bbox_to_anchor=((tb['x1']+1.2)/127,(ktop-rowh)/FH),ncol=4,handlelength=1.6,handletextpad=0.4,columnspacing=1.0,borderaxespad=0,borderpad=0,fontsize=7,frameon=False)
    k3=fig.legend([Patch(fc='0.86',ec='0.45',lw=0.6),Line2D([],[],color='0',lw=1.3),Line2D([],[],color='0',lw=0.9,ls=(0,(4,1.6)))],['Davey model + fuel: posterior density','Davey model + fuel: chi-squared','Davey model, no fuel: chi-squared'],loc='upper right',bbox_to_anchor=(125.8/127,ktop/FH),handlelength=1.6,handletextpad=0.5,labelspacing=0.3,borderaxespad=0,borderpad=0,fontsize=7,frameon=False)
    fig.canvas.draw(); s=25.4/fig.dpi
    ext={n:(lambda b:(round(b.x0*s,1),round(b.x1*s,1),round(b.y0*s,1),round(b.y1*s,1)))(a.get_window_extent()) for n,a in (('davey_block',leg),('row1',k1),('row2_legend',k2),('chi_key',k3),('chi_label',axC.xaxis.label),('axC',axC),('axA',axA),('axB',axB),('axG',axG))}
    return fig,dict(FH=FH,hc=hc,btop=btop,hleg=hleg,ext=ext)
