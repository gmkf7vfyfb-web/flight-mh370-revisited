from pathlib import Path
p=Path('paper_panels.py');t=p.read_text().replace("xlim=(0,.48),xlabel=", "xlim=(0,max(.48,1.04*dens[(lat>24)&(lat<40.5)].max())),xlabel=").replace("d.set_xticks([0,.2,.4])","d.xaxis.set_major_locator(MultipleLocator(.25))")
t=t.replace("dt.set_xlim(0,top);lab(dt,'d')","dt.set_xlim(0,top);dt.xaxis.set_major_locator(MultipleLocator(5));lab(dt,'d')")
t=t.replace("f.legends[0].get_texts()[2].set_text", "f.set_figheight((h+3.6)*MM)\n for a in f.axes[:3]:\n  loc=a.get_position(); a.set_position([loc.x0,(loc.y0*h+3.6)/(h+3.6),loc.width,loc.height*h/(h+3.6)])\n f.legends[0].get_texts()[2].set_text")
# Show the three original reference curves in the linear panel. Waypoint comparisons are specifically requested in all three revised panels.
p.write_text(t)
p=Path('artwork.py');t=p.read_text().replace("figsize=(127*MM,68*MM));f.subplots_adjust(.095,.205,.992,.955","figsize=(127*MM,71*MM));f.subplots_adjust(.095,.275,.992,.955").replace("figsize=(127*MM,59*MM));f.subplots_adjust(.09,.27,.995,.96","figsize=(127*MM,65*MM));f.subplots_adjust(.09,.36,.980,.96").replace("bbox_to_anchor=(.5,-.01)","bbox_to_anchor=(.5,.010)")
t=t.replace("mapax(a,(86.3,102.5,-39.7,-27.4));lab(a,'c')","mapax(a,(86.3,102.5,-39.7,-27.4));a.set_aspect('auto');lab(a,'c')")
p.write_text(t)
