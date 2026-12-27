from pathlib import Path
import collections,json,statistics,sys
D=Path(sys.argv[1] if len(sys.argv)>1 else 'signed_panel_results')
out={}
for f in D.glob('*.jsonl'):
 if '.gguf-' in f.name:continue
 if not f.stat().st_size:continue
 rows=[json.loads(s) for s in f.read_text(encoding='utf8').splitlines()]
 assert len({r['id'] for r in rows})==len(rows)
 report={'rows':len(rows),'statuses':dict(collections.Counter(r['status'] for r in rows)),'summary':{}}
 for lang in ('en','sw'):
  for split in ('development','heldout'):
   chosen=[r for r in rows if r['lang']==lang and r['split']==split]
   stats={'intended_rows':4,'recorded_rows':len(chosen),'aligned_measured':0,'valid_controls':0,'large_margin_shift':0,'both_native_correct':0,'native_correct_to_wrong':0,'native_wrong_to_correct':0,'sparse_error':collections.defaultdict(list),'signed_wins_at_fixed_patch_budget':collections.defaultdict(int)}
   for r in chosen:
    if r['status']!='measured':continue
    stats['aligned_measured']+=1
    native=r['native']
    correct=[x==r['gold'] for x in native]
    stats['both_native_correct']+=all(correct)
    stats['native_correct_to_wrong']+=correct==[True,False]
    stats['native_wrong_to_correct']+=correct==[False,True]
    d=r['endpoint']; allcuts=r['selected_cut_results']; q=sorted(allcuts,key=int)
    if len(q)<5:continue
    mid=allcuts[q[len(q)//2]]
    if not mid['full_and_no_op_verified']:continue
    stats['valid_controls']+=1
    if abs(d)<1.0:continue
    stats['large_margin_shift']+=1
    errors={m:statistics.mean([abs(x-d),abs(y+d)])/abs(d) for m,(x,y) in mid['replay'].items()}
    for m,e in errors.items():
     stats['sparse_error'][m].append(e)
     if m not in ('signed','no_op','full'):stats['signed_wins_at_fixed_patch_budget'][m]+=errors['signed']+1e-6<e
   stats['median_reciprocal_relative_error']={m:statistics.median(es) for m,es in stats.pop('sparse_error').items()}
   report['summary'][lang+'_'+split]=stats
 out[f.name]=report
(D/'signed_panel_summary.json').write_text(json.dumps(out,indent=2),encoding='utf8')
print(json.dumps(out,indent=2))
