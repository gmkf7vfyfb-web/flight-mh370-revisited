"""Make a static interval figure from the saved conditional quantiles."""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import pandas as pd
from pathlib import Path
B=Path(__file__).resolve().parent
a=pd.read_csv(B/'signal-inferences.csv')
a=a[(a.model=='D10')&(a.speed==1.48)].set_index('signal')
def convert(t):
    h,m,s=map(int,t.split(':'));return m+s/60
rows=[('Cocos','Cocos','00:52:30'),('Cocos + Mauritius','Cocos and Mauritius','both windows'),('Mauritius','Mauritius','01:02:50'),('Christmas','Christmas Island','00:57:41'),('Amsterdam early','Amsterdam Island','00:37:00'),('Amsterdam late','Amsterdam Island','00:54:10'),('Diego Garcia','Diego Garcia','01:08:50'),('B','Royer event B','published origin')]
ink='#132f41'; gray='#4e6877';teal='#037e72'; orange='#b14a16'
fig=plt.figure(figsize=(13.3,6.7),facecolor='white')
fig.text(.042,.926,'Which impact times and arc positions fit the station clocks?',weight='bold',fontsize=19,color=ink)
fig.text(.042,.871,'8 March 2014   /   Holland-bias flight weights   /   1.48 km/s   /   Points show medians and lines show the central 90% of compatible weight.',fontsize=11,color=gray)
for x,txt in [(.042,'Seismograph'),(.222,'Arrival UTC'),(.345,'Impact time UTC'),(.695,'Seventh-arc latitude')]:
    fig.text(x,.792,txt,fontsize=11,weight='bold',color=ink)
for j,(x,lim,xt,labels) in enumerate([(.345,(18.4,40.3),range(20,41,5),['00:%02d'%m for m in range(20,41,5)]),(.695,(21.8,40.6),[24,28,32,36,40],[f'{v}°S' for v in (24,28,32,36,40)])]):
    ax=fig.add_axes([x,.218,.269,.541])
    ax.set_xlim(lim);ax.set_ylim(-.5,7.5);ax.set_xticks(list(xt),labels);ax.set_yticks([])
    ax.tick_params(axis='x',labelsize=10,colors=gray,length=0,pad=7);ax.grid(axis='x',color='#d7e2e7',lw=.7)
    for sp in ax.spines.values():sp.set_visible(False)
    for i,(key,label,clock) in enumerate(rows):
        y=7-i;c=orange if key=='B' else teal if i<=1 else '#345b79'
        if j==0:
            Y=.218+(y+.5)*.541/8
            fig.text(.042,Y,label,fontsize=10.8,color=c,va='center',weight='bold' if i<=1 else 'normal')
            fig.text(.222,Y,clock,fontsize=9.7,color=gray,va='center')
        if key=='B':v=[21.51,32.34003][j]
        else:
            r=a.loc[key];vs=[convert(r['impact'+p]) if j==0 else r['arc_S'+p] for p in ['05','50','95']]
            v=vs[1];ax.plot([vs[0],vs[2]],[y,y],color=c,lw=3,solid_capstyle='round',alpha=.75)
        ax.scatter(v,y,s=65,marker='D' if key=='B' else 'o',color=c,edgecolor='white',zorder=4)
fig.text(.042,.106,'Royer B is a separate hydroacoustic source. Its projected point is 492 km from its reported position. The diamond gives no uncertainty interval.',fontsize=10.2,color=orange)
fig.text(.042,.058,'The intervals describe flight samples conditional on timing. They do not identify a source. The two panels show separate marginal distributions.',fontsize=10.2,color=gray)
fig.savefig(B/'impact-timing-and-arc.png',dpi=155)
