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
REL={'uses','extends','supersedes','series','related'}  # see MAINTENANCE.md, Entry fields
for e in a:
    for r in e.get('relations',[]):
        p=lambda m:bad.append(f"{e['id']}: relation {m}")
        if len(r)!=3:p('needs [entry id, kind, source link]');continue
        if r[0] not in S or r[0]==e['id']:p('to unknown entry '+r[0])
        if r[1] not in REL:p('has unknown kind '+r[1])
        if not r[2].startswith('https://') or ' ' in r[2]:p('has bad source link '+r[2])
for v in json.loads((R/'views.json').read_text()):
    for k in('id','name','for'):
        if not v.get(k):bad.append(f"views: {v.get('id','?')} missing {k}")
    for x in v.get('categories',[]):
        if x not in allcats:bad.append(f"views: {v['id']} unknown category {x}")
    for x in v.get('ids',[]):
        if x not in S:bad.append(f"views: {v['id']} unknown entry {x}")
    for x in v.get('orgs',[]):
        if len(x)!=3 or not all(x):bad.append(f"views: {v['id']} each body needs [org, heading, text]")
        elif not any(e['org']==x[0] for e in a):bad.append(f"views: {v['id']} no entry from {x[0]}")
    if v.get('kind')=='national' and not(v.get('orgs') and v.get('title') and v.get('about') and v.get('country')):bad.append(f"views: {v['id']} a national view needs orgs, title, about and country")
    if not any(e['category'] in v.get('categories',[]) or e['id'] in v.get('ids',[]) or e['org'] in [x[0] for x in v.get('orgs',[])] for e in a):bad.append(f"views: {v['id']} matches no entry")
for f in json.loads((R/'faq.json').read_text()):
    t=' '.join(f['answer']);ids={m.split('|')[0] for m in re.findall(r'\[\[([^\]]+)\]\]',t)}
    for k in ids:
        if k.startswith('c:'):
            if k[2:] not in allcats:bad.append(f"faq {f['id']}: unknown category {k}")
        elif k not in S:bad.append(f"faq {f['id']}: unknown entry {k}")
        elif k not in f['relies_on']:bad.append(f"faq {f['id']}: add {k} to relies_on")
    for k,v in f['relies_on'].items():
        if k in S and S[k]!=v:bad.append(f"faq {f['id']}: {k} changed from {v} to {S[k]}. Re-read the answer, correct it if needed, then update relies_on")
ip=json.loads((R/'ipr.json').read_text());T={e['id']:e['track'] for e in a};orgs={o for b in ip['bodies'] for o in b['orgs']}
for e in a:
    if e['track']=='de-jure' and e['org'] not in orgs:bad.append(f"ipr: {e['org']} has no patent policy row")
    if e['org']=='ITU-T' and e['type']=='Recommendation' and e['status']=='Published' and e['id'] not in ip['records']:print(f"Note: ipr.json has no patent statement link for {e['id']}, so its page links to the ITU-T row instead")
for k in ip['records']:
    if T.get(k)!='de-jure':bad.append(f'ipr records: {k} is not a formal entry')
for k in ip['licenses']:
    if T.get(k)!='de-facto':bad.append(f'ipr licenses: {k} is not a de facto entry')
for n,u in [x for b in ip['bodies'] for x in b['policy']+b['records']]+list(ip['records'].values())+[v[:2] for v in ip['licenses'].values()]:
    if not u.startswith('https://'):bad.append(f'ipr: {n} needs an https link')
if [x['date'] for x in ch]!=sorted((x['date'] for x in ch),reverse=True):bad.append('changes.json: newest first')
print('\n'.join(bad) or f'OK: {len(a)} entries');sys.exit(bool(bad))
