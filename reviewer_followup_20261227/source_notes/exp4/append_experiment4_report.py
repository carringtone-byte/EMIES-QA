# Additional diagnostic result and prospective pilot, executed by build_final_report.py.
rankadd=rows(P/'exp3/native_additive_rank_diagnostic/rank.jsonl')+rows(P/'exp3/native_additive_rank_diagnostic/rank_decode_retry.jsonl')
if rankadd:
    heading('3.5 Candidate-specific additive rank diagnostic',2)
    para('After the failed absolute-state identity control, a distinct score intervention was defined: for each teacher-forced candidate, add the displacement between independently captured donor and recipient prompt-only states to that candidate’s own native prompt state. Zero displacement leaves every candidate unchanged. This avoids changing the unperturbed candidate state merely through differences in tensor shapes and floating-point rounding. Genuine generation receives the corresponding target prompt state. This is a separate diagnostic intervention, not restoration of the failed absolute-state or cross-precision equivalence claim.')
    ctl=next((z for z in rankadd if z['kind']=='rank_controls'),None)
    if ctl:
        tbl(['Direction','Replay','Identity','Empty','Full sequence','Full prompt','Passed'],[[r['direction']]+[f'{r["errors"][k]:.5f}' for k in ('replay','identity','empty','teacher_full_sequence','prompt_full')]+[r['passed']] for r in ctl['controls']])
    sel=next((z for z in rankadd if z['kind']=='rank_selection'),None)
    if sel:
        para('Fixed original one-space pair at cut 31. Two midpoint nodes of signed integrated gradients, local gradient, displacement norm and five seeded random masks; each mask has three tokens. Gradient compute is unequal here, unlike the E4 pass-budget comparison. Full additive displacements: '+', '.join(f(x) for x in sel['full_effects'])+' nats; signed quadrature closure errors: '+', '.join(f(x) for x in sel['closure'])+' nats. Rankings use no full-swap effect for position choice.')
        ms=[z for z in rankadd if z['kind']=='rank_mask_score']
        ds={z['method']:z for z in rankadd if z['kind']=='rank_mask_decode'}
        tbl(['Method','Mask','Effect d0 / d1','Abs. error d0 / d1','Norm. error d0 / d1','Decode control'],[[z['method'],','.join(map(str,z['mask'])),' / '.join(f(v) for v in z['effects']),' / '.join(f(v) for v in z['absolute_error']),' / '.join(f(v) for v in z['normalized_error']),ds.get(z['method'],{}).get('status','pending')] for z in ms])
        if ds:
            tbl(['Method','Greedy 0/1','Seeded correct 0/1','Max replay LP error'],[[m,' / '.join(a[0]['raw'] for a in z['generated']),' / '.join(str(sum(v['correct'] for v in a[1:]))+'/5' for a in z['generated']),f(max(z['lp_error']))] for m,z in ds.items()])
        para('The first rank worker crashed during model reload after measuring all eight masks; a fresh-process retry independently reproduced every candidate LP exactly (maximum error 0.00000) and generated all 96 responses (16 greedy plus 80 sampled). Every response was 63, rather than the correct ledger value 98. Signed and local gradients therefore reconstruct the full additive effect very accurately (signed relative error 1.42% / 0.37%, local 1.70% / 0.25%), while norm and random masks miss essentially all of it. Neither selector recovered the answer. Score reconstruction is not evidence that the direction is a selective behavioral mechanism. All masks, gradients, credit vectors, outputs and failed conditions are archived.')
    else:para('No ranking estimates were measured at this checkpoint; the direct-control record is retained.')
heading('4. Prospective attribution and selective answer recovery')
para('A constrained pilot sampled two development and two disjoint held-out families per language by structural token alignment established before outcome inspection. Qwen3-4B only, cut 27, three homologous non-numeric token positions. Ledger, instrument and separate numeric facts are value-disjoint between each donor and recipient. The recipient cue mentions a field, the donor uses a neutral paraphrase, and a same-condition donor controls transfer unrelated to the cue. A neutral recipient and mention donor provide eligibility and behavior controls. No held-out full-swap score is available to mask selection. Each frozen selector has four pass-equivalent units: two gradient calls for signed IG (midpoints 0.25 and 0.75), one local gradient plus two mask trials, or four mask trials for norm and random. This is a compute proxy; actual timings and kernel call counts are recorded, not assumed equal.')
para('The original cross-runtime parity gate failed in Experiment 3. A within-native diagnostic using the shared-capture optimization failed candidate LP parity on both English development families; direct candidate captures removed that optimization but failed the absolute prompt-state identity control. Neither attempt opened held-out inference. The ensuing additive-delta pilot is distinct from the absolute swap: all score interventions use the exact candidate-native state plus the common prompt-only displacement, preserving zero-delta identity; actual generation uses the recipient prompt with the chosen target state at selected positions.')
e4=P/'exp4'
failrows=[]
for label,dn in [('Shared capture','Qwen4_EN_12h_direct_diagnostic'),('Direct absolute','Qwen4_EN_12h_exact_candidate_diagnostic')]:
    for pth in sorted((e4/dn/'development_results').glob('*.json')):
        z=j(pth);aud=z.get('capture_audit',[]);err=max((a.get('max_candidate_lp_error',0) for a in aud),default=0) if aud else z.get('control',{}).get('candidate_lp_max_errors',{}).get('identity')
        failrows.append([label,z['family'],z['status'].replace('_',' '),f(err),'0.02'])
