import json,pathlib,socket,subprocess,sys,time,msvcrt,traceback
import run_primary_model_panel as P
phase_path=P.O/'continuation-status.json'
stagefile=P.O/'continuation.lock'
still_open=stagefile.open('a+b');still_open.write(b'1');still_open.flush();still_open.seek(0);msvcrt.locking(still_open.fileno(),msvcrt.LK_NBLCK,1)
def state(stage,**kw):
 P.write(phase_path,dict(stage=stage,time_utc=time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),**kw))
 print(stage,kw,flush=True)
def done(model,kind,n):
 path=P.O/(model.replace('.','_')+'.'+kind+'.jsonl')
 if not path.exists():return False
 with path.open(encoding='utf-8') as f:return sum(1 for _ in f)==n
def port_busy():
 try:
  with socket.create_connection(('127.0.0.1',18821),timeout=1):return True
 except OSError:return False
def idle_check(secs):
 def snapshot():
  return {f.name:(f.stat().st_size,f.stat().st_mtime_ns) for expression in ('*.primary.jsonl','*.samples.jsonl','*.server.log') for f in P.O.glob(expression)}
 previous=snapshot()
 free=0
 while free<secs:
  time.sleep(5)
  current=snapshot()
  free=0 if port_busy() or current!=previous else free+5
  previous=current
names=[n for n in P.panel if n not in ('MORENA-1.5B','KW5-230M')]
state('waiting-for-first-Windows-queue')
# First root queue serializes all Windows models. Socket inactivity guard covers normal transitions and the same-model handoff.
if '--resume-now' not in sys.argv: idle_check(150)
for n in names:
 if not P.model_paths[n].exists():
  state('waiting-for-weights-if-transferring',model=n)
  for _ in range(72):
   if P.model_paths[n].exists():break
   time.sleep(5)
 if not P.model_paths[n].exists():
  state('no-local-weights',model=n);continue
 if not done(n,'primary',904):
  state('primary',model=n)
  try:P.go(n,'primary')
  except Exception as e:state('primary-blocked',model=n,error=str(e));traceback.print_exc()
ready=[n for n in names if done(n,'primary',904)]
state('primary-stage-finished',complete=ready)
for n in ready:
 state('five-sampling-seeds',model=n)
 try:P.go(n,'samples')
 except Exception as e:state('sampling-blocked',model=n,error=str(e));traceback.print_exc()
 state('five-external-seed-fits',model=n)
 r=subprocess.run([sys.executable,'-u','fit_model_panel_heads.py',n],cwd=P.D)
 if r.returncode:state('head-fits-blocked',model=n,returncode=r.returncode)
subprocess.run([sys.executable,'summarize_model_panel.py'],cwd=P.D)
state('windows-complete',primary=ready,sampling=[n for n in ready if done(n,'samples',4520)],heads=[n for n in ready if (P.O/(n.replace('.','_')+'.heads')/'fit_scores.json').exists()])


