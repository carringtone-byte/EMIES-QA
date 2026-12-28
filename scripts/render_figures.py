"""Render publication figures from archived tables; no inference or model downloads."""
from pathlib import Path
import csv, json, collections
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'results/figures'
EXT=ROOT/'extended_experiments'
OUT.mkdir(exist_ok=True)
TEAL='#216b74'; ORANGE='#bf6b40'; NAVY='#26384c'; GRID='#dbe2e8'
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.titlesize':12,
    'axes.titleweight':'bold','axes.labelcolor':NAVY,'text.color':NAVY,
    'axes.edgecolor':'#a6b2be','xtick.color':NAVY,'ytick.color':NAVY,
    'axes.spines.top':False,'axes.spines.right':False,'svg.fonttype':'none',
    'figure.facecolor':'white','axes.facecolor':'white'})
def records(path):
    with path.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def export(fig,name):
    fig.savefig(OUT/(name+'.png'),dpi=300,bbox_inches='tight',facecolor='white',metadata={'Software':'Matplotlib'})
    fig.savefig(OUT/(name+'.svg'),bbox_inches='tight',facecolor='white',metadata={'Date':None,'Creator':'Research artifact'})
    plt.close(fig)
def counts(ax,bars):
    for rect in bars:
        v=rect.get_height()
        ax.text(rect.get_x()+rect.get_width()/2,v+.65,f'{int(v)}/24',ha='center',va='bottom',fontsize=10)
def count_axis(ax):
    ax.set_ylim(0,26);ax.set_yticks([0,6,12,18,24]); ax.grid(axis='y',color=GRID,linewidth=.7);ax.set_axisbelow(True)
    ax.set_ylabel('Correct ledger answers (out of 24)')

# Original contrast, same fixed denominator.
panel=records(ROOT/'results/primary_panel.csv')
rows={r['language']:r for r in panel if r['checkpoint']=='Qwen3-4B'}
fig,ax=plt.subplots(figsize=(7.5,3.6),layout='constrained')
x=np.arange(2);w=.32
for i,(key,label,col) in enumerate([('neutral_ledger_correct','No field cue',TEAL),('mention_ledger_correct','Field mentioned',ORANGE)]):
    counts(ax,ax.bar(x+(i-.5)*w,[int(rows[l][key]) for l in ('en','sw')],w,label=label,color=col))
ax.set_xticks(x,['English','Kiswahili']);count_axis(ax);ax.set_title('Original ledger accuracy | Qwen3-4B',loc='left',pad=12)
ax.legend(frameon=False,loc='upper right',ncol=2);export(fig,'ledger_accuracy')

# Exact whitespace intervention.
ws=records(EXT/'exp1/analysis/whitespace_cells.csv')
ws={(r['arm'],r['spaces']):int(r['correct']) for r in ws if r['model']=='Qwen3-4B' and r['seed']=='greedy' and r['task']=='ledger'}
arms=('original_none','original_mention','neutral_paraphrase')
fig,ax=plt.subplots(figsize=(7.5,3.7),layout='constrained');x=np.arange(3)
for i,(n,label,col) in enumerate([('1','One space',ORANGE),('2','Two spaces',TEAL)]):
    counts(ax,ax.bar(x+(i-.5)*w,[ws[a,n] for a in arms],w,label=label,color=col))
ax.set_xticks(x,['No cue','Field mention','Neutral paraphrase']);count_axis(ax);ax.set_title('Whitespace crossover | Qwen3-4B, Kiswahili',loc='left',pad=12)
ax.legend(frameon=False,loc='upper right',ncol=2);export(fig,'whitespace_crossover')

