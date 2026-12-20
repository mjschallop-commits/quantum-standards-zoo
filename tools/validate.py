"""Check data/standards.json before publishing. Exit code 1 if anything is wrong."""
import json,re,sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent.parent))
from linkkind import KINDS
R=pathlib.Path(__file__).resolve().parent.parent/'data'
a=json.loads((R/'standards.json').read_text());c=json.loads((R/'categories.json').read_text());ch=json.loads((R/'changes.json').read_text())
cats={t:{x[0] for g in c[t] for x in g[1]} for t in c}
OK={'de-jure':{'Published','Approved','In development','Withdrawn','Status unconfirmed'},'de-facto':{'Established','Widely used','Emerging'}}
bad=[];seen=set()
for e in a:
    i=e.get('id','?');p=lambda m:bad.append(f'{i}: {m}')
    for k in('id','track','designation','title','org','type','status','category','description','url','checked'):
        if not e.get(k):p('missing '+k)
    if i in seen:p('duplicate id')
    seen.add(i)
    if not re.fullmatch(r'[a-z0-9-]+',i):p('bad id')
    if e['status'] not in OK[e['track']]:p('bad status '+e['status'])
    if e['category'] not in cats[e['track']]:p('bad category '+e['category'])
    if e.get('date') and not re.fullmatch(r'\d{4}(-\d\d){0,2}',e['date']):p('bad date')
    if not re.fullmatch(r'\d{4}-\d\d-\d\d',e['checked']):p('bad checked date')
    if e['track']=='de-facto' and not e.get('basis'):p('de facto entry needs a basis')
    if e['track']=='de-jure' and not e.get('body_url'):p('missing body_url')
    if not isinstance(e.get('sources'),list):p('missing sources')
    if e.get('url_kind') and e['url_kind'] not in KINDS:p('unknown url_kind '+e['url_kind'])
    if any(s[1] in(e['url'],e.get('body_url')) for s in e.get('sources',[])):p('a source repeats the main or committee link')
    for s in e.get('sources',[]):
        if len(s)>2 and s[2] not in KINDS:p('unknown link kind '+s[2])
    for u in[e['url']]+([e['body_url']] if e.get('body_url') else [])+[s[1] for s in e['sources']+e.get('related',[])]:
        if not u.startswith('https://') or ' ' in u:p('bad link '+u)
S={e['id']:e['status'] for e in a};allcats=set().union(*cats.values())
for f in json.loads((R/'faq.json').read_text()):
    t=' '.join(f['answer']);ids={m.split('|')[0] for m in re.findall(r'\[\[([^\]]+)\]\]',t)}
    for k in ids:
        if k.startswith('c:'):
            if k[2:] not in allcats:bad.append(f"faq {f['id']}: unknown category {k}")
        elif k not in S:bad.append(f"faq {f['id']}: unknown entry {k}")
        elif k not in f['relies_on']:bad.append(f"faq {f['id']}: add {k} to relies_on")
    for k,v in f['relies_on'].items():
        if k in S and S[k]!=v:bad.append(f"faq {f['id']}: {k} changed from {v} to {S[k]}. Re-read the answer, correct it if needed, then update relies_on")
if [x['date'] for x in ch]!=sorted((x['date'] for x in ch),reverse=True):bad.append('changes.json: newest first')
print('\n'.join(bad) or f'OK: {len(a)} entries');sys.exit(bool(bad))
