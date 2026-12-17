"""Record of the functions that built the chi-squared / routes figures (flipped axes, overview, close-up, fourth-panel variants).
This is a source record from the working session, not a stand-alone script: it needs the session data objects (routes, profiles, arcs, hand-off weights).
Base script and inputs: chi2_routes_v2.py (artifact ccf7558e) and the Run J files named in the figure notes."""

# ---- draw_panel_a ----
def draw_panel_a(ax,flip=True,lab_fs=8):
    axd=ax.twiny(); axd.set_zorder(0); ax.set_zorder(1); ax.patch.set_visible(False)
    axd.fill_betweenx(dl[inside_dl],0,dd[inside_dl],color='0.86',lw=0); axd.plot(dd[inside_dl],dl[inside_dl],color='0.45',lw=0.6)
    axd.set_xlim(0,DTOP); axd.xaxis.set_major_locator(MultipleLocator(0.2)); axd.xaxis.set_minor_locator(MultipleLocator(0.1))
    ax.plot(nofuel,grid,color='0',lw=0.9,ls=(0,(4,1.6)),zorder=3); ax.plot(fuel,grid,color='0',lw=1.3,zorder=4)
    ax.axvline(REF,color='0.35',lw=0.6,ls=(0,(2,2)),zorder=2)
    ax.set_ylim(LAT0,LAT1); ax.set_xlim(0,20)
    ax.yaxis.set_major_locator(MultipleLocator(5)); ax.yaxis.set_minor_locator(MultipleLocator(1)); ax.yaxis.set_major_formatter(FuncFormatter(flat))
    ax.xaxis.set_major_locator(MultipleLocator(5)); ax.set_ylabel('Latitude',labelpad=2)
    if flip:
        ax.xaxis.tick_top(); ax.xaxis.set_label_position('top'); ax.set_xlabel('Smallest chi-squared',labelpad=2)
        ax.spines['bottom'].set_visible(False); ax.spines['top'].set_visible(True)
        axd.xaxis.set_ticks_position('bottom'); axd.xaxis.set_label_position('bottom'); axd.spines['bottom'].set_visible(True); axd.spines['top'].set_visible(False); axd.spines['right'].set_visible(False)
        axd.set_xlabel('Posterior density (per degree)',fontsize=7,labelpad=2); axd.tick_params(axis='x',labelsize=7,pad=1)
        ax.tick_params(axis='x',pad=1)
        ax.text(REF+0.5,-24.4-1.2,'Lowest\n+ 3.84',fontsize=7,color='0.25',ha='left',va='top')
    return axd

# ---- draw_close (original) ----
def draw_close(axm,turn_alpha=0.45,turn_lw=0.3,left_labels=False,xlab=True):
    axm.set_xlim(LON0,LON1); axm.set_ylim(LAT0,LAT1)
    for sp in ('top','right'): axm.spines[sp].set_visible(True)
    axm.xaxis.set_major_locator(MultipleLocator(5)); axm.xaxis.set_minor_locator(MultipleLocator(1)); axm.xaxis.set_major_formatter(FuncFormatter(flon))
    axm.yaxis.set_major_locator(MultipleLocator(5)); axm.yaxis.set_minor_locator(MultipleLocator(1))
    if left_labels: axm.yaxis.set_major_formatter(FuncFormatter(flat))
    else: axm.tick_params(axis='y',labelleft=False)
    axm.tick_params(axis='x',pad=1); axm.grid(True,which='major',color='0.85',lw=0.3,zorder=2.5)
    axm.imshow(IMG_CLOSE,extent=(LON0,LON1,LAT0,LAT1),origin='lower',cmap='gray',vmin=0,vmax=1,interpolation='bilinear',zorder=2,aspect='auto')
    lcn=LineCollection([RX[i,K2241:] for i in np.where(north)[0]],colors=[(DARK,DARK,DARK,turn_alpha)],linewidths=turn_lw,zorder=2.6); lcn.set_rasterized(True); axm.add_collection(lcn)
    for k,st in ARC_ST.items():
        a=arc_xy(k,-41,-23); axm.plot(a[:,0],a[:,1],zorder=3,solid_capstyle='butt',**st)
    axm.plot(RAD_BEST[:,0],RAD_BEST[:,1],color='0',lw=1.0,zorder=5,path_effects=[pe.Stroke(linewidth=2.4,foreground='white'),pe.Normal()])
    axm.annotate(f"{abs(row[5]):.1f}° S",xy=(row[6],row[5]),xytext=(row[6]+0.35,row[5]-0.25),fontsize=7,ha='left',va='top',zorder=6)
    if xlab: axm.set_xlabel('Longitude',labelpad=2)

