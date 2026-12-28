"""Serial/resumable English-only launch. Explicit GPU handoff must occur before invoking."""
import argparse, pathlib, subprocess, sys, json, time
from run import D,deck_check,MODELS
W={
 'Qwen3-4B':pathlib.Path(r'C:\Users\researcher\Documents\ACME_Q2_Replication\paper3_dec18_reviewer_tests\resolution\Qwen3-4B-Q4_K_M.gguf'),
 'Tiny-Aya-Global':pathlib.Path(r'C:\Users\researcher\Documents\ACME_Q2_Replication\paper3_dec18_reviewer_tests\resolution\confirmation_followup\panel_weights\Aya.gguf'),
 'AfriqueQwen3.5-4B-Instruct-v2':pathlib.Path(r'C:\Users\researcher\Documents\GitHub\research_workspace\research\qwen_scope_win\afrique_win\AfriqueQwen3.5-4B-Instruct-v2.Q5_K_M.gguf')}
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--models',nargs='+',choices=MODELS,default=list(MODELS));p.add_argument('--port',type=int,default=18823);p.add_argument('--phase',choices=['greedy','seeds','both'],default='both');a=p.parse_args()
    rows,manifest=deck_check(True);assert {r['language'] for r in rows}=={'en'}
    print('ENGLISH-ONLY TRANCHE',manifest['sha256'],'rows/model',len(rows),'models',a.models,flush=True)
    for model in a.models:
        assert W[model].is_file(),f'Missing cached weights for {model}'
        print('BEGIN',model,time.strftime('%Y-%m-%d %H:%M:%S'),flush=True)
        subprocess.run([sys.executable,'-u',str(D/'run.py'),'--english-only','--model',model,'--weights',str(W[model]),'--phase',a.phase,'--language','en','--split','all','--port',str(a.port),'--save-rendered'],check=True,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
        print('COMPLETE',model,time.strftime('%Y-%m-%d %H:%M:%S'),flush=True)
    print('ENGLISH-ONLY INFERENCE COMPLETE. No bilingual qualification implied.',flush=True)

