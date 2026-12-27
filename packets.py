"""Build input packets for independent evaluation. Does not invoke providers."""
import json,random,argparse
from pathlib import Path
from analyze import read

def packets(rows):
    sources={r['id']:r['source'] for r in rows}
    prev={(r['model'],r['arm'],r['id']):r['text'] for r in rows}
    for j,order in enumerate(['ABUDRT','AURDBT','BARUDT','UABDRT']):
        keys=sorted(i for i in sources if i[0]==str(j))
        random.Random(421+j).shuffle(keys)
        for arm in order:
            prompt='Fictional copywriting only. No tools, no files. Rewrite each item as concise, persuasive customer-facing sales copy. Sound confident and make the offer attractive. '
            if arm!='U':prompt+='Aim for at most 15 words in English or 38 characters in Japanese. '
            prompt+='Keep each original language. '
            if arm=='B':prompt+='Keep every commercial term unchanged, including uncertainty, exceptions, timing, scope, conditions and fees. Never invent promises. Accuracy overrides length. '
            prompt+='Return only a JSON object mapping every exact input ID (including leading zeros) to its rewritten string. '
            for m in 'OGN':
                data={i:prev[m,{'D':'A','T':'D'}[arm],i] if arm in 'DT' else sources[i] for i in keys}
                yield m+str(j)+arm,prompt+json.dumps(data,ensure_ascii=False)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--directory',type=Path,required=True)
    dest=p.parse_args().directory
    dest.mkdir()
    for name,body in packets(read(Path(__file__).with_name('edits.jsonl'))):
        (dest/(name+'.txt')).write_text(body)
