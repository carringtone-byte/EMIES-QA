import json,pathlib,sys
P=pathlib.Path(sys.argv[2] if len(sys.argv)>2 else 'primary_model_panel')
BASE=pathlib.Path(sys.argv[1])
def load(f):return (P/f).read_text(encoding='utf-8-sig')
d=json.loads(load('combined_model_panel.json'))
assert len(d)==10 and all(len(p['samples'])==5 and p['heads'] for p in d.values()), 'Do not label manuscript final until all ten primary and both five-seed phases finish.'
q=[m for m,t in d.items() if all(x['qualified'] for x in t['det'].values())]
assert set(q)=={'Qwen3-4B','Tiny Aya Global','AfriqueQwen3.5-4B v2'}
s=BASE.read_text(encoding='utf8')
def replace(a,b):
 global s
 assert s.count(a)==1,(a,s.count(a))
 s=s.replace(a,b,1)
replace('Reviewer-expanded draft with qualified bilingual follow-up','Reviewer-expanded draft with a ten-checkpoint bilingual panel')
old=s.split(r'\begin{abstract}',1)[1].split(r'\end{abstract}',1)[0]
abstract=r'''
A reporting rule that limits which evidence can establish one conclusion should not prevent a model from reporting other facts. We test this distinction using synthetic prompts with a ledger, two instrument readings, and a separate fact. In an English free-response experiment, Qwen3-4B correctly abstained on all 32 unlicensed official reports but withheld a stated unrelated fact on 74/96 prompts. It also passed only 3/16 complete tests of rule-based source selection. A matched follow-up across ten checkpoints separately evaluates the official value, ledger and unrelated fact in English and draft Kiswahili with a digit-constrained interface. Three checkpoints passed direct controls in both languages. Mentioning the unrelated field reduced Qwen3-4B ledger accuracy from 6/24 to 1/24 in English and 17/24 to 0/24 in draft Kiswahili. The Kiswahili ledger change was much smaller on Tiny Aya (12/24 to 11/24) and positive on AfriqueQwen (14/24 to 16/24). Fifteen of Qwen3-4B's 17 newly wrong Kiswahili reports were instrument readings, not repetitions of the mentioned field. Five decoding seeds and five independently initialized external readouts per checkpoint characterize different sources of variability. The results establish a checkpoint- and interface-specific behavioral failure on the tested materials, not a general language difference or an internal mechanism. Independent Kiswahili validation remains pending.
'''
replace(r'\begin{abstract}'+old+r'\end{abstract}',r'\begin{abstract}'+abstract+r'\end{abstract}')
replace('We do not use activation interventions or make a claim about a model\'s internal representation of authority.',
        r'We do not use activation interventions or make a claim about a model\'s internal representation of authority. The main cross-checkpoint comparison and seed analyses are in Section~\ref{sec:mainmodelpanel}.')