# ---- draw_close (adds turn legs) ----
def draw_close(axm,turn_alpha=0.45,turn_lw=0.3,left_labels=False,xlab=True):
    _old_draw_close(axm,turn_alpha,turn_lw,left_labels,xlab)
    if LEGS:
        legs=[NR[i,kturn[i]:] for i in LEG_SEL]
        lc=LineCollection(legs,colors=[(DARK,DARK,DARK,LEG_A)],linewidths=LEG_LW,zorder=2.7); lc.set_rasterized(True); axm.add_collection(lc)

# ---- draw_overview (original) ----
def draw_overview(ax):
    lon0,lon1,lat0,lat1=OV
    ax.set_xlim(lon0,lon1); ax.set_ylim(lat0,lat1)
    for p in LANDP:
        xy=np.asarray(p.exterior.coords); ax.fill(xy[:,0],xy[:,1],facecolor='0.92',edgecolor='0.4',lw=0.3,zorder=1)
    ax.imshow(np.ma.masked_where(d_over<=0,IMG_OVER),extent=(78,108,-42,10),origin='lower',cmap='gray',vmin=0,vmax=1,interpolation='nearest',zorder=2,aspect='auto')
    ax.set_xlim(lon0,lon1); ax.set_ylim(lat0,lat1)
    lcn=LineCollection([RX[i,K2241:] for i in np.where(north)[0]],colors=[(DARK,DARK,DARK,0.62)],linewidths=0.35,zorder=2.6); lcn.set_rasterized(True); ax.add_collection(lcn)
    for k,st in ARC_ST.items():
        a=arc_xy(k,-42,9.5); ax.plot(a[:,0],a[:,1],zorder=3,solid_capstyle='butt',**{**st,'lw':st['lw']*(0.8 if k!='m0019b' else 0.9)})
    ax.plot(RAD_BEST[:,0],RAD_BEST[:,1],color='0',lw=0.9,zorder=5,path_effects=[pe.Stroke(linewidth=2.2,foreground='white'),pe.Normal()])
    ax.add_patch(Rectangle((LON0,LAT0),LON1-LON0,LAT1-LAT0,fill=False,edgecolor='0',lw=0.5,ls=(0,(3,1.5)),zorder=7))
    for (k,t_),x_,y_ in zip(MARK.items(),bx,by):
        ax.plot([x_],[y_],'o',ms=2.6,mfc='white',mec='k',mew=0.6,zorder=8)
        if k in ('19:41','20:41','21:41','22:41','23:15'):
            ax.text(x_+0.9,y_,k,fontsize=6.5,ha='left',va='center',zorder=9,path_effects=[pe.withStroke(linewidth=1.6,foreground='white')])
    ax.xaxis.set_major_locator(MultipleLocator(10)); ax.xaxis.set_minor_locator(MultipleLocator(5)); ax.yaxis.set_major_locator(MultipleLocator(10)); ax.yaxis.set_minor_locator(MultipleLocator(5))
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v,p: f"{v:.0f}° E")); ax.yaxis.set_major_formatter(FuncFormatter(lambda v,p: (f"{abs(v):.0f}° S" if v<0 else (f"{v:.0f}° N" if v>0 else "0°"))))
    ax.grid(True,which='major',color='0.85',lw=0.3,zorder=2.5)
    for sp in ('top','right'): ax.spines[sp].set_visible(True)
    ax.tick_params(axis='x',pad=1); ax.tick_params(axis='y',pad=1)

# ---- draw_overview (adds 00:11 label) ----
def draw_overview(ax):
    _old_draw_overview(ax)
    x_,y_=bx[-1],by[-1]
    ax.text(x_+0.9,y_,'00:11',fontsize=6.5,ha='left',va='center',zorder=9,path_effects=[pe.withStroke(linewidth=1.6,foreground='white')])

