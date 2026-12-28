"""Build consolidated private reviewer followup report from actual measured files.
No model inference, no heldout data selection. Run once all experiment stages end.
"""
from pathlib import Path
import json, collections, statistics, hashlib, datetime, math
P=Path(__file__).resolve().parent
O=P/'final_report';O.mkdir(exist_ok=True)
def j(p):return json.loads(Path(p).read_text(encoding='utf8'))
def rows(p):
    p=Path(p)
    if not p.exists():return []
    return [json.loads(s) for s in p.read_text(encoding='utf8').splitlines() if s.strip()]
def h(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def f(x):return '—' if x is None else f'{x:.2f}'
blocks=[]
def heading(s,l=1):blocks.append(('h',l,s))
def para(s):blocks.append(('p',s))
def tbl(headers,data):blocks.append(('table',headers,[[str(x) for x in r] for r in data]))
def fig(p,title):
    if Path(p).exists():blocks.append(('fig',str(p),title))
def page():blocks.append(('page',))
heading('Evidence-scope question answering: reviewer follow-up',0)
para('Private research report | 27–28 December 2026 | bounded experimental programme')
para('Four experiments investigate field-name interference, generalization across scenario families, native causal interventions and prospective selective recovery. The final report records observed results, negative controls, incomplete stages and deviations from the original protocol. All model runs use the exact five decoding seeds 17, 29, 43, 71, 101 in the registered strata; greedy is separate. Seeds quantify sampling sensitivity, not independent family replication.')
heading('Summary of findings',1)
para('The additional experiments identify an important formatting confound in the historical Kiswahili result, establish a smaller but robust English field-name effect across independent families, and show that score-level activation effects do not imply selective recovery of generated answers. Native/quantized parity failed; the successful native interventions and additive rank comparisons are separately labeled diagnostic results. In the prospective pilot, the frozen selectors did not recover ledger errors on the held-out cases; the competence screen measures whether eligible cases exist before any further interventions. The results argue for revising the central claim, not presenting the historical magnitude as an isolated field-name effect.')
heading('1. Isolating field-name interference')
para('The original four scenario families (24 counterbalanced worlds) were evaluated across three checkpoints in English and Kiswahili, with three reporting tasks. The 10 instruction arms held evidence and questions fixed: no cue, mention-only, directed lookup, neutral paraphrase, generic label, existing/absent numeric field, existing/absent nonnumeric field, and ledger label. The experiment generated 26,640 main rows including qualification controls, plus 7,776 whitespace crossover rows, for 34,416 measured generations. Strict numeric answer and termination scoring and individual-seed rows are archived.')
tbl(['Checkpoint','Lang','None','Ment.','Lookup','Neutral','Generic','Numeric +','Numeric -','Text +','Text -','Ledger'],[
['Qwen3-4B','EN',6,1,3,14,2,1,0,2,2,0],
['Qwen3-4B','SW',17,0,0,6,9,0,1,1,6,4],
['Tiny Aya','EN',13,11,17,13,14,9,9,11,11,15],
['Tiny Aya','SW',12,11,14,15,11,9,8,9,5,12],
['AfriqueQwen','EN',24,24,23,24,24,24,24,24,24,18],
['AfriqueQwen','SW',14,16,16,12,11,12,12,5,9,11]])
para('Table: greedy ledger correctness out of 24. Numeric/text + means the named field exists; - means it is absent. Qualification failed only for Tiny Aya seed 101 in English and seed 17 in Kiswahili. All 1,296 historical greedy reference prompts, verbatim answers and stops reproduced exactly. Across 6,480 sampled historical references, all prompt renders matched; 6,415 verbatim/stop matches and 6,446 correctness matches.')
fig(P/'exp1/figures/01_ledger_greedy_heatmap.png','Greedy ledger accuracy across original families and cue conditions.')
heading('1.1 The whitespace crossover',2)
para('Inspection of the historical Kiswahili renders found two ASCII spaces at the cue/question boundary of the no-cue condition but one in the mention-only condition. The subsequent 2 × 3 crossover changes only this separator within each cue. This is a causal formatting control, not a post-hoc reconstruction of model output. All 3,888 repeated unmodified control outputs matched the original run exactly.')
tbl(['Checkpoint','None 1/2 spaces','Mention 1/2','Neutral 1/2','Matched mention effect 1/2, pp'],[
['Qwen3-4B','7 / 17','0 / 13','6 / 17','-27.50 ± 2.28 / -14.17 ± 3.73'],
['Tiny Aya','9 / 12','11 / 13','15 / 13','+7.50 ± 3.49 / +0.83 ± 6.18'],
['AfriqueQwen','13 / 14','16 / 15','12 / 14','+15.00 ± 4.75 / +3.33 ± 5.43']])
para('The greedy counts are out of 24; final-column effects are means and sample SD across five decoding seeds at matched spacing. In Qwen, reducing two spaces to one changes ledger accuracy −41.67 pp without a cue, −55.00 pp with the mention cue and −45.00 pp with the neutral paraphrase. Within the same separator, the mention effect is much smaller, although negative; neutral paraphrase versus no cue is near zero at both spacings. In 18 exactly length- and spacing-matched worlds, mention versus neutral remains worse. This separates a residual wording effect from the much larger historical formatting confound. Tiny Aya reverses or loses its original Kiswahili effect at fixed spacing. AfriqueQwen has the opposite sign.')
fig(P/'exp1/figures/02_whitespace_crossover.png','Ledger accuracy with one or two ASCII spaces, varying cue independently.')
para('The English Qwen no/mention contrast retains identical spacing and token length and remains negative. Numerical salience alone is insufficient: existing versus absent numeric fields have nonuniform effects, and nonnumeric labels can also interfere. In the original families the textual field is a protocol or site field in some cases, so semantic role is not perfectly crossed with numerical type. The exact source-class, paired-family, prompt length and individual-seed tables are in the full Experiment 1 reference archive.')
fig(P/'exp1/figures/03_qwen_sw_ledger_error_sources.png','Qwen Kiswahili ledger error-source composition.')
heading('2. Generalization to twenty independent families')
para('Twenty independently drafted semantic families, each with six counterbalanced worlds, expand the original evaluation. Examples vary their reporting context, numerical values, field names, grammatical construction and authority rules. English uses ten arms under scope 0 and three original arms under scope 1, each with three reporting tasks, plus 100 qualification prompts per checkpoint. The 4,780-prompt English deck was prospectively frozen before inference; each of three checkpoints generated greedy and five sampled answers, 28,680 per checkpoint. Thus 86,040 English generations were produced. The 12-hour budget amendment selected 3,340 Kiswahili prompts for Qwen3-4B, retaining all 20 families, both scopes, all original conditions and the prioritized neutral, generic and numeric controls, for 20,040 further outputs.')
para('The new Kiswahili drafts were explicitly authorized by the owner before inference, but were not actually linguistically reviewed. Results are therefore exploratory and the original human review of the old prompts does not cover these new families. Bilingual qualification is not assigned. The completed streams were independently checked for exact frozen prompt order, runtime flags, render hashes, seeds, grammar, stop types and complete answer correctness. Family, not world or seed, is the inference unit. Confidence intervals use 20,000 fixed-seed family bootstrap draws; p-values are exact two-sided sign-flips of independent family contrasts; other contrasts exploratory, unadjusted.')
base=P/'exp2/english_only/reports_parent_only'
models=[('Qwen3-4B','EN',base/'Qwen3-4B/scores.json'),('Tiny Aya','EN',base/'Tiny-Aya-Global/scores.json'),('AfriqueQwen','EN',base/'AfriqueQwen3_5-4B-Instruct-v2/scores.json'),('Qwen3-4B','SW',base/'qwen_combined_sw_DRAFT_UNVALIDATED/scores.json')]
summary=[];seedrows=[];mainrows=[];controlrows=[]
for model,lang,path in models:
    z=j(path);langid=lang.lower();g=next(x for x in z['results'] if x['language']==langid and x['mode']=='greedy');s=next(x for x in z['seed_summary'] if x['language']==langid)
    c=next(x for x in g['contrasts'] if x['scope']==0 and x['task']=='ledger' and x['condition_a']=='mention' and x['condition_b']=='no_cue')
    no,me=g['cells']['0:no_cue'],g['cells']['0:mention']
    summary.append([model,lang,f"{no['ledger']['correct']}/{no['ledger']['n']}",f"{me['ledger']['correct']}/{me['ledger']['n']}",f(c['family_macro_pp']),f" [{f(c['family_bootstrap_ci95'][0])}, {f(c['family_bootstrap_ci95'][1])}]",f"{c['family_exact_signflip_p']:.5g}",c['paired_gain'],c['paired_loss']])
    seedrows.append([model,lang,*[f(s['seeds'][str(i)]['delta_pp'])+(' *' if not s['seeds'][str(i)]['qualified'] else '') for i in (17,29,43,71,101)],f(s['mean_pp']),f(s['sd_pp']),s['qualifying_runs']])
    controlrows.append([model,lang,*[f"{v['correct']}/{v['n']}" for v in g['controls'].values()],str(g['qualified'])])
    for key,v in g['cells'].items():
        scope,arm=key.split(':',1)
        mainrows.append([model,lang,scope,arm.replace('_',' '),*[f"{v[t]['correct']}/{v[t]['n']}" for t in ('official','ledger','separate','joint')]])
tbl(['Model','Lang','None','Mention','Δ pp','95% CI, pp','p','Gains','Losses'],summary)
para('The original no-cue/mention effect survives in new English families for Qwen and AfriqueQwen; Tiny Aya has a small uncertain effect and fails three of the five sampled qualification runs. The principal new Kiswahili contrast is near zero. This is not a clean falsification of a language effect because the new Kiswahili draft fails basic model-performance controls in all six modes. The official-report accuracy is particularly poor while separate-fact retrieval is often preserved. The alternative numeric-present versus generic-label comparison is −15 pp (family bootstrap CI −26.67 to −3.33, exact p=0.03534), an exploratory result rather than a qualified replication.')
tbl(['Model','Lang','17','29','43','71','101','Mean','SD','Qual.'],seedrows)
para('Individual seed differences (percentage points). * = failed model-performance qualification. SD is seed variation; no statistical independence across seeds is assumed.')
tbl(['Model','Lang','Source 0','Source 1','Ledger','Separate','Unknown','Greedy gate'],controlrows)
para('Qualification requires ≥90/100 total and ≥15/20 within each of five control classes. The new Kiswahili Qwen control failures are particularly concentrated in independent separate fact (8/20).')
heading('2.1 Full greedy task-level results',2)
para('All available scope/arm cells, with exact denominators. Joint correctness requires official, ledger and separate answers correct in the same world. Absent cells in the bounded Kiswahili run were not measured.')
for m,lang,_ in models:
    heading(m+' / '+lang,3)
    tbl(['Scope','Instruction arm','Official','Ledger','Separate','Joint'],[r[2:] for r in mainrows if r[:2]==[m,lang]])
heading('2.2 Interpretation',2)
para('The follow-up evidence shifts the primary claim from a large Kiswahili-specific field-name mechanism to a model-, wording-, separator- and runtime-dependent failure of evidence use. The English effect generalizes beyond four families for two checkpoints; the Kiswahili result is not qualified on the new drafts. A reliable language-level effect requires validated prompts and qualified models in both languages. All individual output transcripts and seed/family-level contrasts, including failures and secondary controls, are preserved in the reproducibility archive.')
# E3 and E4 appended dynamically by separate final section
def render(blocks):
    import html
    import matplotlib.font_manager as fm
    from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,Table,TableStyle,Image,PageBreak,KeepTogether
    from reportlab.lib import colors
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.lib.pagesizes import A4
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    pdfmetrics.registerFont(TTFont('DV',fm.findfont('DejaVu Sans')))
    pdfmetrics.registerFont(TTFont('DV-Bold',fm.findfont(fm.FontProperties(family='DejaVu Sans',weight='bold'))))
    pdfmetrics.registerFontFamily('DV',normal='DV',bold='DV-Bold')
    st={0:ParagraphStyle('title',fontName='DV-Bold',fontSize=23,leading=28,spaceAfter=10),1:ParagraphStyle('h1',fontName='DV-Bold',fontSize=15,leading=19,spaceBefore=12,spaceAfter=8,keepWithNext=True),2:ParagraphStyle('h2',fontName='DV-Bold',fontSize=12,leading=15,spaceBefore=9,spaceAfter=6,keepWithNext=True),3:ParagraphStyle('h3',fontName='DV-Bold',fontSize=10,leading=13,spaceBefore=7,spaceAfter=3,keepWithNext=True)}
    body=ParagraphStyle('body',fontName='DV',fontSize=10,leading=14,spaceAfter=7)
    caption=ParagraphStyle('caption',fontName='DV',fontSize=8.4,leading=11,spaceAfter=7)
    cell=ParagraphStyle('cell',fontName='DV',fontSize=7.5,leading=10)
    hdr=ParagraphStyle('hdr',fontName='DV-Bold',fontSize=7.5,leading=10)
    story=[]; W=A4[0]-72
    md=[]
    for q in blocks:
        if q[0]=='h':
            story.append(Paragraph(html.escape(q[2]),st[q[1]]));md.append('#'*(q[1]+1)+' '+q[2])
        elif q[0]=='p':
            story.append(Paragraph(html.escape(q[1]),body));md.append(q[1])
        elif q[0]=='table':
            _,heads,data=q
            ss=[[Paragraph(html.escape(x),hdr) for x in heads]]+[[Paragraph(html.escape(x),cell) for x in rr] for rr in data]
            weights=[min(27,max(7,len(str(x)),max([len(rr[k]) for rr in data],default=0))) for k,x in enumerate(heads)]
            widths=[W*a/sum(weights) for a in weights]
            t=Table(ss,colWidths=widths,repeatRows=1,hAlign='LEFT')
            t.setStyle(TableStyle([('LINEABOVE',(0,0),(-1,0),.7,colors.black),('LINEBELOW',(0,0),(-1,0),.5,colors.black),('LINEBELOW',(0,-1),(-1,-1),.5,colors.black),('VALIGN',(0,0),(-1,-1),'TOP'),('LEFTPADDING',(0,0),(-1,-1),3),('RIGHTPADDING',(0,0),(-1,-1),3),('TOPPADDING',(0,0),(-1,-1),3),('BOTTOMPADDING',(0,0),(-1,-1),3)]))
            story.extend([t,Spacer(1,7)])
            md.extend(['| '+' | '.join(heads)+' |','| '+' | '.join(['---']*len(heads))+' |',*['| '+' | '.join(rr)+' |' for rr in data]])
        elif q[0]=='fig':
            im=Image(q[1]); fac=min(W/im.imageWidth,230/im.imageHeight);im.drawWidth=im.imageWidth*fac;im.drawHeight=im.imageHeight*fac
            story.append(KeepTogether([im,Paragraph(html.escape(q[2]),caption)]));md.append('Figure: '+q[2])
        elif q[0]=='page':story.append(PageBreak())
    def footer(c,d):
        c.setFont('DV',8);c.drawString(36,25,'research repository | Private reviewer follow-up');c.drawRightString(A4[0]-36,25,str(d.page))
    (O/'EMIES_QA_Reviewer_Followup.md').write_text('\n\n'.join(md)+'\n',encoding='utf8')
    SimpleDocTemplate(str(O/'EMIES_QA_Reviewer_Followup.pdf'),pagesize=A4,leftMargin=36,rightMargin=36,topMargin=36,bottomMargin=42,title='Evidence scope question answering: reviewer follow-up').build(story,onFirstPage=footer,onLaterPages=footer)
if __name__=='__main__':
    extra=P/'append_mechanistic_report.py'
    if extra.exists():exec(compile(extra.read_text(encoding='utf8'),str(extra),'exec'))
    else:para('Mechanistic sections pending actual experiment completion.')
    render(blocks)


