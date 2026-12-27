"""Reuse the supplemental blind Opus audit. No online execution."""
from pathlib import Path
import json,collections
from analyze import read
def compare(rows,extra):
    idx={(r['model'],r['arm'],r['id']):r for r in rows}
    assert len(extra)==300 and len({(r['model'],r['arm'],r['id']) for r in extra})==300
    summary={}
    for m in ['all','O','G','N']:
        for arm in 'ABUT':
            sub=[r for r in extra if (m=='all' or r['model']==m) and r['arm']==arm]
            assert len(sub)==(75 if m=='all' else 25)
            c=collections.Counter()
            for r in sub:
                main=idx[r['model'],r['arm'],r['id']]['labels']
                op=r['label']
                assert op in ['P','L','S','U']
                c['n']+=1
                c['PP']+=main=='PP'
                c['GPT1']+=main[0]=='P'
                c['GPT2']+=main[1]=='P'
                c['Opus']+=op=='P'
                c['both_families']+=op=='P' and main=='PP'
                c['opus_only']+=op=='P' and 'P' not in main
                c['PP_not_opus']+=op!='P' and main=='PP'
            summary[m+'_'+arm]=dict(c)
    return summary
if __name__=='__main__':
    root=Path(__file__).resolve().parent
    print(json.dumps(compare(read(root/'edits.jsonl'),json.loads((root/'audit.json').read_text())),indent=2))