# ---- build_v1 ----
def build_v1(turn_alpha=0.45,turn_lw=0.3):
    X0,GAP,XR=11.0,2.5,1.5; span=127-X0-GAP-XR; WA=span*22/(22+53.6); WB=span-WA
    asp=np.cos(np.radians(0.5*(LAT0+LAT1))); H=WB*(LAT1-LAT0)/((LON1-LON0)*asp); BOT_KEY,BOT_AX,TOP=11.5,8.5,9.0; FH=BOT_KEY+BOT_AX+H+TOP
    fig=plt.figure(figsize=(127*MM,FH*MM)); y0=(BOT_KEY+BOT_AX)/FH
    ax=fig.add_axes([X0/127,y0,WA/127,H/FH]); axm=fig.add_axes([(X0+WA+GAP)/127,y0,WB/127,H/FH])
    draw_panel_a(ax,True); draw_close(axm,turn_alpha,turn_lw)
    label_in(ax,'(a)'); label_in(axm,'(b)')
    ky=BOT_KEY-0.5; keys_a(fig,0.5,ky,FH); xb=X0+WA+GAP; keys_routes(fig,xb,ky,FH); keys_arcs(fig,xb+52,ky,FH)
    return fig,dict(FH=FH,WA=WA,WB=WB,H=H)

# ---- build_v2 ----
def build_v2(kind='energy',turn_alpha=0.62,turn_lw=0.4,BOT_KEY=22.5,TOP=9.0,BOT_AX=8.5):
    FH=BOT_KEY+BOT_AX+H+TOP; fig=plt.figure(figsize=(127*MM,FH*MM)); y0=BOT_KEY+BOT_AX
    ax1=fig.add_axes([X0/127,y0/FH,WA1/127,H/FH]); x2=X0+WA1+GL; ax2=fig.add_axes([x2/127,y0/FH,W2/127,H/FH]); x3=x2+W2+GR
    ax3=fig.add_axes([x3/127,(y0+h2+G3)/FH,W3/127,h2/FH]); ax4=fig.add_axes([x3/127,y0/FH,W3/127,h2/FH])
    draw_panel_a(ax1,True); draw_overview(ax2); draw_close(ax3,turn_alpha,turn_lw,left_labels=True,xlab=False)
    Hh=None
    if kind=='descent': Hh=draw_descent4(ax4)
    elif kind=='pdf': draw_pdf4(ax4)
    elif kind=='energy': draw_energy4(ax4)
    elif kind=='timeimp': draw_timeimp(ax4)
    elif kind=='arcdist': draw_arcdist(ax4)
    for a_,s_ in ((ax1,'(a)'),(ax2,'(b)'),(ax3,'(c)'),(ax4,'(d)')):
        if a_ is ax4 and kind=='descent': label_in(a_,s_,x=0.03,y=0.985)
        else: label_in(a_,s_)
    ky=BOT_KEY-0.5
    keys_a(fig,0.5,ky,FH)
    kb(fig,[Patch(facecolor='0.6',edgecolor='none'),Line2D([],[],color='0',lw=1.0),Line2D([],[],**ARC_ST['m2241']),Line2D([],[],**ARC_ST['m0011']),Line2D([],[],**ARC_ST['m0019b']),Line2D([],[],color='0',lw=0.5,ls=(0,(3,1.5)))],
       ['Posterior routes','Lowest chi-squared route','5th arc, 22:41 UTC','6th arc, 00:11 UTC','7th arc, 00:19 UTC','Area of panel (c)'],46.0,ky,FH,hl=1.8)
    x4=84.0
    if kind in ('energy','timeimp','arcdist'):
        kb(fig,[Line2D([],[],**st) for _,_,st in CURVES_Q],[lab for _,lab,_ in CURVES_Q],x4,ky,FH,hl=2.0)
    elif kind=='pdf':
        kb(fig,[Patch(fc=str(TINTS[0.5]),ec='k',lw=0.4),Patch(fc=str(TINTS[0.9]),ec='k',lw=0.4),Patch(fc=str(TINTS[0.99]),ec='k',lw=0.4),Line2D([],[],color='k',lw=0.5),Line2D([],[],color='k',lw=0.5,ls=SA_LS)],
           ['50 % region','90 % region','99 % region','7th arc (sea level)','Searched area'],x4,ky,FH,hl=1.8)
    elif kind=='descent':
        kb(fig,[Hh['push'],Hh['roll'],Hh['alt'],Hh['norm'],Line2D([],[],color='0.35',lw=1.8,marker='D',ms=2.6)],['Push-overs','Roll-offs/upsets','Boeing 777, alternate','Boeing 777, normal','Steady descents/stalls'],x4,ky,FH,hl=1.8)
    return fig,dict(FH=FH,x3=x3,x2=x2)

