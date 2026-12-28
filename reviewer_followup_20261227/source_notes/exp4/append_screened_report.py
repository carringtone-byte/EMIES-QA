# Additional competence screen; separate post-pilot cohort, no heldout results were used for choice of masks.
heading('4.3 Additional baseline-competence screen',2)
para('The initial pilot found no strict interference-eligible held-out cases. To investigate whether this was a small-sample artifact, a separately registered supplementary cohort was chosen by structural alignment alone: four counterbalanced worlds (orders 0, 3, 4, 7) per remaining eligible held-out family, excluding the initial two held-out families and all development families. The original frozen selectors are unchanged. The screen uses only ordinary greedy outputs on recipient, neutral recipient and neutral donor (nine responses per pair); a pair is eligible only if the recipient gets official and separate reports right but ledger wrong, and both neutral triples are correct. The first eligible registered pair in each family is selected, with the whole selection sealed before any activation intervention, then all four methods and five seeds plus greedy would be evaluated. No full-swap effect or patched answer is used to choose a case. This is a post-pilot conditional test, not an original preregistered population estimate.')
for lang in ('EN','SW'):
    d=P/'exp4'/f'Qwen4_{lang}_screened_extension'
    if not (d/'EXTENSION_LOCK.json').exists():continue
    L=j(d/'EXTENSION_LOCK.json')
    scr=[j(p) for p in (d/'screen').glob('*.json')]
    if not scr:
        para(lang+' screen has no committed outputs yet.');continue
    sl=j(d/'SCREEN_SEAL.json') if (d/'SCREEN_SEAL.json').exists() else {}
    para(f'{lang}: {len(scr)}/{len(L["pair_ids"])} registered pairs screened, {len({r["family"] for r in scr})} independent families, {sum(z["eligible"] for z in scr)} strictly eligible pairs. Selection seal: {sl.get("sealed_before_any_patch",False)}. Selected families: {", ".join(sl.get("selected",[])) or "none"}.')
    def g(z,r,t):return bool(z['baselines'][r][t]['correct'])
    tbl(['Unpatched role','Ledger correct','Official correct','Separate correct','Joint correct'],[[role,*[sum(g(z,role,t) for z in scr) for t in ('ledger','official','separate')],sum(all(g(z,role,t) for t in ('ledger','official','separate')) for z in scr)] for role in ('recipient','recipient_neutral','donor')])
    c=[]
    for fam in sorted({z['family'] for z in scr}):
        vv=[z for z in scr if z['family']==fam]
        c.append([fam,len(vv),sum(not g(z,'recipient','ledger') and g(z,'recipient','official') and g(z,'recipient','separate') for z in vv),sum(not g(z,'recipient','ledger') and g(z,'recipient_neutral','ledger') for z in vv),sum(z['eligible'] for z in vv)])
    tbl(['Family','Pairs','Repairable at baseline','Wrong mention / right neutral ledger','Strict eligible'],c)
    a=[z for p in (d/'heldout_results').glob('*.json') for z in j(p) if z['status']=='measured']
    if a:
        rr=[]
        for m in ('signed_ig2','local_search2','norm_search4','random_search4'):
            for decode in ('greedy','sampled'):
                v=[z for z in a if z['method']==m and (z['seed']=='greedy')==(decode=='greedy')]
                if not v:continue
                def good(z,r,t):return z[r][t]['correct']
                def joint(z,r):return all(good(z,r,t) for t in ('ledger','official','separate'))
                def elig(z):return not good(z,'baseline','ledger') and good(z,'baseline','official') and good(z,'baseline','separate')
                strict=lambda z:elig(z) and joint(z,'neutral_recipient') and joint(z,'neutral_donor')
                rr.append([m,decode,len(v),sum(elig(z) for z in v),sum(elig(z) and joint(z,'intervention') for z in v),sum(strict(z) for z in v),sum(strict(z) and joint(z,'intervention') for z in v),sum(any(z['intervention'][t]['class']=='donor_leak' for t in ('ledger','official','separate')) for z in v),sum(good(z,'baseline','official') and not good(z,'intervention','official') for z in v),sum(good(z,'baseline','separate') and not good(z,'intervention','separate') for z in v)])
        tbl(['Method','Decode','N','Eligible','Recovery','Strict N','Strict rec','Leak','Official loss','Separate loss'],rr)
        para('Complete selected-pair outputs, seed-level metrics, same-condition controls, margins and pair-level scores are available in the supplementary archive.')
    elif sl:
        para('No intervention-eligible case was selected. The denominator for strict interference-specific selective recovery is zero; it would be incorrect to compute a zero-percent recovery rate. The screen itself is a negative generalization/qualification result.')
    else:
        para('The screen was not yet sealed at report generation. No held-out patch result was counted.')