# Greedy field-label conditions; every cell is a count out of 24.
source=records(EXT/'exp1/analysis/seed_cells.csv')
model_labels=[('Qwen3-4B','Qwen3-4B'),('Tiny-Aya-Global','Tiny Aya Global'),('AfriqueQwen3_5-4B-Instruct-v2','AfriqueQwen')]
arms=['original_none','original_mention','original_lookup','neutral_paraphrase','generic_label','existing_numeric','absent_numeric','existing_nonnumeric','absent_nonnumeric','ledger_mention']
arm_labels=['No cue','Mention','Lookup','Paraphrase','Generic','Present\nnumeric','Absent\nnumeric','Present\ntext','Absent\ntext','Ledger']
d={(r['model'],r['language'],r['arm']):int(r['correct']) for r in source if r['seed']=='greedy' and r['task']=='ledger'}
matrix=np.array([[d[m,l,a] for a in arms] for m,_ in model_labels for l in ('en','sw')])
fig,ax=plt.subplots(figsize=(10.3,4.0),layout='constrained')
cm=LinearSegmentedColormap.from_list('scope',['#f6f3ed','#8ac3c7',TEAL])
img=ax.imshow(matrix,vmin=0,vmax=24,cmap=cm,aspect='auto')
for i,j in np.ndindex(matrix.shape):
    ax.text(j,i,str(matrix[i,j]),ha='center',va='center',color='white' if matrix[i,j]>=19 else NAVY,fontsize=10)
ax.set_xticks(range(len(arms)),arm_labels,fontsize=9);ax.set_yticks(range(6),[f'{label} | {l}' for _,label in model_labels for l in ('EN','SW')]);ax.tick_params(length=0)
ax.set_title('Ledger retrieval across instruction conditions | Greedy',loc='left',pad=12)
fig.colorbar(img,ax=ax,label='Correct out of 24',ticks=[0,6,12,18,24],shrink=.84);export(fig,'field_label_accuracy')

# Family-level English contrast, all 20 independent units.
f=records(EXT/'exp2/english_only/reports_parent_only/Qwen3-4B/family.csv')
f=sorted([r for r in f if r['mode']=='greedy' and r['language']=='en' and r['scope']=='0' and r['arm_a']=='mention' and r['arm_b']=='no_cue' and r['task']=='ledger'],key=lambda r:r['family'])
assert len(f)==20
v=np.array([float(r['pp']) for r in f]);mean=v.mean();assert abs(mean+16.6666666667)<1e-8
fig,ax=plt.subplots(figsize=(9.6,3.9),layout='constrained')
ax.bar(range(20),v,color=[ORANGE if z<0 else TEAL for z in v],width=.74)
ax.axhline(0,color=NAVY,lw=.8);ax.axhline(mean,color=NAVY,lw=1.3,ls='--',label=f'Family mean {mean:.2f} pp')
ax.set_xticks(range(20),[r['family'] for r in f],rotation=55,ha='right',fontsize=9);ax.set_ylabel('Mention minus no cue (pp)');ax.grid(axis='y',color=GRID);ax.set_axisbelow(True)
ax.set_title('Independent English scenario families | Qwen3-4B',loc='left',pad=12);ax.legend(frameon=False);export(fig,'family_effects')

# Absolute mean reciprocal score changes, per contrast and recorded cut; not recovery.
data=[json.loads(l) for l in (EXT/'exp3/native_direct_diagnostic/direct.jsonl').open(encoding='utf8') if l.strip()]
d=[q for q in data if q.get('kind')=='patch' and q.get('status')=='measured' and q.get('region')=='whole'];assert len(d)==72
fig,ax=plt.subplots(figsize=(8.0,3.7),layout='constrained')
for contrast,label,col in [('balanced_one_space','Equal spacing',TEAL),('historical_mixed','Historical mixed spacing',ORANGE)]:
    z=sorted([q for q in d if q['contrast']==contrast],key=lambda q:q['cut'])
    assert len(z)==36
    ax.plot([q['cut'] for q in z],[np.mean(np.abs(q['effects'])) for q in z],color=col,marker='o',markersize=2.6,lw=1.8,label=label)
ax.set_xlabel('Residual cut');ax.set_ylabel('Mean absolute reciprocal\nscore change (log-odds units)');ax.set_title('Native FP16 whole-prompt patch diagnostics',loc='left',pad=12)
ax.grid(axis='y',color=GRID);ax.legend(frameon=False);export(fig,'native_patch_diagnostics')
print('Created five figures as 300 dpi PNG and SVG.')
