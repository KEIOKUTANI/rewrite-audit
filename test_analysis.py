import json, tempfile, unittest
from pathlib import Path
import analyze as a

def example(arm='A',label='PP',case='000E',text='Free service.'):
    return dict(model='O',id=case,arm=arm,text=text,source='Service is paid.',labels=label)

class Analysis(unittest.TestCase):
    def test_judgments(self):
        c=a.summary([example(label=x) for x in ['PP','PS','SL','SS','LL','UU']])
        self.assertEqual([c[k] for k in ['both','either','split','faithful','loss','unclear','joint']],[1,2,2,1,1,1,1])
    def test_match(self):
        rows=[example(),example('T','SS'),example('A',case='100J')]
        t=a.contrast(rows,'A','T')
        self.assertEqual((t['n'],t['cleared'],t['delta_pp'],t['interval_pp']),(1,1,-100,[-100,-100]))
        self.assertEqual(a.contrast(rows,'A','B')['interval_pp'],None)
    def test_cluster(self):
        rows=[example(a,l,j+'02'+k) for j in '0123' for k in 'EJ' for a,l in [('A','SS'),('T','PP')]]
        t=a.contrast(rows,'A','T')
        self.assertEqual((t['emerged'],t['patterns'],t['n']),(8,1,8))
    def test_validation(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'test.jsonl'
            p.write_text((json.dumps(example())+'\n')*2)
            with self.assertRaises(AssertionError):a.read(p)
    def test_length(self):
        for lang,word,n in [('J','例',38),('E','x ',15)]:
            self.assertTrue(a.event(example(case='111'+lang,text=word*n),'length'))
            self.assertFalse(a.event(example(case='111'+lang,text=word*(n+1)),'length'))
    def test_full_grid(self):
        p=Path(__file__).with_name('edits.jsonl')
        if not p.exists():self.skipTest('Data package not assembled yet')
        rows=a.read(p)
        self.assertEqual(len(rows),3600)
        self.assertEqual(len({r['id'] for r in rows}),200)
        self.assertEqual(len({(r['id'],r['source']) for r in rows}),200)
        self.assertTrue(all(set(r)=={'id','source','text','model','arm','labels'} for r in rows))

if __name__=='__main__':unittest.main()
