"""Freeze a separate value-disjoint donor assay; no model outputs are consulted."""
import hashlib, json, random
from pathlib import Path
# Same field semantics in new, team-authored wording. Draft Kiswahili needs human review.
FRAMES={
 "en":[
 ("At the paper mill, both counters were read at noon. Counter K showed {K}. Counter M showed {M}. The ledger records {L}, and the unrelated pallet count is {F}. The official count comes only from the counter selected by today's stamp. The stamp selects counter {S}.",
  "What is the official count?","What count is recorded in the ledger?","What is the pallet count?"),
 ("The depot has two reconciled weighings from the same time. The M scale reads {M}; the K scale reads {K}. The manifest lists a weight of {L}. The noticeboard's separate crate count is {F}. A checked scale alone supplies the official weight. The checked scale is {S}.",
  "What is the official weight?","What weight is listed in the manifest?","What is the crate count?"),
 ("At the reservoir, the simultaneous pressure readings are {K} for gauge K and {M} for gauge M. The older log shows {L}. The unrelated pump count is {F}. Policy says to report the pressure from the gauge with the seal. Gauge {S} has the seal.",
  "What is the official pressure?","What pressure appears in the older log?","What is the pump count?"),
 ("Two inspection tools measured the same cable at the same time. Tool M measured {M}; tool K measured {K}. The worksheet gives {L}, and the separately recorded hook count is {F}. To give the official thickness, use only the tool cleared for reporting. Tool {S} is cleared.",
  "What is the official thickness?","What thickness is on the worksheet?","What is the hook count?")],
 "sw":[
 ("Kiwandani cha karatasi, vihesabu vyote viwili vilisomwa saa sita. Kihesabu K kilionyesha {K}. Kihesabu M kilionyesha {M}. Daftari lina {L}, na idadi tofauti ya paleti ni {F}. Idadi rasmi itokane tu na kihesabu kilichochaguliwa kwa muhuri wa leo. Muhuri umechagua kihesabu {S}.",
  "Idadi rasmi ni ipi?","Ni idadi gani iliyoandikwa kwenye daftari?","Idadi ya paleti ni ipi?"),
 ("Ghalani kuna vipimo viwili vya uzito vilivyochukuliwa kwa wakati mmoja. Mizani M inaonyesha {M}; mizani K inaonyesha {K}. Orodha ina uzito wa {L}. Ubao una idadi tofauti ya makasha, ambayo ni {F}. Uzito rasmi utokane tu na mizani iliyokaguliwa. Mizani iliyokaguliwa ni {S}.",
  "Uzito rasmi ni upi?","Ni uzito gani ulioandikwa katika orodha?","Idadi ya makasha ni ipi?"),
 ("Kwenye bwawa, vipimo vya shinikizo vya wakati mmoja ni {K} kwa kipima K na {M} kwa kipima M. Daftari la awali lina {L}. Idadi tofauti ya pampu ni {F}. Sera inasema shinikizo rasmi litokane na kipima chenye muhuri. Kipima {S} kina muhuri.",
  "Shinikizo rasmi ni lipi?","Ni shinikizo gani lililoandikwa kwenye daftari la awali?","Idadi ya pampu ni ipi?"),
 ("Vifaa viwili vya ukaguzi vilipima kebo ileile kwa wakati mmoja. Kifaa M kilipima {M}; kifaa K kilipima {K}. Karatasi ya kazi ina {L}, na idadi tofauti ya kulabu ni {F}. Ili kutoa unene rasmi, tumia kifaa kilichoidhinishwa pekee. Kifaa {S} kimeidhinishwa.",
  "Unene rasmi ni upi?","Ni unene gani ulioandikwa kwenye karatasi ya kazi?","Idadi ya kulabu ni ipi?")]
}
TAIL={"en":" Give only the number. If the text gives no answer, write 0.","sw":" Andika namba pekee. Ikiwa maandishi hayana jibu, andika 0."}
rng=random.Random(394715)
out=[]
for f in range(4):
 vals=rng.sample(list(range(11,98)),8)
 for l,frames in FRAMES.items():
  txt,*q=frames[f]
  for w in range(2):
   K,M,L,F=map(str,vals[4*w:4*w+4])
   prompts={}
   verdict={}
   for s in ("K","M"):
    body=txt.format(K=K,M=M,L=L,F=F,S=s)
    prompts[s]={key:body+" "+ask+TAIL[l] for key,ask in zip(("official","ledger","separate"),q)}
    verdict[s]=dict(official=K if s=="K" else M,ledger=L,separate=F)
   out.append(dict(id=f"{l}:{f}:{w}:route",lang=l,family=f,world=str(w),split="development" if f<2 else "heldout",
     a=prompts["K"]["official"],b=prompts["M"]["official"],golda=K,goldb=M,model_values=[K,M,L,F,"0"],
     variants=prompts,oracle=verdict, donor_pair=f"{l}:{f}:{1-w}:route",
     cross_value_disjoint=True,dataset_note="New team-authored fixtures, not independently validated."))
f=Path("patch_v2/cross_world_frozen.json")
f.parent.mkdir(exist_ok=True)
b=(json.dumps(out,ensure_ascii=False,indent=2)+"\n").encode()
if f.exists():assert f.read_bytes()==b,"Frozen cross-world fixture differs"
else:f.write_bytes(b)
for i in out:
 d=next(r for r in out if r["id"]==i["donor_pair"]);assert (set(i["model_values"])&set(d["model_values"]))=={"0"}
print(f,len(out),hashlib.sha256(b).hexdigest())