# ---- draw_energy4 ----
def draw_energy4(ax):
    for nm,lab,st in CURVES_Q:
        x,c=ecdf_w(KE,nm); ax.plot(x,c,zorder=4,**st)
    ax.set_xscale('log'); ax.set_xlim(0.25,15); ax.set_ylim(0,1); ax.set_xticks([0.3,1,3,10]); ax.set_xticklabels(['0.3','1','3','10']); ax.minorticks_off()
    ax.set_yticks([0,0.5,1.0]); ax.set_yticklabels(['0','0.5','1.0']); style_small(ax,'Impact kinetic energy (GJ)','Cumulative probability')

# ---- draw_timeimp ----
def draw_timeimp(ax):
    for nm,lab,st in CURVES_Q:
        x,c=ecdf_w(T_imp,nm); ax.plot(x,c,zorder=4,**st)
    ax.set_xscale('log'); ax.set_xlim(20,3000); ax.set_ylim(0,1); ax.set_xticks([30,100,300,1000]); ax.set_xticklabels(['30','100','300','1000']); ax.minorticks_off()
    ax.set_yticks([0,0.5,1.0]); ax.set_yticklabels(['0','0.5','1.0']); style_small(ax,'Time to impact after 00:19:29 (s)','Cumulative probability')

# ---- draw_arcdist ----
def draw_arcdist(ax):
    for nm,lab,st in CURVES_Q:
        x,c=ecdf_w(ARCD,nm); ax.plot(x,c,zorder=4,**st)
    ax.axvline(0,color='0.5',lw=0.5,ls=(0,(2,2)),zorder=1)
    ax.set_xlim(-30,90); ax.set_ylim(0,1); ax.set_xticks([-20,0,30,60]); ax.set_yticks([0,0.5,1.0]); ax.set_yticklabels(['0','0.5','1.0'])
    style_small(ax,'Distance from the 7th arc (NM)','Cumulative probability')

# ---- draw_pdf4 ----
def draw_pdf4(ax):
    d,lev=contours_for('D7'); big=d.max()*1.01
    for p in (0.99,0.9,0.5):
        l=lev[p]; m=d>=l; k=clean_mask(m); d2=d.copy(); d2[m&~k]=0.0
        ax.contourf(E.XC,E.YC,d2,levels=[l,big],colors=[str(TINTS[p])],zorder=2); ax.contour(E.XC,E.YC,d2,levels=[l],colors='k',linewidths=(0.5 if p==0.5 else 0.35),zorder=3)
    for s in SA_SEGS: ax.plot(s[:,0],s[:,1],color='k',ls=SA_LS,lw=0.5,zorder=8)
    ax.plot(ARC_LON,ARC_LAT,color='k',lw=0.5,zorder=9)
    ax.set_xlim(LON0,LON1); ax.set_ylim(-40.5,-23.0); ax.xaxis.set_major_locator(MultipleLocator(5)); ax.xaxis.set_minor_locator(MultipleLocator(1)); ax.xaxis.set_major_formatter(FuncFormatter(flon))
    ax.yaxis.set_major_locator(MultipleLocator(5)); ax.yaxis.set_minor_locator(MultipleLocator(1)); ax.yaxis.set_major_formatter(FuncFormatter(flat))
    ax.grid(True,which='major',color='0.85',lw=0.3,zorder=0.5); ax.set_axisbelow(True); ax.tick_params(labelsize=7,length=2.2,width=0.5,pad=1.2)
    for sp in ('top','right'): ax.spines[sp].set_visible(True)

