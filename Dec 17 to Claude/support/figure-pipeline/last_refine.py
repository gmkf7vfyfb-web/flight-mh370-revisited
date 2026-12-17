from pathlib import Path
p=Path('paper_panels.py');s=p.read_text()
s=s.replace("dt.plot(fita['min'],-fita.lat_band_centre_deg,c='.45',lw=.8,ls='--')","dt.plot(fita['min'],-fita.lat_band_centre_deg,c='.52',lw=.7,ls='-.')\n  vv=fitn[fitn.family=='Davey model + fuel'];dt.plot(vv.min_chi2,-vv.lat_band_centre_deg,c='.42',lw=.75,ls='--')\n  dt.axvline(vv.min_chi2.min()+3.84,ls=':',c='.65',lw=.55)")
s=s.replace("if wp:hd.append(L((0,(1,1))));tx.append('Waypoints + Suomi fit (d)')","hd.append(L('-.','.52'));tx.append('Draft no-fuel fit (d)')\n  if wp:hd.append(L((0,(1,1))));tx.append('Waypoints + Suomi fit (d)')")
s=s.replace("L(c='k',m='o')","Line2D([],[],color='black',marker='o',ms=3,mfc='white',lw=.7)")
p.write_text(s)
p=Path('artwork.py');s=p.read_text().replace("pdf(a,maps['D7flight'],only90=True);mapax(a,(86.3,102.5,-39.7,-27.4))","pdf(a,np.load(ROOT/'df-large-radar-spatial.npz')['D7drift'],only90=True);mapax(a,(86.3,103,-40.5,-25.5))")
p.write_text(s)
