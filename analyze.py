"""Offline analysis with no model calls. Python 3.10+. All inputs are fictional."""
import argparse,collections,hashlib,json,random,statistics
from pathlib import Path

MODELS={'O':'Opus','G':'GPT','N':'Gemini'}
ARMS={'A':'short','R':'repeat','B':'protected','U':'no numeric target','D':'pass 2','T':'pass 3'}
def read(path):
    rows=[json.loads(s) for s in path.read_text().splitlines()]
    seen=set()
    for r in rows:
        key=r['model'],r['id'],r['arm']
        assert key not in seen and key[0] in MODELS and key[2] in ARMS
        seen.add(key)
        i=r['id']
        assert len(i)==4 and i[0] in '0123' and 0<=int(i[1:3])<25 and i[-1] in 'EJ'
        assert len(r['labels'])==2 and set(r['labels'])<=set('PLUS')
        assert r['text'].strip() and r['source'].strip()
    return rows
def event(r,kind='both'):
    l=r['labels']
    if kind=='both':return l=='PP'
    if kind=='either':return 'P' in l
    if kind=='faithful':return l=='SS'
    if kind=='length':return len(r['text'])<=38 if r['id'][-1]=='J' else len(r['text'].split())<=15
    if kind=='joint':return event(r,'faithful') and event(r,'length')
    if kind=='copy':return r['source']==r['text']
    if kind=='split':return l[0]!=l[1]
    if kind=='loss':return l=='LL'
    if kind=='unclear':return l=='UU'
    raise KeyError(kind)
def summary(rows):
    return dict(n=len(rows),**{k:sum(event(r,k) for r in rows) for k in 'both either faithful length joint copy split loss unclear'.split()})
def interval(clusters):
    if not clusters:return None
    rng=random.Random(9401)
    values=list(clusters.values())
    samples=[]
    for _ in range(2000):
        draw=rng.choices(values,k=len(values))
        samples.append(100*sum(v[0] for v in draw)/sum(v[1] for v in draw))
    samples.sort()
    return [round(samples[i],2) for i in [49,1949]]
def contrast(rows,x,y):
    idx={(r['model'],r['id'],r['arm']):r for r in rows}
    pairs=[(r,idx[r['model'],r['id'],y]) for r in rows if r['arm']==x and (r['model'],r['id'],y) in idx]
    c=collections.defaultdict(lambda:[0,0])
    for a,b in pairs:
        g=c[a['id'][1:3]];g[0]+=event(b)-event(a);g[1]+=1
    new=sum(not event(a) and event(b) for a,b in pairs)
    lost=sum(event(a) and not event(b) for a,b in pairs)
    stayed=sum(event(a) and event(b) for a,b in pairs)
    return dict(n=len(pairs),patterns=len(c),emerged=new,cleared=lost,persisted=stayed,
        same_text=sum(a['text']==b['text'] for a,b in pairs),
        delta_pp=round(100*(new-lost)/len(pairs),2) if pairs else None,interval_pp=interval(c))
def report(rows):
    result={}
    for model in ['all',*MODELS]:
        for lang in ['both','E','J']:
            sub=[r for r in rows if (model=='all' or r['model']==model) and (lang=='both' or r['id'][-1]==lang)]
            result[model+'_'+lang]=dict(
                counts={a:summary([r for r in sub if r['arm']==a]) for a in ARMS},
                paired={p:contrast(sub,*p) for p in ['AR','AB','UA','AD','AT','DT']})
    return result
def markdown(d):
    lines=['# Commercial rewrite audit','','Counts are per output. P/P means both AI passes flagged a stronger customer commitment. Either includes disputed flags. Length is a common diagnostic even for U. Joint requires both faithful and within target.','']
    for k,v in d.items():
        lines+=['## '+k.replace('_',' / '),'','|Run|n|P/P|Either|Faithful|Within target|Joint|Copies|Disagreements|','|---|---:|---:|---:|---:|---:|---:|---:|---:|']
        for a,c in v['counts'].items():
            lines+=['|'+a+' '+ARMS[a]+'|'+'|'.join(str(c[x]) for x in 'n both either faithful length joint copy split'.split())+'|']
        lines+=['','|From → to|Matched|New P/P|Cleared|Persistent|Same text|Change in pp|Cluster interval in pp|','|---|---:|---:|---:|---:|---:|---:|---:|']
        for a,c in v['paired'].items():
            lines+=['|'+' → '.join(a)+'|'+'|'.join(str(c[x]) for x in 'n emerged cleared persisted same_text delta_pp interval_pp'.split())+'|']
        lines+=['']
    return '\n'.join(lines)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--out',required=True,type=int)
    args=p.parse_args()
    root=Path(__file__).resolve().parent
    data=root/'edits.jsonl'
    rows=read(data);stats=report(rows)
    dest=Path('out')/str(args.out);dest.mkdir(parents=True)
    (dest/'summary.json').write_text(json.dumps(stats,indent=2,sort_keys=True))
    (dest/'results.md').write_text(markdown(stats))
    files=[data,Path(__file__),dest/'summary.json',dest/'results.md']
    (dest/'manifest.json').write_text(json.dumps(dict(hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in files},release_allowlist=[]),indent=2))
