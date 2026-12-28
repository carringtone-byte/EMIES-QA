# Included by build_final_report.py; experiment 3 verified, experiment 4 to be appended.
page()
heading('3. Mechanistic investigation of the principal Kiswahili effect')
para('The originally registered activation-patching plan required agreement of quantized and native inference, including candidate-score parity. The native checkpoint is Qwen/Qwen3-4B, publisher revision 1cfa9a7208912126459214e8b04321603b3df60c, verified file manifest SHA-256 ee48b777e8e62ca1af4f70d1b3ceb6f7fead8c20aecf68ae033858c6748114b4. The exact GGUF runtime showed a 1.074-nat teacher-forcing discrepancy on a sentinel. Publisher BF16 CPU inference on the first historical pair reproduced the correct 98 without the cue and incorrect 63 with the cue; the complete candidate margins were 4.929 and -1.317 nats. Two generations took approximately 1,008 seconds. The FP16 offload retry instead generated 63 on the first no-cue sentinel, and the autoregressive versus direct teacher-forcing complete-answer discrepancy was 0.193 nats, above the registered 0.06-nat tolerance.')
gate=j(P/'exp3/native_direct_diagnostic/fp16_behavior_gate_diagnostic.json')
tbl(['Runtime','None correct /24','Mention correct /24','Effect (pp)'],[['Historical quantized',17,0,'-70.83'],['Native FP16',9,0,'-37.50']])
para('Exact greedy agreement was 24/48 (50%), below the 75% gate. The effect magnitude differed by 33.33 percentage points, beyond the 25-point tolerance. The original equivalence criterion therefore failed; the native results below are a separately labeled within-runtime diagnostic, not localization of a validated quantized behavioral mechanism. Native FP16 uses unquantized publisher weights cast to FP16. Candidate-specific teacher-forced complete-answer score margins were distinguished from genuine autoregressive output.')
tbl(['Native seed (one world/family)','None /4','Mention /4'],[[s,gate['arms']['original_none']['seed_correct'][str(s)],gate['arms']['original_mention']['seed_correct'][str(s)]] for s in (17,29,43,71,101)])
heading('3.1 Reciprocal interventions',2)
x=rows(P/'exp3/native_direct_diagnostic/direct.jsonl')
patch=[r for r in x if r['kind']=='patch' and r['status']=='measured']
bas=[r for r in x if r['kind']=='pair_baseline']
para('Two fixed, structurally aligned pairs from original family 0, world 01: (i) one-space neutral paraphrase versus mention-only; (ii) historical mixed-separator no cue versus mention-only. Both ask for ledger value 98; alternative complete answers are 78, 63, 16 and 0. Direction 0 patches the cue state into the reference; direction 1 patches the reference into the cue state. Scores are ledger candidate log probability minus logsumexp of the four alternatives, in nats. Interventions exchange prompt states at each of 36 transformer cut positions, then restrict the exchanged positions to instruction, evidence, question or final token at cuts 0, 18 and 35. These are same-evidence pairs, so not value-disjoint recovery.')
tbl(['Pair','Reference margin','Cue margin','Reference greedy','Cue greedy'],[[r['contrast'].replace('_',' '),f(r['margin'][0]),f(r['margin'][1]),r['generated'][0][0]['raw'],r['generated'][1][0]['raw']] for r in bas])
para(f'{len(patch)} reciprocal rows were measured ({sum(r["region"]=="whole" for r in patch)} whole-state rows, {sum(r["region"]!="whole" for r in patch)} region rows). All {sum(len(r["controls"]) for r in patch)} directional controls passed the preregistered within-runtime criteria for identity, empty mask, full-sequence donor score and greedy identity/empty generation. Repeated direct teacher baselines matched exactly. Full-prompt swaps must be distinguished from full-sequence controls, which also exchange candidate continuation states.')
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
colors=['#1b5675','#af512b']
names=['Balanced one-space','Historical mixed']
cs=['balanced_one_space','historical_mixed']
figobj,axs=plt.subplots(1,2,figsize=(10,3.5),sharey=True)
for ax,c,n in zip(axs,cs,names):
    a=sorted([r for r in patch if r['contrast']==c and r['region']=='whole'],key=lambda r:r['cut'])
    for i,label in enumerate(['Reference receives cue','Cue receives reference']):
        ax.plot([r['cut'] for r in a],[r['effects'][i] for r in a],'-o',lw=1.2,ms=2.5,color=colors[i],label=label)
    ax.axhline(0,color='0.6',lw=.7);ax.set_title(n);ax.set_xlabel('Transformer cut');ax.grid(alpha=.16)
