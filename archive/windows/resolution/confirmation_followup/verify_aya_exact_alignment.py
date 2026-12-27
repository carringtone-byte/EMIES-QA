"""Tokenization only, using the exact native render of the signed cue assay."""
from pathlib import Path
from transformers import AutoTokenizer
from signed_panel_replay import EX,freeze
import json,sys,hashlib
m=Path(sys.argv[1]);t=AutoTokenizer.from_pretrained(m,local_files_only=True,trust_remote_code=False)
de=Path('kisw_fresh_digit_deck.json');b=de.read_bytes(); rr=freeze(json.loads(b));out=[]
for r in rr:
    lang=r["lang"]
    def render(s):
        text=EX[lang]+s
        txt=t.apply_chat_template([{"role":"user","content":text}],tokenize=False,add_generation_prompt=True,enable_thinking=False) if t.chat_template else text+"\n"
        if txt.endswith("<think>\n"):txt+="\n</think>\n\n"
        return txt+("Jibu: " if lang=="sw" else "Answer: ")
    ss=[render(r[x]) for x in ("base","donor")]
    z=[t(s,add_special_tokens=False).input_ids for s in ss]
    out.append(dict(id=r["id"],lang=lang,lengths=[len(x) for x in z],equal_length=len(z[0])==len(z[1]),render_sha256=[hashlib.sha256(s.encode()).hexdigest() for s in ss]))
assert len(out)==16
Path("signed_panel_aya_serial_resume/aya_exact_render_alignment.json").write_text(json.dumps({"deck_sha256":hashlib.sha256(b).hexdigest(),"rows":out},indent=2),encoding="utf8")
for r in out:print(r["id"],r["lengths"],r["equal_length"])
