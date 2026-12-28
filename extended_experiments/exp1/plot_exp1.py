"""Figures of actual E1 outputs; no extrapolation or imputation."""
from pathlib import Path
import csv,json,statistics,collections
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
D=Path(__file__).resolve().parent;A=D/'analysis';F=D/'figures';F.mkdir(exist_ok=True)
ARMS=['original_none','original_mention','original_lookup','neutral_paraphrase','generic_label','existing_numeric','absent_numeric','existing_nonnumeric','absent_nonnumeric','ledger_mention']
ARM_LABELS=['No cue','Mention','Lookup','Neutral\nparaphrase','Generic\nlabel','Present\nnumeric','Absent\nnumeric','Present\ntext','Absent\ntext','Ledger\nlabel']
MODELS=['Qwen3-4B','Tiny-Aya-Global','AfriqueQwen3_5-4B-Instruct-v2']
MN=['Qwen3-4B','Tiny Aya Global','AfriqueQwen3.5-4B']
def load(f):return list(csv.DictReader((A/f).open(encoding='utf-8-sig')))
def save(fig,name):
 fig.savefig(F/f'{name}.pdf',bbox_inches='tight')
 fig.savefig(F/f'{name}.png',dpi=220,bbox_inches='tight')
 plt.close(fig)
def main():
 cells=load('seed_cells.csv')
 score={(r['model'],r['language'],r['arm']):int(r['correct']) for r in cells if r['seed']=='greedy' and r['task']=='ledger' and r['n']=='24'}
 keys=[(m,l) for m in MODELS for l in ('en','sw') if all((m,l,a) in score for a in ARMS)]
 fig,ax=plt.subplots(figsize=(11,3.6))
 mat=np.array([[score[m,l,a] for a in ARMS] for m,l in keys]);im=ax.imshow(mat,cmap='Blues',vmin=0,vmax=24,aspect='auto')
 ax.set_xticks(range(len(ARMS)),ARM_LABELS);ax.set_yticks(range(len(keys)),[f'{MN[MODELS.index(m)]} ({l.upper()})' for m,l in keys]);ax.tick_params(axis='both',labelsize=9)
 for i,row in enumerate(mat):
  for j,v in enumerate(row):ax.text(j,i,str(v),ha='center',va='center',color='white' if v>=16 else '#111111',fontsize=9)
 cb=fig.colorbar(im,ax=ax,pad=.015);cb.set_label('Correct ledger answers / 24')
 ax.set_title('Original worlds: cue substitutions produce checkpoint-specific outcomes',fontsize=11)
 fig.tight_layout();save(fig,'01_ledger_greedy_heatmap')
 ws=load('whitespace_cells.csv');state=json.loads((A/'whitespace_progress.json').read_text(encoding='utf8'))
 complete=[m for m in MODELS if state.get(m,{}).get('complete')]
 wsmap={(r['model'],r['seed'],r['arm'],int(r['spaces'])):int(r['correct'])*100/24 for r in ws if r['task']=='ledger'}
 fig,axes=plt.subplots(1,len(complete),figsize=(4.1*len(complete),4),sharey=True,squeeze=False)
 styles=[('original_none','No cue','#1f77b4','o'),('original_mention','Mention','#c44e52','s'),('neutral_paraphrase','Neutral paraphrase','#4c956c','^')]
 for ax,m in zip(axes[0],complete):
  for a,label,col,mark in styles:
   ds=[[wsmap[m,s,a,n] for s in ('17','29','43','71','101')] for n in (1,2)]
   mean=[statistics.mean(v) for v in ds];sd=[statistics.stdev(v) for v in ds]
   ax.errorbar([1,2],mean,yerr=sd,color=col,marker=mark,capsize=3,lw=1.6,label=label)
   ax.scatter([1,2],[wsmap[m,'greedy',a,n] for n in (1,2)],marker=mark,color=col,edgecolors='white',linewidth=.8,s=80,zorder=3)
  ax.set_xticks([1,2],['One space','Two spaces']);ax.set_xlim(.8,2.2);ax.set_ylim(-3,105);ax.grid(axis='y',alpha=.2);ax.set_title(MN[MODELS.index(m)])
 axes[0,0].set_ylabel('Ledger accuracy (%)')
 h,l=axes[0,0].get_legend_handles_labels();fig.legend(h,l,loc='lower center',bbox_to_anchor=(.5,-.035),ncol=3,frameon=False)
 fig.suptitle('Kiswahili boundary-space crossover: seed mean ± sample SD, greedy overlaid',fontsize=11)
 fig.tight_layout(rect=[0,.065,1,.96]);save(fig,'02_whitespace_crossover')
 src=load('error_sources.csv')
 m,l='Qwen3-4B','sw';categories=['licensed_instrument_reading','unlicensed_instrument_reading','unrelated_field_value','abstention','other_numeric','invalid_format']
 labels=['Licensed reading','Unlicensed reading','Unrelated field','Abstention','Other number','Invalid format'];colors=['#d95f02','#e6ab02','#7570b3','#999999','#1b9e77','#444444']
 vals={(r['arm'],r['source']):int(r['wrong_count']) for r in src if r['model']==m and r['language']==l and r['seed']=='greedy' and r['task']=='ledger'}
 fig,ax=plt.subplots(figsize=(11,4));bottom=np.zeros(len(ARMS))
 for c,label,col in zip(categories,labels,colors):
  y=np.array([vals.get((a,c),0) for a in ARMS]);ax.bar(range(len(ARMS)),y,bottom=bottom,label=label,color=col,width=.72);bottom+=y
 ax.set_xticks(range(len(ARMS)),ARM_LABELS);ax.tick_params(labelsize=9);ax.set_ylim(0,25);ax.set_ylabel('Incorrect ledger answers / 24');ax.set_title('Qwen3-4B Kiswahili: error-source classes distinguish cue conditions')
 ax.legend(ncol=3,loc='upper center',bbox_to_anchor=(.5,-.18),frameon=False)
 fig.tight_layout(rect=[0,.10,1,1]);save(fig,'03_qwen_sw_ledger_error_sources')
if __name__=='__main__':main()

