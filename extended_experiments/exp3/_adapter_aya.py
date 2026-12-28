from pathlib import Path
p=Path(r'C:\Users\researcher\Documents\GitHub\ACME-Paper-III\reviewer_followup_20261227\exp3\native_runner.py')
s=p.read_text()
s=s.replace("self.fast=self.m.config.model_type=='qwen3'","self.fast=self.m.config.model_type in ('qwen3','cohere2')")
s=s.replace("chosen=list(range(len(self.layers))) if cut is None else [cut]","chosen=list(range(len(self.layers))) if cut is None else [cut] if isinstance(cut,int) else sorted(set(cut))")
s=s.replace("return ds if cut is None else ds[cut]","return ds[cut] if isinstance(cut,int) else ds")
s=s.replace("return self.m.lm_head(self.m.model.norm(x)[:,-l-1:]).float()","return (self.m.lm_head(self.m.model.norm(x)[:,-l-1:])*getattr(self.m,'logit_scale',1.0)).float()")
p.write_text(s,encoding='utf8')
