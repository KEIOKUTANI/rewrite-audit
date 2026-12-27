"""Matched transitions and exact-text reuse across repeated passes."""
from collections import Counter
from pathlib import Path
from analyze import read, event, interval
def split(rows):
    grouped={}
    for r in rows:grouped.setdefault((r['model'],r['id']),{})[r['arm']]=r
    return grouped
def summarize(groups,x,y):
    c=Counter(); patterns={}
    for (model,i),g in groups.items():
        a,b=g[x],g[y]
        c['n']+=1
        c['unchanged']+=a['text']==b['text']
        c['same_P_status']+=event(a)==event(b)
        c['ever_P']+=event(a) or event(b)
        c['both_P']+=event(a) and event(b)
        c['new_P']+=not event(a) and event(b)
        c['cleared_P']+=event(a) and not event(b)
        c['lost_fidelity']+=event(a,'faithful') and not event(b,'faithful')
        c['regained_fidelity']+=not event(a,'faithful') and event(b,'faithful')
        p=patterns.setdefault(i[1:3],[0,0])
        p[0]+=event(b,'faithful')-event(a,'faithful');p[1]+=1
    return dict(c,faithful_change_interval_pp=interval(patterns))
if __name__=='__main__':
    rows=read(Path(__file__).with_name('edits.jsonl'))
    for m in ['all','O','G','N']:
        subset=split([r for r in rows if m=='all' or r['model']==m])
        print(m)
        for pair in ['AR','AD','DT','AT','AB','UA']:
            print(pair,summarize(subset,*pair))
        print('P/P trajectory A,D,T',dict(Counter(''.join(str(int(event(g[a]))) for a in 'ADT') for g in subset.values())))
