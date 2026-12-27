from pathlib import Path
import json
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
p=Path('signed_panel_results/qwen17_numeric_sensitivity.json')
records=json.loads(p.read_text(encoding='utf8'))
assert len(records)==4
names=['8 midpoints, central diff.','32 midpoints, central diff.','32 intervals, adjacent secants']
by=[]
for r in records:
 d=r['methods']; by.append([d[next(k for k in d if q in k and (tail is None or k.endswith(tail)))] for q,tail in [('.m8.',None),('.m32.','eps0.015625.jsonl'),('.m32.','.secant.jsonl')]])
y=np.array([[d['mean_abs_defect'] for d in obs] for obs in by])
plt.rcParams.update({'font.size':10,'font.family':'DejaVu Sans','pdf.fonttype':42})
f,ax=plt.subplots(1,2,figsize=(8.2,3.2),gridspec_kw={'width_ratios':[1.4,1]})
for i,yy in enumerate(y): ax[0].plot(range(3),yy,marker='o',lw=1.25,label=records[i]['id'].split(':')[1]+' / '+records[i]['id'].split(':')[2])
ax[0].plot(range(3),y.mean(0),marker='D',ls='--',color='#181818',label='Pair mean',lw=1.4)
ax[0].set_yscale('log');ax[0].set_xticks(range(3),[r'8 central',r'32 central',r'32 secant'])
ax[0].set_ylabel('Mean absolute closure defect (logits)')
ax[0].set_title('A. Numerical closure',loc='left',fontweight='bold');ax[0].grid(alpha=.18,axis='y')
ax[0].legend(fontsize=8,loc='upper right',ncol=2,frameon=False)
M=np.array([[len(set(o[a]['top3_midcut']) & set(o[b]['top3_midcut'])) for a,b in [(0,1),(0,2),(1,2)]] for o in by])
ax[1].imshow(M,cmap=ListedColormap(['#ffffff','#ecf2f7','#a7bed3','#2c5378']),vmin=0,vmax=3,aspect='auto')
ax[1].set_xticks(range(3),['C8 / C32','C8 / S32','C32 / S32'])
ax[1].set_yticks(range(4),[r['id'].split(':')[1]+' / '+r['id'].split(':')[2] for r in records])
ax[1].set_title('B. Shared top-three positions',loc='left',fontweight='bold')
ax[1].set_xlabel('C = central; S = secant')
ax[1].set_ylabel('Family / world')
for i,row in enumerate(M):
 for j,m in enumerate(row):ax[1].text(j,i,f'{m}/3',ha='center',va='center',color='white' if m>=3 else 'black')
f.tight_layout(pad=1.2)
f.savefig('mech_closure.pdf',bbox_inches='tight',metadata={'Title':'Signed rollout numerical sensitivity'})
f.savefig('mech_closure.png',dpi=200,bbox_inches='tight')
print('mean',y.mean(0),'overlap',M.tolist())
