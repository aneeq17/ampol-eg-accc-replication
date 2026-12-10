import json, numpy as np, pandas as pd, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False,'axes.grid':True,'grid.alpha':.25})
NAVY='#1f3b63'; ORANGE='#d9822b'; GREY='#8a8f98'; GREEN='#3a8f5c'
rep=pd.read_csv('data/replication.csv')
sc=pd.read_csv('data/screen_clean.csv')

# 1 replication
fig,axs=plt.subplots(1,2,figsize=(10,4.3))
for ax,(mine,acc,lab,lim) in zip(axs,[('post_share','accc_post','Post-merger Ampol share of sites (%)',(20,80)),('HHI_post','accc_HHI','Post-merger HHI',(1000,6500))]):
    exact=(rep[mine]==rep[acc])
    ax.plot(lim,lim,color=GREY,ls='--',lw=1)
    ax.scatter(rep[acc][exact],rep[mine][exact],color=NAVY,s=40,label='Exact match',zorder=3)
    ax.scatter(rep[acc][~exact],rep[mine][~exact],color=ORANGE,s=40,label='Differs',zorder=3)
    for _,r in rep[~exact].iterrows(): ax.annotate(r['market'].split(' (')[0],(r[acc],r[mine]),fontsize=7,xytext=(4,-3),textcoords='offset points',color='#444')
    ax.set_xlim(lim); ax.set_ylim(lim); ax.set_xlabel('ACCC, Attachment A'); ax.set_ylabel('My replication (FuelCheck)'); ax.set_title(lab,loc='left',fontsize=10,fontweight='bold')
axs[0].legend(frameon=False,fontsize=8,loc='upper left')
fig.suptitle('Replicating the ACCC\'s 19 NSW local markets from public data',x=0.01,ha='left',fontsize=11,fontweight='bold')
fig.text(0.01,0.01,'3km radius (5km or 10km where the ACCC used them). Site counts by operator from NSW FuelCheck. Moama differs because Echuca (VIC) sites are not in NSW data.',fontsize=7,color='#555')
fig.tight_layout(rect=(0,0.04,1,0.95)); fig.savefig('charts/replication.png',dpi=200); plt.close()
# 2 screen scatter Sydney zoom + NSW
fig,axs=plt.subplots(1,2,figsize=(10,5),gridspec_kw={'width_ratios':[1,1.15]})
for ax,(xl,yl,t) in zip(axs,[((140.8,153.8),(-37.6,-28.0),'All NSW EG sites'),((150.55,151.4),(-34.2,-33.6),'Greater Sydney')]):
    s=sc
    cats=[(s[(s.flag==0)&(s.accc==0)],GREY,'Not flagged, not divested',15),(s[(s.flag==1)&(s.accc==0)],ORANGE,'My screen flags, ACCC cleared',30),(s[(s.flag==1)&(s.accc==1)],NAVY,'Both: flagged and divested',40),(s[(s.flag==0)&(s.accc==1)],GREEN,'ACCC divested, my screen missed',40)]
    for d,c,l,sz in cats: ax.scatter(d.lon,d.lat,s=sz,color=c,label=l,edgecolor='white',lw=.5,zorder=3)
    ax.set_xlim(xl); ax.set_ylim(yl); ax.set_title(t,loc='left',fontsize=10,fontweight='bold'); ax.set_xticks([]); ax.set_yticks([]); ax.grid(False)
    for sp in ax.spines.values(): sp.set_visible(True); sp.set_color('#ccc')
    if t=='Greater Sydney':
        for _,r in s[(s.accc==1)|(s.flag==1)].iterrows():
            if xl[0]<r.lon<xl[1] and yl[0]<r.lat<yl[1]: ax.annotate(r['name'].split(' (')[0],(r.lon,r.lat),fontsize=6.5,xytext=(3,2),textcoords='offset points',color='#333')
axs[0].legend(frameon=False,fontsize=7.5,loc='lower left')
fig.suptitle('Where the screen and the ACCC agree',x=0.01,ha='left',fontsize=11,fontweight='bold')
fig.text(0.01,0.01,'Flag = post-merger Ampol share >= 40%, HHI > 2,000 and change in HHI > 200, the ACCC\'s own indicators. 157 NSW EG sites.',fontsize=7,color='#555')
fig.tight_layout(rect=(0,0.03,1,0.95)); fig.savefig('charts/screen_map.png',dpi=200); plt.close()
# 3 prices
w=json.load(open('data/weekly_relative_prices.json'))
x=np.arange(47); E1=np.array(w['E1']); E2=np.array(w['E2']); E3=np.array(w['E3'])
fig,ax=plt.subplots(figsize=(9,4))
ax.axvspan(25.7,46.5,color='#f3f4f6',zorder=0)
ax.plot(x,E1-E3,color=NAVY,lw=2,marker='o',ms=3,label='Retained EG sites in concentrated markets (18)')
ax.plot(x,E2-E3,color=GREY,lw=1.4,ls='--',label='EG sites being divested to Metro (14)')
ax.axhline(0,color='black',lw=.6); ax.axvline(25.7,color=ORANGE,lw=1.3)
ax.text(26,ax.get_ylim()[1]*0.92 if ax.get_ylim()[1]>0 else 5,'Ampol completes\n30 Jun 2026',fontsize=8,color='#444',va='top')
for lo,hi in [(0,25),(28,46)]:
    m=(E1-E3)[lo:hi+1].mean(); ax.hlines(m,lo,hi,color=NAVY,lw=1,ls=':')
mon=['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov']
ax.set_xticks([i*30.4/7 for i in range(11)]); ax.set_xticklabels([m+' 26' for m in mon],fontsize=8)
ax.set_ylabel('U91 price gap vs other EG sites (cpl)')
ax.set_title('The discount at EG sites in concentrated markets narrowed after Ampol took over',loc='left',fontsize=11,fontweight='bold')
ax.legend(frameon=False,fontsize=8,loc='upper center',bbox_to_anchor=(0.32,1.0))
fig.text(0.01,0.01,'Weekly mean of each station\'s daily U91 price minus the leave-one-out average of its region that day. Dotted lines: period averages. Source: NSW FuelCheck price history.',fontsize=7,color='#555')
fig.tight_layout(rect=(0,0.04,1,1)); fig.savefig('charts/price_gap.png',dpi=200); plt.close()
print('ok', ((E1-E3)[28:47].mean()-(E1-E3)[0:26].mean()).round(2))
