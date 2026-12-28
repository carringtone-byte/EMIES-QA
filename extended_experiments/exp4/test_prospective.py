import unittest
from prospective_core import *

class TestProspective(unittest.TestCase):
    def test_alignment(self):
        out={}
        for role in ('recipient','donor','control'):
            tasks={}
            for t in TASKS:
                n='42' if role=='recipient' else '73'
                words='meter '+n+' where field book entries official policy cue note '+t
                # simple character tokenizer, sufficient for deterministic alignment unit tests
                ids=[ord(c) for c in words]
                spans={'evidence':(0,words.index('official')),'rule':(words.index('official'),words.index('cue')),
                       'cue':(words.index('cue'),words.index(t,words.index('cue')))}
                tasks[t]={'text':words,'ids':ids,'offsets':[(i,i+1) for i in range(len(words))],'spans':spans}
            out[role]=tasks
        slots,msg=candidate_slots(out)
        self.assertIsNone(msg)
        self.assertTrue(slots)
        self.assertFalse(set(slots.values())&{5,6,7,8})
        out['donor']['ledger']['ids'].append(100)
        self.assertEqual(candidate_slots(out)[1],'unequal_rendered_length_ledger')

    def traces(self):
        rows=[]
        for f in DEV_IDS:
            slots={f'rule:{i}':i for i in range(8)}
            rows.append({'status':'measured','model':'TEST','language':'sw','family':f,'slots':slots,
                'credits':{str(l):{m:{x:float(i+(10 if l==2 and i<3 else 0)) for i,x in enumerate(slots)} for m in METHODS} for l in (2,4,6)}})
        return rows

    def test_seal_development(self):
        rows=self.traces()
        a=select_development(rows,'TEST','sw',list(DEV_IDS))
        self.assertEqual(a['status'],'sealed')
        self.assertEqual(len(a['policies']),11)
        for p in a['policies'].values():
            self.assertEqual(len(p['slots']),3)
        self.assertEqual(a,select_development(rows,'TEST','sw',list(DEV_IDS)))
        common=select_development(rows,'TEST','sw',list(DEV_IDS),same_cut_sensitivity=True)
        self.assertEqual(len(common['policies']),22)
        self.assertTrue(all(p['cut']==4 for m,p in common['policies'].items() if m.startswith('samecut:')))
        rows[0]['family']=HELDOUT_IDS[0]
        with self.assertRaises(AssertionError):select_development(rows,'TEST','sw',list(DEV_IDS))
        
    def test_alias_not_replaced(self):
        sel={'cut':2,'slots':['rule:0','rule:1','rule:2']}
        self.assertEqual(compile_positions(sel,{'rule:0':1,'rule:1':1,'rule:2':2})[1],'frozen_slot_alias')
        self.assertEqual(compile_positions(sel,{'rule:0':1,'rule:2':2})[1],'frozen_slot_unavailable')
        self.assertEqual(compile_positions(sel,{'rule:0':1,'rule:1':0,'rule:2':2})[0],[0,1,2])

    def test_source_class(self):
        self.assertEqual(classify(' 35 ','35',[18,29],[35,45]),'correct_recipient')
        self.assertEqual(classify('18',35,[18,29],[35,45]),'donor_leak')
        self.assertEqual(classify('45',35,[18,29],[35,45]),'recipient_wrong_field')
        self.assertEqual(classify('0',35,[18,29],[35,45]),'abstain')
        self.assertEqual(classify('0',0,[18,29],[35,45]),'correct_recipient')
        self.assertEqual(classify('35 and 40',35,[18,29],[35,45]),'other')

    def test_family_stats(self):
        X=lambda clas:{'class':clas,'terminated':True}
        b={'ledger':X('recipient_wrong_field'),'official':X('correct_recipient'),'separate':X('correct_recipient')}
        t={k:X('correct_recipient') for k in TASKS}
        c=dict(t,ledger=X('donor_leak'))
        row={'status':'measured','id':'sample','family':'F01','model':'TEST','language':'sw','method':'signed','seed':17,'baseline':b,'intervention':t,'same_condition':c,'neutral_recipient':t,'neutral_donor':t,'mention_donor':b}
        y=summarise_trial(row)
        self.assertEqual(y['selective_recovery'],1)
        self.assertEqual(y['same_condition_donor_leak'],1)
        self.assertEqual(y['interference_eligible'],1)
        self.assertEqual(y['strict_selective_recovery'],1)
        self.assertEqual(y['same_condition_strict_recovery'],0)
        rows=[row,dict(row,method='local',intervention=c)]
        s=summary(rows)
        self.assertEqual(len(s['paired_selectors']),1)
        self.assertEqual(s['paired_selectors'][0]['common_trials'],1)
        self.assertEqual(abs(s['paired_selectors'][0]['joint_contrast']['mean']),1)

    def test_exact_signflip(self):
        x=paired_inference([1,1,1],nboot=1000)
        self.assertAlmostEqual(x['p_signflip'],.25)
        self.assertEqual(x['ci95'],[1,1])

if __name__=='__main__':unittest.main()