tbl(['Attempt','Family','Result','Max LP error','Tolerance'],failrows)
methods=['signed_ig2','local_search2','norm_search4','random_search4']
def margin(lp,gold):
    a=[v for k,v in lp.items() if k!=str(gold)];m=max(a);return lp[str(gold)]-(m+math.log(sum(math.exp(v-m) for v in a)))
for lang in ('EN','SW'):
    d=e4/f'Qwen4_{lang}_12h_additive_diagnostic'
    if not (d/'summary.json').exists():
        para(f'{lang} additive pilot is in progress at this report run.');continue
    s=j(d/'summary.json');L=j(d/'LOCK.json');pol=j(d/'FROZEN_POLICY.json') if (d/'FROZEN_POLICY.json').exists() else {}
    heading(f'4.{1 if lang=="EN" else 2} {lang} additive diagnostic',2)
    para(f'Registered development: {", ".join(L["selected"]["development"])}. Held-out: {", ".join(L["selected"]["heldout"])}, with five seeds only on {L["seeds_on_family"]}. {s["development_measured"]}/{s["development_attempted"]} development pairs measured and {s["heldout_measured_families"]}/{s["heldout_attempted"]} attempted held-out families measured; {s["raw_rows"]} outcome rows. Policy state: {pol.get("status","unavailable")}. '+('Kiswahili prompts are owner-authorized drafts and have no completed human linguistic review.' if lang=='SW' else 'English independently authored prompts.'))
    ds=[j(p) for p in sorted((d/'development_results').glob('*.json'))]
    dr=[]
    for z in ds:
        c=z.get('control',{});ce=c.get('candidate_lp_max_errors',{})
        dr.append([z['family'],z['status'],f(ce.get('identity')),f(ce.get('empty')),f(ce.get('full_teacher')),f(z.get('seconds'))])
    tbl(['Dev family','Status','Identity LP','Empty LP','Full teacher LP','Seconds'],dr)
    audits=[j(p) for p in (d/'events').glob('*.json')];a=[x for x in audits if x['event']=='resident_gradient_audit']
    if a:para('Direct full-hook versus resident suffix gradient parity: '+ '; '.join('LP error '+f(x['lp_error'])+', relative gradient error '+f(x['relative_grad_error'])+', pass '+str(x['pass_control']) for x in a)+'.')
    if pol.get('status')!='sealed':para('No eligible complete development battery; the held-out intervention was not run. See logs.');continue
    tbl(['Frozen method','Slots (3 each)'],[[m,', '.join(pol['policies'][m]['slots'])] for m in methods])
    a=[z for p in (d/'heldout_results').glob('*.json') for z in j(p) if z['status']=='measured']
    golds={z['id']:str(z['recipient']['ledger']['key']) for z in j(d/'heldout.json')}
    def correct(z,k,t):return bool(z[k][t]['correct'])
    def joint(z,k):return all(correct(z,k,t) for t in ('ledger','official','separate'))
    def eligible(z):return not correct(z,'baseline','ledger') and correct(z,'baseline','official') and correct(z,'baseline','separate')
    out=[]
    for m in methods:
        for dec in ('greedy','sampled'):
            v=[z for z in a if z['method']==m and (z['seed']=='greedy')==(dec=='greedy')]
            if not v:continue
            base=sum(correct(z,'baseline','ledger') for z in v);post=sum(correct(z,'intervention','ledger') for z in v)
            rec=sum(eligible(z) and joint(z,'intervention') for z in v)
            elig=sum(eligible(z) for z in v)
            strict=sum(eligible(z) and joint(z,'neutral_recipient') and joint(z,'neutral_donor') for z in v)
            leakage=sum(any(z['intervention'][t]['class']=='donor_leak' for t in ('ledger','official','separate')) for z in v)
            off=sum(correct(z,'baseline','official') and not correct(z,'intervention','official') for z in v)
            sep=sum(correct(z,'baseline','separate') and not correct(z,'intervention','separate') for z in v)
            out.append([m,dec,len(v),f'{base}/{post}',f'{rec}/{elig}',strict,leakage,off,sep,sum(joint(z,'intervention') for z in v)])
    tbl(['Method','Decode','N','Ledger pre/post','Recovery / eligible','Strict eligible','Leak','Off loss','Sep loss','Joint'],out)
    para('Recovery in this compact table means wrong baseline ledger with correct official and separate reports, followed by all three correct reports. Strict eligibility also requires fully correct neutral recipient and neutral donor. Sampled rows reuse a single family and are not independent replicates. Detailed exact strict and same-condition outcomes, classification, family-level and seed-level tables are in the raw summary.')
    scoreout=[]
    for z in sorted([z for z in a if z['seed']=='greedy'],key=lambda z:(z['family'],z['method'])):
        base=margin(z['ledger_controls']['baseline_lp'],golds[z['id']]);mm=z['margins']
        scoreout.append([z['family'],z['method'],golds[z['id']],z['baseline']['ledger']['raw'],z['intervention']['ledger']['raw'],z['same_condition']['ledger']['raw'],f(base),f(mm['treatment']-base),f(mm['same_condition']-base)])
    tbl(['Family','Method','Gold','Before','After','Same cue','Base margin','Delta','Same delta'],scoreout)
    seedout=[]
    for seed in (17,29,43,71,101):
        for m in methods:
            v=[z for z in a if z['method']==m and str(z['seed'])==str(seed)]
            if v:seedout.append([seed,m,','.join(z['baseline']['ledger']['raw'] for z in v),','.join(z['intervention']['ledger']['raw'] for z in v),','.join(z['same_condition']['ledger']['raw'] for z in v),sum(joint(z,'intervention') for z in v)])
    tbl(['Seed','Method','Before','After','Same cue','Joint'],seedout)
    if a:
        n=len(a);post=sum(joint(z,'intervention') for z in a);strict=sum(eligible(z) and joint(z,'neutral_recipient') and joint(z,'neutral_donor') for z in a)
        para(f'{post}/{n} selector-decode rows produced fully correct triples. Strict interference-eligible rows: {strict}; this denominator is a repeated selector/seed count, not independent families. A zero denominator precludes a claim of recovery failure on correctly identified cue-induced errors. Read this pilot as descriptive; it is not a population estimate.')
