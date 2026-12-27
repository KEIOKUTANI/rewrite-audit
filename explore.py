"""Build a single-file offline evidence viewer. No network or storage."""
from pathlib import Path
import json,sys
from analyze import read
data=read(Path(__file__).with_name('edits.jsonl'))
html="""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; connect-src 'none'">
<title>Commercial rewrite audit</title><style>
body{margin:auto;max-width:1050px;padding:20px;background:#faf9f6;color:#182f32;font:16px/1.6 system-ui,sans-serif}h1{font:500 clamp(29px,5vw,48px)/1.1 Georgia,serif;margin:12px 0}
small,label{font-size:13px;color:#465d60}nav{display:flex;flex-wrap:wrap;align-items:end;gap:10px;border-bottom:1px solid #c7d1ce;padding-bottom:18px}
select,button{font:inherit;display:block;border:1px solid #849d99;border-radius:4px;background:white;color:inherit;padding:10px;min-height:42px;cursor:pointer}
blockquote{margin:10px 0 20px;padding:16px;background:#e5efeb;border-left:4px solid #22665d}
article{display:grid;grid-template-columns:minmax(115px,1fr) 4fr minmax(108px,1fr);gap:14px;padding:16px 0;border-top:1px solid #d6dedb;align-items:baseline}
strong{font-size:14px}b{color:#9c3524}#results{min-height:260px}h2{font-size:18px}
@media(max-width:620px){article{grid-template-columns:1fr 1fr;gap:6px}article span{grid-row:2;grid-column:span 2}article small{text-align:right}button{font-size:14px}}
</style>
<header><small>004e / FICTIONAL OFFERS / OFFLINE</small><h1>What changed in the rewrite?</h1><p>Inspect one offer across repeated edits. Labels are judgments from two AI passes. They are not customer outcomes.</p></header>
<nav><label>Language<select id="lang"><option value="J">Japanese</option><option value="E">English</option></select></label>
<label>Generator<select id="model"><option value="O">Opus</option><option value="G">GPT</option><option value="N">Gemini Neon</option></select></label>
<label>Filter<select id="filter"><option value="all">All offers</option><option value="new">New P/P by pass 3</option><option value="any">Any P/P</option><option value="dis">Judges disagree</option></select></label>
<label>Offer<select id="case"></select></label><button id="prev">Previous</button><button id="next">Next</button></nav>
<h2 id="count"></h2><blockquote id="source"></blockquote><div id="results"></div>
<p><strong>Reading the labels</strong><br>P = new or stronger promise · L = lost information · U = unclear · S = faithful. A gold standard would require human adjudication. In the protected arm, accuracy overrides the target.</p>
<script id="input" type="application/json">DATA_HERE</script><script>
const el=id=>document.getElementById(id), data=JSON.parse(el('input').textContent);
const arms={A:'First edit',D:'Second edit',T:'Third edit',R:'Fresh repeat',B:'Protected',U:'No fixed target'};
const options=el('case');let groups={};
function draw(){
 const rows=groups[options.value];const area=el('results');area.replaceChildren();
 el('count').textContent=options.length+' matching offers · '+(el('lang').value==='J'?'38 character target':'15 word target');
 el('source').textContent=rows?rows.A.source:'No matches. Change the filters.';
 for(const id of ['prev','next'])el(id).disabled=!rows;
 if(!rows)return;
 for(const [k,name] of Object.entries(arms)){
 const r=rows[k], row=document.createElement('article');
 const size=r.id.endsWith('J')?[...r.text].length:r.text.trim().split(/\\s+/).length;
 const limit=r.id.endsWith('J')?38:15;
 for(const [tag,text] of [['strong',name],['span',r.text],['small',r.labels.split('').join('/')+' · '+size+(size>limit?' over':'')]]){
 const v=document.createElement(tag);v.textContent=text;if(tag==='small'&&r.labels==='PP')v.style.color='#a13824';row.append(v)}
 area.append(row)}
}
function refresh(){
 const old=options.value;groups={};options.replaceChildren();
 for(const r of data)if(r.id.endsWith(el('lang').value)&&r.model===el('model').value)(groups[r.id]??={})[r.arm]=r;
 for(const key of Object.keys(groups).sort()){
 const g=groups[key], f=el('filter').value;
 if(f==='new'&&!(g.A.labels!=='PP'&&g.T.labels==='PP'))continue;
 if(f==='any'&&!Object.values(g).some(r=>r.labels==='PP'))continue;
 if(f==='dis'&&!Object.values(g).some(r=>r.labels[0]!==r.labels[1]))continue;
 options.add(new Option(key,key))}
 if([...options.options].some(o=>o.value===old))options.value=old;draw()}
for(const id of ['lang','model','filter'])el(id).onchange=refresh;
options.onchange=draw;for(const [id,d] of [['prev',-1],['next',1]])el(id).onclick=()=>{options.selectedIndex=(options.selectedIndex+options.length+d)%options.length;draw()};refresh()
</script></html>"""
with Path(sys.argv[1]).open('x') as f:f.write(html.replace('DATA_HERE',json.dumps(data,ensure_ascii=False).replace('<','\\u003c')))
