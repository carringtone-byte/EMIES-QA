from pathlib import Path
import json,statistics
P=Path('primary_model_panel')
WIN=[('Qwen3-4B','Qwen3-4B','Q4_K_M'),('Qwen3-1.7B','Qwen3-1_7B','Q4_K_M'),('Qwen2.5-1.5B','Qwen2_5-1_5B','Q4_K_M'),('Qwen2.5-0.5B','Qwen2_5-0_5B','Q4_K_M'),('AfriqueQwen3.5-4B v2','AfriqueQwen3_5-4B-Instruct-v2','Q5_K_M'),('Tiny Aya Global','Tiny-Aya-Global','Q4_K_M'),('Crane Swahili Gemma 1B','Crane-Swahili-Gemma-1B','Q4_K_M'),('SmolLM2-135M','SmolLM2-135M','Q4_K_M')]
def read(path):return json.loads(Path(path).read_text(encoding='utf-8-sig'))
def cell(c):return '/'.join(str(c[k]) for k in ('official','ledger','separate','joint'))
data={}
for name,key,q in WIN:
 det=read(P/(key+'.primary.scores.json'))['greedy']
 f=P/(key+'.samples.scores.json'); seed=read(f) if f.exists() else {}
 headf=P/(key+'.heads')/'fit_scores.json'; head=read(headf)['mean_sd'] if headf.exists() else {}
 data[name]=dict(quant=q,det=det,samples=seed,heads=head)
cloud=P/'cloud_panel_normalized.json'
if cloud.exists():data.update(read(cloud))
arms=('0:0','0:1','0:2','1:0','1:1','1:2')
langs=('en','sw')
if __name__=='__main__':
 (P/'combined_model_panel.json').write_text(json.dumps(data,indent=2),encoding='utf8')
 gate=[r'\begin{table}[htbp]\centering\small',r'\begin{tabular}{@{}lrrrr@{}}\toprule',r'& \multicolumn{2}{c}{English} & \multicolumn{2}{c}{Kiswahili}\\',r'\cmidrule(lr){2-3}\cmidrule(l){4-5}',r'Checkpoint & Controls & Ledger & Controls & Ledger\\ \midrule']
 for model,p in data.items():
  fields=[]
  for lang in langs:
   t=p['det'][lang]; controls=sum(t['controls'].values())
   a,b=(t['cells'][s]['ledger'] for s in ('0:0','0:1'))
   fields.extend([str(controls)+('' if t['qualified'] else r'$^{\dagger}$'),str(a)+r'$\to$'+str(b)])
  gate+=[' & '.join([model,*fields])+r'\\']
 gate+=[r'\bottomrule\end{tabular}',r'\caption{Primary cross-checkpoint comparison. Controls are correct out of 20. A dagger marks a failed per-language qualification. Ledger counts are correct out of 24, no cue versus mention only with scope held neutral. Nonqualification is reported, not interpreted as a null treatment result.}\label{tab:mainpanel}\end{table}']
 (P/'primary_panel_table.tex').write_text('\n'.join(gate),encoding='utf8')
 st=[r'\begin{table}[htbp]\centering\small',r'\begin{tabular}{@{}lrrr@{}}\toprule',r'Checkpoint & English cue $\Delta$ & Kiswahili cue $\Delta$ & Readout score\\\midrule']
 for model,p in data.items():
  fields=[]
  if len(p['samples'])==5:
   for lang in langs:
    ss=[p['samples'][str(s)][lang] for s in (17,29,43,71,101)]
    d=[100*(r['cells']['0:1']['ledger']-r['cells']['0:0']['ledger'])/24 for r in ss]
    fields.append(f'{statistics.mean(d):+.1f}'+r' $\pm$ '+f'{statistics.stdev(d):.1f} ({sum(r["qualified"] for r in ss)}/5)')
  else:fields.extend(['---','---'])
  if p['heads']:
   a,b=p['heads']['all'];fields.append(f'{100*a:.1f}'+r' $\pm$ '+f'{100*b:.1f}')
  else:fields.append('---')
  st+=[' & '.join([model,*fields])+r'\\']
 st+=[r'\bottomrule\end{tabular}',r'\caption{Seed sensitivity, distinct from greedy results. Cue changes are percentage points: mean and sample SD over five decoding seeds, with the number qualifying in parentheses. Readout scores are percent correct on the fixed English holdout for independently initialized external heads: mean and sample SD over five training seeds. They are not new base-model training or population error bars.}\label{tab:panelseeds}\end{table}']
 (P/'primary_panel_seedtable.tex').write_text('\n'.join(st),encoding='utf8')
 full=[]
 for l in langs:
  for lower,upper in ((0,5),(5,len(data))):
   if lower>=len(data):continue
   full += [r'\begin{table}[htbp]\centering\small',r'\begin{tabular}{@{}lrrrrrr@{}}\toprule',r'Checkpoint & N/0 & N/1 & N/2 & E/0 & E/1 & E/2\\ \midrule']
   for name,p in list(data.items())[lower:upper]:
    x=p['det'][l];full+=[' & '.join([name,*[cell(x['cells'][a]) for a in arms]])+r'\\']
   lang='English' if l=='en' else 'Kiswahili'
   full+=[r'\bottomrule\end{tabular}',r'\caption{'+lang+r' primary panel, rows '+str(lower+1)+'--'+str(min(upper,len(data)))+r'. Cells give official / ledger / separate fact / all-three correct, counts out of 24. N/E denotes neutral/explicit scope; 0, 1, 2 denote no cue, mention, and directed lookup. This table retains nonqualified checkpoints.}\end{table}']
 (P/'primary_panel_allarms.tex').write_text('\n'.join(full),encoding='utf8')
 print('Compiled tables from',len(data),'checkpoints; sampling complete for',sum(len(x['samples'])==5 for x in data.values()),'head fits for',sum(bool(x['heads']) for x in data.values()))


