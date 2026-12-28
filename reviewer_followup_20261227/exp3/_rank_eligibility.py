from pathlib import Path
p=Path(r'C:\Users\researcher\Documents\GitHub\ACME-Paper-III\reviewer_followup_20261227\exp3\native_runner.py')
s=p.read_text()
old="""        eligible=list(range(n)) if eligible is None else sorted(set(eligible))
        if len(eligible)<k:raise ValueError('insufficient eligible positions')
        eps=1e-7"""
new="""        # Same nonzero-delta eligibility for every rank and every random baseline.
        # Sampling untouched earlier-prefix positions unfairly handicaps random.
        norm=torch.linalg.vector_norm(delta,dim=-1)
        proposed=list(range(n)) if eligible is None else sorted(set(eligible))
        eligible=[i for i in proposed if float(norm[i])>1e-7]
        if len(eligible)<k:raise ValueError('insufficient nonzero-delta eligible positions')"""
assert old in s
s=s.replace(old,new).replace("integrated_sum=[float(ig1.sum()),float(ig2.sum())],seconds=", "integrated_sum=[float(ig1.sum()),float(ig2.sum())],eligible=eligible,seconds=")
p.write_text(s,encoding='utf8')
