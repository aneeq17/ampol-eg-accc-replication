import json, pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter
F=lambda **k: Font(name='Arial',**k); BLUE=F(color='0000FF'); BOLD=F(bold=True); GREEN=F(color='008000')
HDR=PatternFill('solid',fgColor='1F3B63'); HF=F(bold=True,color='FFFFFF'); YEL=PatternFill('solid',fgColor='FFFF00')
def header(ws,row,vals,col=1):
    for j,v in enumerate(vals,col):
        c=ws.cell(row=row,column=j,value=v); c.font=HF; c.fill=HDR; c.alignment=Alignment(wrap_text=True,vertical='center')
def widths(ws,w):
    for i,x in enumerate(w,1): ws.column_dimensions[get_column_letter(i)].width=x
wb=Workbook(); ws=wb.active; ws.title='README'
L=[('Ampol / EG Australia: replicating the ACCC local market screen with NSW FuelCheck',True),('Companion workbook. Aneeq Mohamed, December 2026.',False),('',False),
('What this does',True),('1. Rebuilds the ACCC\'s 19 NSW local markets (Phase 2 determination, 2 June 2026, Attachment A) from public FuelCheck station locations and brands.',False),
('2. Runs the same screen across all 157 NSW EG sites to see which markets it flags and how that compares with the 41-site divestment.',False),
('3. Tests whether prices moved after completion on 30 June 2026, using FuelCheck price history (U91, Jan to Nov 2026).',False),('',False),
('Data',True),('Station locations and brands: NSW FuelCheck app API, read 11 December 2026 (2,408 stations). Pre-merger EG network rebuilt from FuelCheck price history (172 EG Ampol addresses, Jan to Jun 2026).',False),
('Prices: FuelCheck Price History monthly files, Data.NSW, November 2025 to November 2026 (U91, 301,174 price updates).',False),('',False),
('Sheets',True),('Thresholds: change the yellow cells to rerun the screen. Screen: every NSW EG site with its local market metrics and a live flag formula. Replication: my numbers vs the ACCC\'s. Price_test: weekly price gaps and the before/after comparisons.',False),
('Colour code: blue = values from the extraction pipeline; black = formulas; yellow = assumptions you can change.',False)]
for i,(t,b) in enumerate(L,1): ws.cell(i,1,t).font=F(bold=b,size=14 if i==1 else 10)
widths(ws,[150])
# Thresholds
th=wb.create_sheet('Thresholds')
th['A1']='Screen thresholds (ACCC Phase 2 indicators, paras 5.24 to 5.26)'; th['A1'].font=BOLD
for r,(lab,v,fmt) in enumerate([('Post-merger Ampol site share at least (%)',40,'0'),('Post-merger HHI above',2000,'#,##0'),('Change in HHI above',200,'#,##0')],3):
    th.cell(r,1,lab); c=th.cell(r,2,v); c.font=BLUE; c.fill=YEL; c.number_format=fmt
th['A7']='Results'; th['A7'].font=BOLD
th['A8']='EG sites flagged'; th['B8']='=COUNTIF(Screen!M2:M158,1)'
th['A9']='Flagged and divested by ACCC (true positives)'; th['B9']='=COUNTIFS(Screen!M2:M158,1,Screen!L2:L158,1)'
th['A10']='ACCC-divested sites in screen'; th['B10']='=COUNTIF(Screen!L2:L158,1)'
th['A11']='Recall (share of ACCC sites flagged)'; th['B11']='=B9/B10'; th['B11'].number_format='0%'
th['A12']='Precision (share of flags the ACCC divested)'; th['B12']='=IF(B8=0,0,B9/B8)'; th['B12'].number_format='0%'
widths(th,[48,12])
# Screen
s=pd.read_csv('data/screen_clean.csv')
sc=wb.create_sheet('Screen')
header(sc,1,['FuelCheck ID','EG site','Radius (km)','Sites in market','Ampol sites','EG sites','Pre share (%)','Post share (%)','Post HHI','Change in HHI','Latitude','ACCC divested (1=yes)','Flag (live formula)'])
for i,r in s.iterrows():
    row=i+2
    for j,col in enumerate(['id','name','r_km','N','amp','eg','pre_share','post_share','HHI_post','dHHI','lat','accc'],1):
        c=sc.cell(row,j,r[col]); 
        if j>2: c.font=BLUE
    sc.cell(row,13,f'=IF(AND(H{row}>=Thresholds!$B$3,I{row}>Thresholds!$B$4,J{row}>Thresholds!$B$5),1,0)')
widths(sc,[11,24,9,9,9,9,9,9,9,10,10,12,12]); sc.freeze_panes='C2'
# Replication
rep=pd.read_csv('data/replication.csv'); rp=wb.create_sheet('Replication')
header(rp,1,['Local market','Radius (km)','Sites','Ampol','EG','My pre share','My post share','My HHI','My dHHI','ACCC pre','ACCC post','ACCC HHI','ACCC dHHI','Post share diff','HHI diff','Shares exact?'])
for i,r in rep.iterrows():
    row=i+2; rp.cell(row,1,r.market)
    for j,col in enumerate(['radius_km','N','ampol','eg','pre_share','post_share','HHI_post','dHHI','accc_pre','accc_post','accc_HHI','accc_dHHI'],2): rp.cell(row,j,r[col]).font=BLUE
    rp.cell(row,14,f'=G{row}-K{row}'); rp.cell(row,15,f'=H{row}-L{row}'); rp.cell(row,16,f'=IF(AND(F{row}=J{row},G{row}=K{row}),"Yes","No")')