extra_screen=P/'append_screened_report.py'
if extra_screen.exists():exec(compile(extra_screen.read_text(encoding='utf8'),str(extra_screen),'exec'))
heading('5. Implications for the manuscript')
para('The dramatic historical Kiswahili ledger effect is not a clean field-name-only contrast: spacing alone causes a large change, and matched lexical controls retain a smaller negative effect. The new English families support a negative Qwen ledger effect with family-level uncertainty, also observed for AfriqueQwen; Tiny Aya is weaker. The new Kiswahili results do not establish generalisation of the original magnitude and failed the qualification controls. The native causal experiments show transferable score changes with movement from instruction to late query states, but the actual answer usually does not change. The late-cut additive comparison confirms near-exact three-token score reconstruction by signed and local gradients, yet all 96 independent rank-mask generated responses were wrong. The additional screen measured 540 ordinary greedy answers across 60 pairs (40 English, 20 Kiswahili; 10 and 5 families respectively). No pair was strictly eligible for interference-specific repair. English had no wrong-mention/right-neutral ledger transitions at all in this sample; Kiswahili had four, but no baseline was repairable while preserving both collateral reports. Thus we cannot infer a selective recovery probability on the desired competent-interference population. The cross-precision and absolute-state identity failures rule out using these diagnostic runs as confirmatory explanations of the historical quantized behavior.')
para('A scientifically defensible revision should foreground matched formatting controls and independently authored families; separate within-runtime completion scores from actual generated answers; acknowledge the unvalidated new Kiswahili prompts and qualification failures; and treat the value-disjoint intervention as a bounded prospective feasibility/negative-result pilot. Further work needs linguistically reviewed families, an adequately precise and cross-runtime validated causal execution environment, and more held-out families with competence in both neutral arms so there are genuine interference-induced errors to recover. Five seeds do not compensate for lack of independent families.')
heading('6. Reproduction and scope')
para('Experiments 1 and 2 contain 140,496 generated responses in total. Experiment 3 adds two reciprocal diagnostic pairs across 36 cuts, 96 reciprocal mask rows, actual greedy and seeded generated answers, and failed parity controls. Experiment 4 retains the original fixed development and held-out split, both absolute-state failures, 56 measured selector/seed outcome rows, additive policy seals, 540 screened baseline responses, and score/control audits. Both extensions sealed zero eligible pairs before any intervention. The raw evidence archives contain exact datasets, render and response hashes where logged, all observed answers, model revision/checksum records, source code, per-seed tables, and frozen protocol documents. Use the archived source code with the exact checkpoint weights, pin runtime versions and adjust machine-specific paths and deadline values before a fresh run. The public repository and paper were not modified.')