axs[0].set_ylabel('Ledger margin change (nats)');axs[1].legend(fontsize=7,loc='center right')
figobj.tight_layout();figobj.savefig(O/'exp3_reciprocal_layer_sweep.png',dpi=180);plt.close(figobj)
fig(O/'exp3_reciprocal_layer_sweep.png','Whole-prompt reciprocal score changes across all 36 cut positions. Within-runtime FP16 diagnostic; not a measure of free-generation accuracy.')
heading('3.2 Token-region localization',2)
for c,n in zip(cs,names):
    a=[r for r in patch if r['contrast']==c]
    rr=[]
    for reg in ('instruction','evidence','question','final'):
        vals=[r for r in a if r['region']==reg]
        if vals:rr.append([reg]+[f'{r["effects"][0]:+.2f} / {r["effects"][1]:+.2f}' for r in sorted(vals,key=lambda z:z['cut'])])
    para(n+': changes in both reciprocal directions (nats), by cut.')
    tbl(['Region','Cut 0: dir 0 / 1','Cut 18: dir 0 / 1','Cut 35: dir 0 / 1'],rr)
para('At cut 0, only instruction exchange changes either score. At cut 18, question and final-token exchange carry a substantial reciprocal signal, while instruction exchange is weaker and can have the same sign in both directions. At the last tested cut, the final token alone reproduces most of the reciprocal score movement; evidence and question regions contribute almost nothing. This is consistent with transport of instruction effects into later query representations. It does not isolate a portable evidence-retrieval mechanism: the diagnostic covers two pairs in one family and a candidate score rather than a recovered answer.')
heading('3.3 Generated answers and seed sensitivity',2)
answerrows=[]
for c,n in zip(cs,names):
    a=[r for r in patch if r['contrast']==c]
    for i in (0,1):
        for mode in ('greedy','sampled'):
            v=[q for r in a for q in r['generated'][i] if (q['seed'] is None)==(mode=='greedy')]
            ct=collections.Counter(q['raw'] for q in v)
            answerrows.append([n,i,mode,len(v),ct.get('98',0),', '.join(f'{k}: {z}' for k,z in sorted(ct.items()))])
tbl(['Contrast','Dir','Decode','N','Correct 98','All generated answers: counts'],answerrows)
para('All 192 greedy patched responses were wrong; 191 were 63 and one was 78. Of 100 sampled patched responses (five seeds at whole and the four region masks at cut 18 for both directions and pairs), two were correct 98. Both were in the historical contrast, one in each direction. Thus robust reciprocal score effects do not establish reliable answer recovery. All generated answers, including unsuccessful interventions, are preserved with seed, token IDs and termination status.')
rank=rows(P/'exp3/native_direct_rank_diagnostic/rank_fp16.jsonl')
heading('3.4 Attribution baseline comparison',2)
rc=next((r for r in rank if r['kind']=='rank_controls'),None)
if rc:
    tbl(['Direction','Replay error','Identity error','Empty error','Full-sequence error','Prompt full error'],[[r['direction']]+[f'{r["errors"][k]:.4f}' for k in ('replay','identity','empty','teacher_full_sequence','prompt_full')] for r in rc['controls']])
    para('The fixed cut-31 resident-suffix attribution diagnostic failed its identity control in both directions (threshold 0.06 nats). Other listed controls passed. The signed two-node integrated-gradient, local-gradient, norm and random ranking comparison was stopped at this gate. No attribution reconstruction or normalized error is claimed from the failed control. This failure is retained in the evidence, together with the original BF16/FP16 attempts and the completed reciprocal sweep.')
else:para('Attribution comparison did not yield verified rank controls; inspect archived logs.')
extra4=P/'append_experiment4_report.py'
if extra4.exists():exec(compile(extra4.read_text(encoding='utf8'),str(extra4),'exec'))
else:para('Experiment 4 prospective diagnostic is in progress. Do not treat this intermediate report as final.')
