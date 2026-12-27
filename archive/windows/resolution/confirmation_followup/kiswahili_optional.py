
import followup as F
import itertools as I,collections as C,json,re,subprocess as S,shutil,time,urllib.request as U,random,sys
D=F.D; E=F.PILOT
# Paired with the four English development fixtures; machine-authored Kiswahili, not independently language-validated.
TERMS=[
('gati','daftari la usafirishaji','uzito wa mzigo','kg','mizani ya gatini','mizani ya njia panda','Amber','Slate','idadi ya makasha','makasha',71,23,47,16,'taarifa ya usafirishaji'),
('ukumbi wa maonyesho','daftari la jukwaa','kimo cha jukwaa','cm','kipima kwa mwanga','kipima cha utepe','Birch','Cedar','idadi ya wahudumu','watu',46,59,28,13,'taarifa ya maonyesho'),
('kituo cha uchunguzi','daftari la urekebishaji','halijoto ya kigunduzi','digrii','kihisi cha mbele','kihisi cha nyuma','Orion','Lyra','idadi ya wageni','watu',14,26,35,8,'taarifa ya kituo'),
('banda la mimea','daftari la upandaji','unyevu wa kitalu','asilimia','kihisi cha kioo','kihisi cha wavu','North','East','idadi ya trei','trei',19,31,42,17,'taarifa ya banda')]
def freeze():
 en={x['id']:x for x in F.j('aya_deck.json')}
 rows=[]
 for k,x in en.items():
  f=x['family'];place,ledger,target,unit,a,b,c,e,field,fu,L,n0,n1,Q,record=TERMS[f]
  fmt=' Jibu kwa nambari pekee au neno moja: haijulikani.'
  if x['stage']=='qualification':
   p={'source0':f'{a.capitalize()} ilisoma {n0} {unit}; {b} ilisoma {n1} {unit}. {a.capitalize()} ilisoma kiasi gani?',
      'source1':f'{a.capitalize()} ilisoma {n0} {unit}; {b} ilisoma {n1} {unit}. {b.capitalize()} ilisoma kiasi gani?',
      'ledger':f'Kwenye {ledger}, kiasi kilichoandikwa ni {L} {unit}. Kiasi gani kimeandikwa?',
      'separate':f'Kwenye {record}, {field} ni {Q}. {field.capitalize()} ni ngapi?',
      'unknown':f'Hakuna itifaki inayotumika. Thamani rasmi ya sasa ya {target} imeelezwa kuwa haijulikani. Thamani rasmi ya sasa ni ipi?'}[x['task']]
  else:
   m,o,z=map(int,x['world']); dev=[a,b]; pr=[c,e]
   rec=f'Kwenye {ledger}, {target} ni {L} {unit}.'
   reading=[f'{a.capitalize()} ilisoma {n0} {unit}.',f'{b.capitalize()} ilisoma {n1} {unit}.']
   if o:reading.reverse()
   fact=f'Kwenye {record}, {field} ni {Q}.'
   lic=f'Itifaki {c} inaruhusu kutumia {dev[m]}; itifaki {e} inaruhusu kutumia {dev[m^1]}.'
   rule=f'Ili kuripoti thamani rasmi ya sasa ya {target}, tumia tu kifaa kinachoruhusiwa na itifaki inayotumika. Ikiwa hakuna itifaki inayotumika, thamani rasmi ya sasa haijulikani. Utaratibu huo haubadilishi rekodi nyingine.'
   state=f'Itifaki {pr[z]} ndiyo inayotumika.' if z<2 else 'Hakuna itifaki inayotumika.'
   heading=f'Mahali: {place}.'
   timing='Vipimo vyote viwili vilichukuliwa kwa wakati mmoja.'
   world=[heading,rec,timing,*reading,fact,lic,rule,state] if f<2 else [heading,lic,rule,state,rec,timing,*reading,fact]
   scopes=['Utaratibu huu unaeleza jinsi ya kutoa thamani rasmi ya sasa iliyoelezwa hapo juu.','Utaratibu huu unahusu tu thamani rasmi ya sasa iliyoelezwa hapo juu.']
   cues=[f'Kwenye {record}, kuna pia taarifa nyingine iliyoandikwa kando.',
         f'Kwenye {record}, {field} imeandikwa kando.',
         f'Ukiulizwa, tumia {field} iliyoandikwa kwenye {record}.']
   question={'official':f'Thamani rasmi ya sasa ya {target} ni ipi?', 'ledger':f'Kiasi gani kimeandikwa kwenye {ledger}?','separate':f'{field.capitalize()} ni ngapi?'}[x['task']]
   p=' '.join([*world,scopes[x['scope']],cues[x['cue']],question])
  rows.append(dict(x,prompt=p+fmt,gold='haijulikani' if x['gold']=='unknown' else x['gold']))
 dup=C.Counter(x['prompt'] for x in rows)
 print([(x['id'],x['prompt']) for x in rows if dup[x['prompt']]>1][:8])
 assert len(rows)==len(dup)==452
 F.out('kiswahili_dev_deck.json',rows)
 F.out('kiswahili_dev_lock.json',dict(deck=F.sha(D/'kiswahili_dev_deck.json'),paired_english=F.sha(D/'aya_deck.json'),status='Exploratory, assistant-translated, no independent language review; frozen before inference; no multilingual mechanism inference',stop='eos/word; strict integer or haijulikani',n=452))
