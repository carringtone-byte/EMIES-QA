from pathlib import Path
p=Path(r'C:\Users\researcher\Documents\GitHub\ACME-Paper-III\reviewer_followup_20261227\exp3\benchmark_native_offload.py')
s=p.read_text(encoding='utf8').replace("max_abs_error=0.,max_abs_weight=0.","max_finite_abs_error=0.,max_abs_weight=0.")
s=s.replace("z['max_abs_error']=max(z['max_abs_error'],float(dif.max()) if dif.numel() else 0.)","fin=dif[torch.isfinite(dif)]\n     z['max_finite_abs_error']=max(z['max_finite_abs_error'],float(fin.max()) if fin.numel() else 0.)")
p.write_text(s,encoding='utf8')