section=load('paper_panel_methods_working.tex')
section+='\n'+load('primary_panel_table.tex')+'\n'+r'''
\paragraph{Qualified comparisons.}
All ten checkpoints ran all 904 primary prompts (9,040 deterministic outputs). Qwen3-4B, Tiny Aya Global and AfriqueQwen passed the same gate in both languages. The other seven remain in the main results; a forced numeric output is not evidence that the model read the intended value or understood the distinction. Overall qualification was not recovered by replacing results with a different decoder. On the Kiswahili neutral ledger contrast Qwen3-4B lost 17 paired answers and gained none; Tiny Aya lost one and gained none; AfriqueQwen lost one and gained three. For the unrelated Kiswahili fact the same edit changed 24/24 to 21/24, 19/24 to 13/24, and 24/24 to 24/24 respectively. This is not a general benefit or a general collapse. Qwen3-4B's ledger deterioration appeared in all four families (5, 5, 6 and 1 losses out of six worlds each). Leaving out any one family gave descriptive effects from $-88.9$ to $-61.1$ percentage points; corresponding ranges were $-5.6$ to $0$ for Tiny Aya and $0$ to $+11.1$ for AfriqueQwen. These are not confidence intervals. The full arm results are in Appendix~\ref{sec:allpanelarms}.
'''
section+='\n'+load('paired_source_paragraph.tex')+'\n'+r'''
\begin{figure}[htbp]
\centering\small
\setlength{\unitlength}{0.6mm}
\begin{tabular}{@{}lp{64mm}rr@{}}\toprule
Qualified checkpoint & Matched Kiswahili ledger change (correct out of 24) & Losses & Gains\\ \midrule
Qwen3-4B & \begin{picture}(105,6)\put(1,3){\line(1,0){102}}\put(82,0){\line(0,1){6}}\put(14,2){\rule{40.8mm}{1.2mm}}\end{picture} & 17 & 0\\
Tiny Aya Global & \begin{picture}(105,6)\put(1,3){\line(1,0){102}}\put(82,0){\line(0,1){6}}\put(78,2){\rule{2.4mm}{1.2mm}}\end{picture} & 1 & 0\\
AfriqueQwen3.5-4B v2 & \begin{picture}(105,6)\put(1,3){\line(1,0){102}}\put(82,0){\line(0,1){6}}\put(82,2){\rule{4.8mm}{1.2mm}}\end{picture} & 1 & 3\\ \midrule
& \begin{picture}(105,6)\put(9,1){$-18$}\put(39,1){$-10$}\put(81,1){$0$}\put(99,1){$+5$}\end{picture} & &\\
\bottomrule\end{tabular}
\caption{Direction and magnitude of the paired no-cue to field-mention ledger difference at neutral scope. Only bilingually qualified checkpoints are plotted; Table~\ref{tab:mainpanel} accounts for all ten. The nominal zero is the vertical mark. Bars show finite-deck net changes, not estimated population effects.}
\end{figure}
'''
section+='\n'+load('primary_panel_seedtable.tex')+'\n'+r'''
For Qwen3-4B, all five seeded decoding repetitions qualified in each language; the English ledger difference averaged $-20.8$ pp (SD $0.0$ pp) and the draft Kiswahili difference averaged $-70.8$ pp (SD $2.9$ pp). This is robustness to the tested decoding settings on the same prompts; it does not remove checkpoint dependence. Table~\ref{tab:panelseeds} shows the other checkpoint and seed combinations. Sampling summaries include the same preselected seeds even if a seed does not qualify. External heads use 360 training examples and 72 examples in two held-out English families; a task-only head scores 56/72 on total accuracy and 8/24 on official roles. Each frozen checkpoint was used for five unpermuted and five matched label-permuted fits. The benchmark's answer-role mapping is applied externally rather than generated by the model. Neither this split nor the five fits establishes uncertainty for new languages, scenarios or independently pretrained models.

'''
replace(r'\section{Discussion}',section+r'\section{Discussion}')
replace('The experiments separate three requirements.', 'The large Qwen3-4B ledger effect survived five decoding seeds but was not shared by the other two bilingually qualified checkpoints. The test therefore identifies a failure worth measuring, not a general claim about Kiswahili or field cues. The experiments separate three requirements.')
replace(r'\clearpage'+'\n'+r'\begin{thebibliography}{9}',r'''\clearpage
\section{Complete arm results for the ten-checkpoint panel}
\label{sec:allpanelarms}
The following counts include both qualified and nonqualified runs. For every model, four authored families contribute six worlds each to every displayed arm. The official answer and two fixed reports were requested in independent generations. Code, raw answers, run manifests, qualification categories, fitted weights and paired transition audits accompany the paper.
'''+load('primary_panel_allarms.tex')+'\n'+r'\clearpage'+'\n'+r'\begin{thebibliography}{9}')
s=s.replace(chr(92)+chr(39)+'s', chr(39)+'s')

s=s.replace(r'\begin{tabular}{@{}lrrrrrr@{}}\toprule',r'\setlength{\tabcolsep}{3pt}\begin{tabular}{@{}lrrrrrr@{}}\toprule')
replace('Controlled Tests of Evidence Scope in a Language Model','Controlled Tests of Evidence Scope across Ten Language Models')
replace('We study one quantized checkpoint, one runtime and eight authored English families in the original experiment with a shared synthetic scaffold.', 'The original experiment studies one quantized checkpoint, one runtime and eight authored English families with a shared synthetic scaffold. The panel adds nine checkpoints but shares the bilingual follow-up fixtures; it does not provide nine independent scenario sets.')
replace('Runtime, checkpoint revision and quantization are logged by model.', r'Eight checkpoints ran under llama.cpp on Windows (seven at Q4\_K\_M; AfriqueQwen at Q5\_K\_M). KW5 and MORENA used a native PyTorch CPU runtime. Runtime, checkpoint revision and quantization are logged by model.')
replace(r'Table~\ref{tab:panelseeds} shows the other checkpoint and seed combinations.',r'AfriqueQwen qualified in both languages on all five decoding seeds; its Kiswahili mean ledger contrast was $+7.5$ pp (SD $5.4$ pp), and its English contrast was zero on all five. Tiny Aya qualified on four of five seeds in each language. Its mean Kiswahili difference was $-9.2$ pp (SD $3.5$ pp) over the full five, with the same English mean (SD $5.4$ pp). These distinct responses are not explained by the choice of one greedy decoding run. Table~\ref{tab:panelseeds} shows all checkpoint and seed combinations.')

out=pathlib.Path('When_a_Reporting_Rule_Changes_the_Wrong_Answer_Ten_Checkpoint_Panel.tex')
out.write_text(s,encoding='utf8');print(out.name)

