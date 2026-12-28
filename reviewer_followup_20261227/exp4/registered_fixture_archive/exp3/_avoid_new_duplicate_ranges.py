from pathlib import Path
p=Path(r'C:\Users\researcher\Documents\GitHub\ACME-Paper-III\reviewer_followup_20261227\exp3\resume_exact_native_qwen4.py')
s=p.read_text(encoding='utf8')
s=s.replace("    old_piece=partials/(name+'.range.part.piece.'+str(offset));old_hdr=partials/(name+'.range.part.header.'+str(offset))","    new_piece=None; range_start=offset\n    old_piece=partials/(name+'.range.part.piece.'+str(offset));old_hdr=partials/(name+'.range.part.header.'+str(offset))")
s=s.replace("     data=xp.read_bytes();source='new_range'","     data=xp.read_bytes();source='new_range';new_piece=xp")
s=s.replace("    # New chunk caches are intentionally kept until complete hash succeeds.","    # A verified new piece is now durably appended; avoid duplicate temporary\n    # multi-GB cache while retaining original historical pieces and range headers.\n    with (d/'range_ledger.jsonl').open('a',encoding='utf8') as led:\n     led.write(json.dumps(dict(file=name,start=range_start,end=offset-1,sha256=hashlib.sha256(data).hexdigest(),source=source))+'\\n');led.flush();os.fsync(led.fileno())\n    if new_piece is not None:\n     assert new_piece.resolve().parent==chunks.resolve() and new_piece.name.startswith(name+'.piece.')\n     new_piece.unlink()")
p.write_text(s,encoding='utf8')