n=len(rep)+1
rp.cell(n+2,1,'Markets with exact share match').font=BOLD; rp.cell(n+2,2,f'=COUNTIF(P2:P{n},"Yes")')
rp.cell(n+3,1,'Mean absolute error, post share (pts)').font=BOLD; rp.cell(n+3,2,f'=SUMPRODUCT(ABS(N2:N{n}))/COUNT(N2:N{n})'); rp.cell(n+3,2).number_format='0.0'
rp.cell(n+4,1,'Moama differs because the ACCC market includes Echuca (VIC) sites, which NSW FuelCheck does not cover.').font=F(italic=True,size=9)
widths(rp,[28]+[10]*15)
# Price test
w=json.load(open('data/weekly_relative_prices.json')); pt=wb.create_sheet('Price_test')
groups=['E1','E2','E3','A1','A0','R1','R0']
header(pt,1,['Week','Week starting']+[f'{g} rel. price (cpl)' for g in groups]+['E1 minus E3','E2 minus E3','Post?'])
import datetime
for i in range(47):
    row=i+2; pt.cell(row,1,i); d=datetime.date(2026,1,1)+datetime.timedelta(days=7*i); c=pt.cell(row,2,d); c.number_format='d mmm yy'
    for j,g in enumerate(groups,3): c=pt.cell(row,j,w[g][i]); c.font=BLUE; c.number_format='0.00'
    pt.cell(row,10,f'=C{row}-E{row}').number_format='0.00'; pt.cell(row,11,f'=D{row}-E{row}').number_format='0.00'
    pt.cell(row,12,'=IF(A{0}>=28,1,IF(A{0}<=25,0,""))'.format(row))
r0=51; pt.cell(r0,1,'Before vs after (weeks 0-25 vs 28-46)').font=BOLD
labs=[('E1 minus E3, before','=AVERAGEIF($L$2:$L$48,0,J2:J48)'),('E1 minus E3, after','=AVERAGEIF($L$2:$L$48,1,J2:J48)'),('Change (cpl)','=B53-B52'),
      ('E2 minus E3, before','=AVERAGEIF($L$2:$L$48,0,K2:K48)'),('E2 minus E3, after','=AVERAGEIF($L$2:$L$48,1,K2:K48)'),('Change (cpl)','=B56-B55'),
      ('Robustness: E1 minus E3 using Jan to Mar only as before','=AVERAGE(J2:J14)'),('Change vs after','=B53-B58')]
for k,(lab,f) in enumerate(labs,52): pt.cell(k,1,lab); c=pt.cell(k,2,f); c.number_format='0.00'
sd=w['station_did']; pt.cell(62,1,'Station-level changes (post minus pre, relative price, cpl)').font=BOLD
header(pt,63,['Group','Stations','Mean change','SE','Diff vs R0','t-stat'])
names={'E1':'E1 retained EG, concentrated','E2':'E2 EG being divested','E3':'E3 other EG','A1':'A1 Ampol near E1','A0':'A0 other Ampol','R1':'R1 rivals near E1','R2':'R2 rivals near divested','R0':'R0 all other stations'}
for k,g in enumerate(['E1','E2','E3','A1','A0','R1','R2','R0'],64):
    pt.cell(k,1,names[g])
    for j,v in enumerate(sd[g],2): c=pt.cell(k,j,v); c.font=BLUE; c.number_format='0.00' if j>2 else '0'
    pt.cell(k,5,f'=C{k}-$C$71').number_format='0.00'; pt.cell(k,6,f'=IF(D{k}=0,0,E{k}/SQRT(D{k}^2+$D$71^2))').number_format='0.0'
pt.cell(73,1,'E1 vs E3 (within-EG comparison)').font=BOLD; pt.cell(73,2,'=C64-C66').number_format='0.00'; pt.cell(73,3,'=SQRT(D64^2+D66^2)').number_format='0.00'; pt.cell(73,4,'=B73/C73').number_format='0.0'
pt.cell(74,1,'Permutation p-value, E1 vs random EG draws (5,000 draws)'); c=pt.cell(74,2,sd['perm_p_E1']); c.font=BLUE; c.number_format='0.000'
widths(pt,[44,12]+[11]*10); pt.freeze_panes='C2'
for sh in wb.worksheets:
    for row in sh.iter_rows():
        for c in row:
            if c.font.name!='Arial': c.font=Font(name='Arial',bold=c.font.bold,italic=c.font.italic,color=c.font.color,size=c.font.size)
wb.save('Ampol_EG_Local_Markets.xlsx'); print('saved')