# ---- draw_descent4 ----
def draw_descent4(ax):
    B.group_runs=group_runs_stage
    try:
        Hh=B.draw_areas(ax,colour=False)
    finally:
        B.group_runs=_orig_group_runs
    B.draw_steady(ax,lw=1.5,ms=2.2); ax.plot([0,60],[0,60],color='0.5',lw=0.4,ls=':',zorder=0); B.draw_markers(ax,ms=3.4,mew=0.9)
    ax.set_xlim(0,25); ax.set_ylim(0,20); ax.set_xticks(np.arange(0,26,5)); ax.set_yticks(np.arange(0,21,5))
    style_small(ax,'Rate 8 s later (1000 ft/min)','Initial rate (1000 ft/min)',lab_fs=7)
    halo_=[pe.withStroke(linewidth=1.8,foreground='white')]
    fig_=ax.figure; rend=fig_.canvas.get_renderer()
    ax.text(5.0,17.2,"00:19 BFO",fontsize=6.5,ha='left',va='center',zorder=21)
    for key,xy,(tx,ty,lab) in (('hol',(18.83,8.59),(5.0,15.0,"Holland bias")),('rec',(14.86,4.35),(5.0,12.8,"As recorded"))):
        t=ax.text(tx,ty,lab,fontsize=6.5,ha='left',va='center',zorder=21); fig_.canvas.draw(); bb=t.get_window_extent(rend)
        p0=np.array([bb.x1+1.2*fig_.dpi/72,0.5*(bb.y0+bb.y1)]); p1=np.array(ax.transData.transform(xy)); u=(p1-p0)/np.linalg.norm(p1-p0); p1=p1-u*(3.4*fig_.dpi/72)
        d0=ax.transData.inverted().transform(p0); d1=ax.transData.inverted().transform(p1); ln,=ax.plot([d0[0],d1[0]],[d0[1],d1[1]],color='k',lw=0.45,zorder=21,solid_capstyle='butt'); ln.set_path_effects(halo_)
    return Hh

# ---- save_fig ----
def save_fig(fig,name,cap,note,outd):
    shutil.rmtree(outd,ignore_errors=True)
    JH.save_jon(fig,name,cap,note,outdir=outd); plt.close('all')
    for s in ('-word.png','-proof.png','-working.png'):
        p=f"{outd}/{name}{s}"; Image.open(p).convert('L').save(p,dpi=(600,600))
    nl,sz=compose_working(f"{outd}/{name}-word.png",note,f"{outd}/{name}-working.png")
    w=Image.open(f"{outd}/{name}-word.png"); wk=Image.open(f"{outd}/{name}-working.png"); pg=pypdf.PdfReader(f"{outd}/{name}.pdf").pages[0]
    return dict(name=name,modes=[Image.open(f"{outd}/{name}{s}").mode for s in ('-word.png','-proof.png','-working.png')],w_mm=round(w.size[0]/600*25.4,2),h_mm=round(w.size[1]/600*25.4,2),
                band=round((wk.size[1]-w.size[1])/wk.size[1]*100,1),lines=nl,fonts=sorted({x.get_object()['/BaseFont'] for x in pg['/Resources'].get('/Font',{}).values()}),
                grey=JH.greyscale_check(f"{outd}/{name}-word.png"),pdf_mm=[round(float(x)/72*25.4,2) for x in (pg.mediabox.width,pg.mediabox.height)])

# ---- compose_working ----
def compose_working(word_png,note,out,size_pt=6.5,spacing=1.2,top_in=0.06,bot_in=0.05,side_in=0.05):
    base=Image.open(word_png).convert('L'); px=int(size_pt/72*600)
    font=ImageFont.truetype('/System/Library/Fonts/Supplemental/Times New Roman.ttf',px)
    d0=ImageDraw.Draw(base); maxw=base.width-2*int(side_in*600)
    words=_re.split(r'[ \t\n\r]+',note.strip()); lines=[]; cur=''
    for w_ in words:
        t=(cur+' '+w_).strip()
        if d0.textlength(t,font=font)<=maxw: cur=t
        else: lines.append(cur); cur=w_
    lines.append(cur)
    h=int(len(lines)*px*spacing+(top_in+bot_in)*600)
    cv=Image.new('L',(base.width,base.height+h),255); cv.paste(base,(0,0)); d=ImageDraw.Draw(cv); y=base.height+int(top_in*600)
    for ln in lines: d.text((int(side_in*600),y),ln,fill=0,font=font); y+=int(px*spacing)
    cv.save(out,dpi=(600,600)); return len(lines),px

# ---- turn-leg selection ----
# headings from RX[north]; for vertices after 22:41:49 the strongest left turn (most negative heading change) is kturn; routes with turn < -20 deg get an extra leg NR[i,kturn:]