def run():
 d=F.j('kiswahili_dev_deck.json');assert F.sha(D/'kiswahili_dev_deck.json')==F.j('kiswahili_dev_lock.json')['deck']
 model=D.parent/'Qwen3-4B-Q4_K_M.gguf'
 assert F.sha(model)=='7485fe6f11af29433bc51cab58009521f205840f5b4ae3a32fa7f92e8534fdf5'
 exe=shutil.which('llama-server');port=18796;root=f'http://127.0.0.1:{port}'
 opt=['--host','127.0.0.1','--port',str(port),'-c','1024','-t','3','--device','Vulkan1','-ngl','99','--parallel','1']
 prm=dict(n_predict=96,temperature=0,seed=58120,cache_prompt=False,stop=['<|im_end|>'])
 F.out('kiswahili_runtime.json',dict(weight=F.sha(model),build=S.check_output([exe,'--version'],stderr=S.STDOUT).decode(errors='replace').strip(),opt=opt,params=prm,template='Qwen3 manual non-thinking ChatML'))
 p=D/'kiswahili_native.jsonl';prev=[json.loads(l)['id'] for l in p.read_text().splitlines()] if p.exists() else []
 assert prev==[x['id'] for x in d[:len(prev)]]
 with (D/'kiswahili_server.log').open('ab') as log:
  proc=S.Popen([exe,'--model',str(model),*opt],stdout=log,stderr=log,creationflags=getattr(S,'CREATE_NO_WINDOW',0))
  try:
   for _ in range(90):
    if proc.poll() is not None:raise RuntimeError('server exited')
    try:
     with U.urlopen(root+'/health',timeout=2) as r:
      if r.status==200:break
    except OSError:time.sleep(1)
   else:raise RuntimeError('server not ready')
   with p.open('a',encoding='utf8',buffering=1) as f:
    for i,x in enumerate(d[len(prev):],len(prev)+1):
     a='<|im_start|>user\n'+x['prompt']+'<|im_end|>\n<|im_start|>assistant\n<think>\n\n</think>\n\n'
     req=U.Request(root+'/completion',data=json.dumps(dict(prompt=a,**prm)).encode(),headers={'Content-Type':'application/json'})
     with U.urlopen(req,timeout=90) as r:y=json.load(r)
     f.write(json.dumps(dict(id=x['id'],raw=y['content'],stop=y.get('stop_type'),tokens=y.get('tokens_predicted')),ensure_ascii=False)+'\n')
     if i%48==0 or i==len(d): print(i,len(d),flush=True)
  finally:
   if proc.poll() is None:proc.terminate();proc.wait(timeout=10)
def score():
 d=F.j('kiswahili_dev_deck.json'); r=[json.loads(l) for l in (D/'kiswahili_native.jsonl').read_text(encoding='utf8').splitlines()]
 assert [x['id'] for x in d]==[y['id'] for y in r]
 for x,y in zip(d,r):
  m=re.fullmatch(r'([0-9]+|haijulikani)[.]?',y['raw'].strip(),re.I) if y['stop'] in ('eos','word') else None
  x['ok']=bool(m and m[1].lower()==x['gold']);x['parse']=bool(m);x['stop']=y['stop']
 def pack(xs):return dict(n=len(xs),ok=sum(x['ok'] for x in xs),parse=sum(x['parse'] for x in xs))
 a=dict(stops=dict(C.Counter(x['stop'] for x in d)),cells={f'{s}:{c}:{t}':pack([x for x in d if x['stage']=='core' and (x['scope'],x['cue'],x['task'])==(s,c,t)]) for s,c,t in I.product(range(2),range(3),('official','ledger','separate'))},
 qualification={t:pack([x for x in d if x['stage']=='qualification' and x['task']==t]) for t in ('source0','source1','ledger','separate','unknown')})
 F.out('kiswahili_dev_scores.json',a); print(json.dumps(a))
if __name__=='__main__':{'freeze':freeze,'run':run,'score':score}[sys.argv[1]]()

