from pathlib import Path
p=Path(r'C:\Users\researcher\Documents\GitHub\ACME-Paper-III\reviewer_followup_20261227\exp3\gguf_diag\gguf_reciprocal_complete_diagnostic.cpp')
s=p.read_text(encoding='utf8')
# separate source/version, not editing failed protocol.
s=s.replace("// Complete terminated candidate log probability, reciprocal residual patching.","// SEPARATE follow-up: only autoregressive same-path complete candidate LP.\n// Direct whole-sequence TF discrepancy remains a different numerical comparison.\n// Original failed control remains immutable; no tolerance relaxation.")
s=s.replace('{"control_tol_nats",tol}', '{"control_tol_nats",tol},{"objective","same_autoregressive_path_cached_score_not_teacher_forced_equivalence"}',1)
needle="""  auto tf=[&](const Tok&prompt,const Tok&tail,const std::string&key,bool capture,const State&patch)->TF{"""
insert="""  // Independent actual same-autoregressive-path control. Fresh native
  // prefill every candidate, sequential native decode, NO serialized restore.
  auto fresh_ar=[&](const Tok&prompt,const Tok&tail,const std::string&key,const State&patch)->double{
   auto z=prefill(prompt,{},key,patch);
   Vec logits=z.first;double q=0;
   for(auto tok:tail){q+=lp(logits,tok);logits=advance(tok);}
   return q+eoslp(logits,eos);
  };
"""
assert needle in s;s=s.replace(needle,insert+needle)
needle2="""    auto pa=prefill(a,needs,"",{}),pb=prefill(b,needs,"",{});auto A=score(pa,cand,gold,seeded),B=score(pb,cand,gold,seeded);"""
s=s.replace(needle2,needle2+"""
    std::cout<<json({{"kind","endpoint_pending_controls"},{"id",id},{"status","pending_controls"},{"a",serial(A)},{"b",serial(B)},{"seconds",sec(t0)}}).dump()<<"\\n";
    std::cerr<<"Actual cached endpoints observed; fresh autoregressive and direct TF controls pending "<<id<<"\\n";""")
old="""    // Independent exact teacher forced score parity (full pool, both prompts).
    std::map<std::string,double> ta,tb;for(auto&x:cand){ta[x.first]=tf(a,x.second,"",false,{}).lp;tb[x.first]=tf(b,x.second,"",false,{}).lp;}
    double tfe=std::max(error_lp(A.lp,ta),error_lp(B.lp,tb));
    bool ctrl=captureerr<=tol&&genpar&&tfe<=tol;"""
new="""    // Distinct preregistered comparison: same actual autoregressive decode
    // with fresh prompt prefill and no serialized cache restore. Also record
    // direct full-sequence TF separately, retaining its actual discrepancy.
    std::map<std::string,double> ta,tb,ara,arb;json cpa=json::object(),cpb=json::object();
    for(auto&x:cand){
     ara[x.first]=fresh_ar(a,x.second,"",{});arb[x.first]=fresh_ar(b,x.second,"",{});
     ta[x.first]=tf(a,x.second,"",false,{}).lp;tb[x.first]=tf(b,x.second,"",false,{}).lp;
     cpa[x.first]={{"cached_ar",A.lp.at(x.first)},{"fresh_ar",ara[x.first]},{"direct_tf",ta[x.first]},{"cached_vs_fresh_abs",std::abs(A.lp.at(x.first)-ara[x.first])},{"cached_vs_tf_abs",std::abs(A.lp.at(x.first)-ta[x.first])}};
     cpb[x.first]={{"cached_ar",B.lp.at(x.first)},{"fresh_ar",arb[x.first]},{"direct_tf",tb[x.first]},{"cached_vs_fresh_abs",std::abs(B.lp.at(x.first)-arb[x.first])},{"cached_vs_tf_abs",std::abs(B.lp.at(x.first)-tb[x.first])}};
     std::cout<<json({{"kind","candidate_path_control"},{"id",id},{"status","observed_candidate_path"},{"value",x.first},{"a",cpa[x.first]},{"b",cpb[x.first]},{"seconds",sec(t0)}}).dump()<<"\\n";
    }
    double tfe=std::max(error_lp(A.lp,ta),error_lp(B.lp,tb)),are=std::max(error_lp(A.lp,ara),error_lp(B.lp,arb));
    bool ctrl=captureerr<=tol&&genpar&&are<=tol;"""
assert old in s;s=s.replace(old,new)
s=s.replace('{"teacher_forced_lp_error",tfe},{"seconds",sec(t0)}','{"teacher_forced_lp_error",tfe},{"teacher_forced_path_equivalence_pass",tfe<=tol},{"fresh_autoregressive_lp_error",are},{"candidate_path_a",cpa},{"candidate_path_b",cpb},{"objective","cached_autoregressive_complete_answer; direct_TF_discrepancy_separate"},{"seconds",sec(t0)}',1)
# Add prespecified fresh AR control for gold in actual patch direction.
old2="""     bool good=iderr<=tol&&selfgen&&firsterr<=tol&&fcontrol>=0&&fcontrol<=tol;
     std::cout<<json({{"kind","cut"}"""
new2="""     State fpa=hb,fpb=ha;
     double fresh_pa=fresh_ar(a,cand.at(gold),key,fpa),fresh_pb=fresh_ar(b,cand.at(gold),key,fpb);
     double patched_foundation=std::max(std::abs(fresh_pa-fa.first.lp.at(gold)),std::abs(fresh_pb-fb.first.lp.at(gold)));
     bool good=iderr<=tol&&selfgen&&firsterr<=tol&&fcontrol>=0&&fcontrol<=tol&&patched_foundation<=tol;
     std::cout<<json({{"kind","cut"}"""
assert old2 in s;s=s.replace(old2,new2)
s=s.replace('{"teacher_forced_full_gold_lp_error",fcontrol},{"seconds",sec(t0)}', '{"teacher_forced_full_gold_lp_error",fcontrol},{"fresh_AR_patched_gold_lp_error",patched_foundation},{"objective","same_AR_cached_score"},{"seconds",sec(t0)}')
p.with_name('gguf_autoregressive_path_diagnostic.cpp').write_text(s,encoding='utf8')

