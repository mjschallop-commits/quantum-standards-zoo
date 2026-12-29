"""Build the public site into dist/. Python 3.9+, no packages needed.
   python3 build.py [https://your-domain] [--api-form]
   --api-form: for AWS, where the contact form is sent to the site's own /api/feedback.
   Without it, the form opens a filled-in GitHub issue for the visitor to submit."""
import json,re,shutil,subprocess,sys,pathlib,csv
from html import escape as E
from linkkind import KINDS,main_kind,source_kind,guess
R=pathlib.Path(__file__).resolve().parent;D=R/'dist'
API='--api-form' in sys.argv;args=[x for x in sys.argv[1:] if not x.startswith('--')]
base=(args[0] if args else 'https://quantumstandardszoo.org').rstrip('/');REPO='https://github.com/mjschallop-commits/quantum-standards-zoo'
subprocess.run([sys.executable,R/'tools/validate.py'],check=True)
shutil.rmtree(D,ignore_errors=True);(D/'s').mkdir(parents=True)
shutil.copytree(R/'data',D/'data',ignore=shutil.ignore_patterns('proposals.json','watchlist.json','faq.json','ipr.json'))
shutil.copy(R/'schema/standards.schema.json',D/'data');shutil.copytree(R/'src/fonts',D/'fonts')
for f in('style.css','favicon.svg','favicon.ico','og.png','BingSiteAuth.xml'):  # BingSiteAuth.xml verifies the site with Bing Webmaster Tools; keep it
    shutil.copy(R/'src'/f,D)
load=lambda f:json.loads((R/'data'/f).read_text())
a,c,log,faq,views=load('standards.json'),load('categories.json'),load('changes.json'),load('faq.json'),load('views.json')
BY={e['id']:e for e in a};REL={'uses':('Uses','Used by'),'extends':('Extends','Extended by'),'supersedes':('Supersedes','Superseded by'),'series':('Same series','Same series'),'related':('Related','Related')}
links={e['id']:[] for e in a}  # each entry's related standards, both directions: (label, other id, source)
for e in a:
    for o,k,u in e.get('relations',[]):links[e['id']].append((REL[k][0],o,u));links[o].append((REL[k][1],e['id'],u))
inview=lambda v,e:e['category'] in v['categories'] or e['id'] in v.get('ids',[]) or e['org'] in [o[0] for o in v.get('orgs',[])]
NAT={o[0]:v for v in views if v.get('kind')=='national' for o in v['orgs']}  # issuing body -> its national view
cats=[(x[0],x[1],x[2],t) for t in c for g in c[t] for x in g[1]];N={x[0]:x[1] for x in cats}
M='Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split()
def date(s):
    if not s:return ''
    p=s.split('-');return (f'{int(p[2])} ' if len(p)>2 else '')+(M[int(p[1])-1]+' ' if len(p)>1 else '')+p[0]
last=max([e['checked'] for e in a]+[x['date'] for x in log])
CLS={'Published':'p','Established':'p','Approved':'a','In development':'d','Widely used':'d','Withdrawn':'w'}
pill=lambda e:f'<span class="st {CLS.get(e["status"],"u")}">{E(e["status"])}</span>'
cite=f'Schallop, M. J. (2026). <em>Quantum Standards Zoo</em>. Edition of {date(last)}. {base}/'
# Zenodo concept DOI, read from a top-level 'doi:' line in CITATION.cff once one has been published
DOI=next((m.group(1) for m in [re.search(r'^doi:\s*"?(10\.\d{4,9}/[^\s"]+)"?\s*$',(R/'CITATION.cff').read_text(),re.M)] if m),'') if (R/'CITATION.cff').exists() else ''
if DOI:cite+=f' <a href="https://doi.org/{DOI}">https://doi.org/{DOI}</a>'
ld=lambda o:'<script type="application/ld+json">'+json.dumps(o,ensure_ascii=False).replace('<','\\u003c')+'</script>'
def head(title,desc,path,up='',extra=''):
    u=f'{base}/{path}'
    return f'''<link rel="canonical" href="{u}"><link rel="icon" href="{up}favicon.svg" type="image/svg+xml"><link rel="icon" href="{up}favicon.ico" sizes="32x32"><link rel="alternate" type="application/rss+xml" title="Quantum Standards Zoo: changes" href="{up}feed.xml">
<meta property="og:type" content="website"><meta property="og:site_name" content="Quantum Standards Zoo"><meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(desc)}"><meta property="og:url" content="{u}"><meta property="og:image" content="{base}/og.png"><meta property="og:image:alt" content="Quantum Standards Zoo: formal and de facto quantum standards"><meta name="twitter:card" content="summary_large_image">
{extra}'''
def header(h):
    nav=[('browse','Browse'),('c-de-facto','De facto'),('changes','Changes'),('method','Method')]
    return f'<a class="skip" href="#main">Skip to content</a>\n<header class="band"><div class="in"><a class="name" href="{h}#browse" aria-label="QS Zoo, Quantum Standards Zoo"><svg class="mark" width="42" height="42" viewBox="0 0 48 48" fill="none" stroke="currentColor" stroke-linecap="round" aria-hidden="true"><path d="M4 42V20A20 16 0 0 1 44 20V42M2 43H46" stroke-width="2.6"/><path d="M9 11.6V42" stroke-width="1.5" opacity="0.45"/><path d="M15 10.0V42" stroke-width="1.5" opacity="0.45"/><path d="M21 10.0V42" stroke-width="3.7" opacity="0.90"/><path d="M27 10.0V42" stroke-width="3.7" opacity="0.90"/><path d="M33 10.0V42" stroke-width="1.5" opacity="0.45"/><path d="M39 11.6V42" stroke-width="1.5" opacity="0.45"/></svg><span class="word"><span class="short"><span class="ket"><svg class="kb" width="8" height="30" viewBox="0 0 12 48" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" aria-hidden="true"><path d="M6 6V42"/></svg>QS<svg class="ka" width="12" height="30" viewBox="0 0 19 48" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 6L15 24L4 42"/></svg></span> Zoo</span> <span class="full">Quantum Standards Zoo</span></span></a>\n<form class="hs" role="search" action="{h or "./"}#list"><label class="vh" for="hq">Search the catalog</label><input id="hq" name="q" type="search" placeholder="Search" autocomplete="off"><button aria-label="Search"><svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" aria-hidden="true"><circle cx="10.5" cy="10.5" r="6.5"/><path d="M15.5 15.5L21 21"/></svg></button></form>\n<nav aria-label="Main">'+''.join(f'<a href="{h}#{i}">{n}</a>' for i,n in nav)+f'<a href="{h}faq.html">Questions</a><a href="{h}about.html">About</a><a href="{h}#contact">Contact</a></nav></div></header>'
def footer(h):
    up=h
    return f'''<footer class="band"><div class="in">Independent catalog, not affiliated with any standards body. Official documents prevail. Not legal or compliance advice. Last updated {date(last)}.
<p class="foot2"><a href="{h}#changes">Changes</a><a href="{h}#cite">How to cite</a><a href="{up}faq.html">Common questions</a><a href="{up}ipr.html">Patent policies and IPR</a><a href="{up}about.html">About and legal</a><a href="{up}about.html#related">Related catalogs</a><a href="{up}about.html#privacy">Privacy</a><a href="{up}data/standards.csv" download>Download CSV</a><a href="{up}data/standards.json">JSON</a><a href="{up}feed.xml">RSS feed</a><a href="{REPO}">GitHub</a></p>
<p class="foot"><a href="{h}#contact">Contact: send a correction or suggest a standard</a><span>Copyright (C) 2026 Michael J. Schallop. Data and text: <a href="https://creativecommons.org/licenses/by/4.0/" rel="license">CC BY 4.0</a></span></p>
<p class="marks">QS Zoo, <span class="ket"><svg class="kb" width="0.3em" height="1.15em" viewBox="0 0 12 48" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" aria-hidden="true"><path d="M6 6V42"/></svg>QS<svg class="ka" width="0.45em" height="1.15em" viewBox="0 0 19 48" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 6L15 24L4 42"/></svg> Zoo</span>, QSZ, Quantum Standards Zoo and the fringe-cage logo are service marks of Michael J. Schallop.</p></div></footer>'''
def page(title,desc,path,body,extra=''):
    up='../' if '/' in path else '';h=up or './'
    return f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>{E(title)} | Quantum Standards Zoo</title><meta name="description" content="{E(desc)}"><meta name="viewport" content="width=device-width,initial-scale=1"><link rel="stylesheet" href="{up}style.css">
{head(title+' | Quantum Standards Zoo',desc,path,up,extra)}</head><body>
{header(h)}
<main class="band" id="main" tabindex="-1"><div class="in"><article class="entry">{body}</article></div></main>
{footer(h)}</body></html>'''
crumbs=lambda *ps:{'@context':'https://schema.org','@type':'BreadcrumbList','itemListElement':[{'@type':'ListItem','position':n+1,'name':nm,'item':f'{base}/{u}'} for n,(nm,u) in enumerate((('Quantum Standards Zoo',''),)+ps)]}
# Patent policies and IPR records: data/ipr.json holds the policies, licenses and links; nothing here lists, counts or assesses patents
IPR=json.loads((R/'data/ipr.json').read_text());BODY={o:b for b in IPR['bodies'] for o in b['orgs']};IB={b['id']:b for b in IPR['bodies']}
def ipr(e):
    if e['track']=='de-facto':
        l=IPR['licenses'].get(e['id'])
        return f'<h2 id="ipr">License</h2><p><a href="{E(l[1])}">{E(l[0])}</a>{", "+E(l[2]) if l[2] else ""}. A license covers what its project publishes, not every implementation of the idea. <a href="../ipr.html#licenses">About these licenses</a></p>' if l else ''
    b=IB['irtf'] if e['committee'].startswith('IRTF') else BODY[e['org']];r=IPR['records'].get(e['id'])
    if e['org']=='IETF/IRTF':
        d=e['designation'];r=['IPR disclosures for '+d,'https://datatracker.ietf.org/ipr/search/?submit=draft&id='+(d.replace(' ','').lower() if d.startswith('RFC ') else d)]
    nm=b['name'].split(',')[0]
    if b.get('entry'):return f'<h2 id="ipr">Patents and IPR</h2><p>{E(b["entry"])} <a href="../ipr.html#{b["id"]}">Where to look</a>. No declaration does not mean that no patents apply.</p>'
    return '<h2 id="ipr">Patents and IPR</h2><p>'+(f'See the official IPR records for this document: <a href="{E(r[1])}">{E(r[0])}</a>. ' if r else f'See the <a href="../ipr.html#{b["id"]}">patent policy and records of {E(nm)}</a>. ')+'No declaration does not mean that no patents apply.'+(f' <a href="../ipr.html#{b["id"]}">Patent policy of {E(nm)}</a>' if r else '')+'</p>'
# Entry pages
for e in a:
    f=e['track']=='de-facto';same=e['title']==e['designation']
    src=([] if f else [[e.get('body_name') or (e['committee'] if e['committee'].split(' ')[0] in e['org'].split('/') else f"{e['org']} {e['committee']}".strip()),e['body_url'],'overview' if e.get('body_name') else 'committee']])+[[s[0],s[1],source_kind(e,s)] for s in e['sources']]
    mk=main_kind(e);go=KINDS[mk][1]
    if mk=='workitem' and e['org']=='ITU-T':e=dict(e,note=(e.get('note','')+' ' if e.get('note') else '')+'ITU-T drafts are open only to ITU members, so the link goes to the public work-item record, which shows the status, editors and expected timing.')
    dl=[('Steward' if f else 'Body',e['org']),('Committee',e['committee']),('Type',e['type']),('Since' if f else 'Date',date(e['date']) or ('' if f else 'Not published or not confirmed')),('Category',N[e['category']])]+([('Country',NAT[e['org']]['country'])] if e['org'] in NAT else [])+[('Checked',date(e['checked']))]
    body=f'''<a href="../c/{e['category']}.html">{E(N[e['category']])}</a><h1>{E(e['designation'])}</h1>{'' if same else f'<p class="sub">{E(e["title"])}</p>'}{pill(e)}{f'<p class="kindline">Part of <a href="../v/{NAT[e["org"]]["id"]}.html">{E(NAT[e["org"]]["title"])}</a></p>' if e['org'] in NAT else ''}<h2>What it covers</h2><p>{E(e['description'])}</p>{f"<h2>Why it is listed as de facto</h2><p>{E(e['basis'])}</p>" if f else ''}{f"<h2>Note</h2><p>{E(e['note'])}</p>" if e.get('note') else ''}<a class="go" href="{E(e['url'])}">{go}</a><p class="kindline">Link type: {E(KINDS[mk][0])}</p><dl>{''.join(f'<dt>{k}</dt><dd>{E(v)}</dd>' for k,v in dl if v)}</dl>{'<h2>Related standards</h2><ul class="srcs">'+''.join(f'<li><span class="kind">{lb}</span> <a href="{o}.html">{E(BY[o]["designation"])}</a>{"" if BY[o]["title"]==BY[o]["designation"] else ": "+E(BY[o]["title"])} <a class="relsrc" href="{E(u)}">(source)</a></li>' for lb,o,u in links[e['id']])+'</ul>' if links[e['id']] else ''}<h2>Sources</h2><ul class="srcs">{''.join(f'<li><span class="kind">{E(KINDS[k][0])}</span> <a href="{E(u)}">{E(n)}</a></li>' for n,u,k in src)}</ul>{ipr(e)}{'<h2>Learn more</h2><ul>'+''.join(f'<li><a href="{E(u)}">{E(n)}</a></li>' for n,u in e['related'])+'</ul>' if e.get('related') else ''}<p style="margin-top:26px"><a href="../#contact-{e['id']}">Suggest a correction to this entry</a></p>'''
    t={'@context':'https://schema.org','@type':'DefinedTerm','name':e['designation'],'alternateName':e['title'],'description':e['description'],'url':f"{base}/s/{e['id']}.html",'termCode':e['id'],'sameAs':e['url'],'inDefinedTermSet':{'@type':'DefinedTermSet','name':'Quantum Standards Zoo','url':base+'/'}}
    if same:del t['alternateName']
    (D/'s'/(e['id']+'.html')).write_text(page(e['designation']+('' if same else ' – '+e['title']),e['description'],f"s/{e['id']}.html",body,ld([t,crumbs((N[e['category']],f"c/{e['category']}.html"),(e['designation'],f"s/{e['id']}.html"))])))
# IPR page
_l=lambda x:', '.join(f'<a href="{E(u)}">{E(n)}</a>' for n,u in x)
_df=[e for e in a if e['track']=='de-facto'];_no=[e for e in _df if e['id'] not in IPR['licenses']]
_cards=''.join(f'<h3 id="{b["id"]}">{E(b["name"])}</h3><p>{E(b["position"])}</p><ul class="srcs"><li><span class="kind">Policy</span> {_l(b["policy"])}</li><li><span class="kind">Records</span> {_l(b["records"])}</li></ul>' for b in IPR['bodies'])
_rows=''.join(f'<tr><th scope="row"><a href="s/{i}.html">{E(BY[i]["designation"])}</a></th><td><a href="{E(l[1])}">{E(l[0])}</a>{", "+E(l[2]) if l[2] else ""}</td><td>{E(l[3])}</td></tr>' for i,l in IPR['licenses'].items())
(D/'ipr.html').write_text(page('Patent policies and IPR records','Links to the official patent policies and IPR records of the standards bodies behind quantum standards, and to the licenses of de facto standards.','ipr.html',(R/'src/ipr.html').read_text().replace('<!--DIRECT-->',''.join(f'<li>{E(b["name"])}: {_l(b["records"])}</li>' for b in IPR['bodies'])).replace('<!--BODIES-->',_cards).replace('<!--LICENSED-->',f'{len(_df)-len(_no)} of the {len(_df)}').replace('<!--LICENSES-->',_rows).replace('<!--NOLICENSE-->',', '.join(f'<a href="s/{e["id"]}.html">{E(e["designation"])}</a>' for e in _no)).replace('<!--CHECKED-->',date(IPR['checked'])),ld(crumbs(('Patent policies and IPR records','ipr.html')))))
# About page
# Change the date below only when the privacy text changes
PRIVEND='<p>Michael J. Schallop is responsible for this site. To ask what is held about you, or to have it corrected or deleted, use the <a href="./#contact">contact page</a>. Last updated December 19, 2026.</p>'
priv=('''<p>The site runs on Amazon Web Services. A contact form submission, with your name and email if you give them, goes to the editor and is deleted from the site's database after 180 days. A copy stays in the editor's email. Your details are used only to ask about your submission and are never published.</p>''' if API else
 f'''<p>The site is hosted on GitHub Pages. GitHub logs visitors' IP addresses for security, as its <a href="https://docs.github.com/en/site-policy/privacy-policies/github-general-privacy-statement">privacy statement</a> explains.</p><p>The contact form runs in your browser. It opens a draft on GitHub or in your own email program, and nothing is sent until you send it there. If you submit on GitHub, your text and GitHub username are public and stay public until the issue is deleted. Submissions are read with the help of an AI assistant and checked against official sources. The catalog's files do not record who sent a submission.</p><p>If you email instead, your message goes to the editor's UC Berkeley mailbox. It may be forwarded to the editor's Gmail account and read there with the help of Claude, an AI assistant made by Anthropic. Your name and address are used only to handle your submission and are not published. Emails are deleted within 12 months after the submission is resolved.</p>''')
# The editor's photo appears once src/editor.jpg exists
photo=''
if (R/'src/editor.jpg').exists():
    shutil.copy(R/'src/editor.jpg',D);photo='<img src="editor.jpg" width="120" height="120" alt="Michael J. Schallop">'
bib=f"""@misc{{quantumstandardszoo,
  title  = {{Quantum Standards Zoo}},
  author = {{Schallop, Michael J.}},
  year   = {{2026}},
  note   = {{Edition of {date(last)}}},
  url    = {{{base}/}}"""+(f",\n  doi    = {{{DOI}}}" if DOI else '')+"\n}"
(D/'about.html').write_text(page('About','Who edits the Quantum Standards Zoo, how it is made, how to cite it, and its legal and privacy notices.','about.html',(R/'src/about.html').read_text().replace('<!--PRIVACY-->',priv+PRIVEND).replace('<!--PHOTO-->',photo).replace('<!--CITE-->',cite).replace('<!--BIBTEX-->',E(bib))))
# Category pages
desc='An independent catalog of formal and de facto quantum standards, with descriptions, status and links to official sources.'
used=[(i,[e for e in a if e['category']==i]) for i,*_ in cats];used=[x for x in used if x[1]];(D/'c').mkdir()
about={x[0]:(x[2],x[3]) for x in cats}
for i,x in used:
    d,t=about[i];k='de facto quantum standards' if t=='de-facto' else 'quantum standards';st={}
    for e in x:st[e['status']]=st.get(e['status'],0)+1
    count=f"{len(x)} {'entry' if len(x)==1 else 'entries'}: "+', '.join(f'{v} {s.lower()}' for s,v in st.items())+'.'
    body=f'<a href="../">All categories</a><h1>{E(N[i])}: {k}</h1><p class="sub">{E(d)}</p><p>{count} Last updated {date(last)}.</p><ul class="clist">'+''.join(f'<li><a href="../s/{e["id"]}.html">{E(e["designation"])}</a> {pill(e)} {date(e["date"])}<br>{"" if e["title"]==e["designation"] else E(e["title"])+". "}{E(e["description"])}</li>' for e in x)+f'</ul><p style="margin-top:22px"><a href="../#c-{i}">Filter and search these entries</a></p>'
    li={'@context':'https://schema.org','@type':'ItemList','name':f'{N[i]}: {k}','numberOfItems':len(x),'itemListElement':[{'@type':'ListItem','position':n+1,'name':e['designation'],'url':f"{base}/s/{e['id']}.html"} for n,e in enumerate(x)]}
    (D/'c'/(i+'.html')).write_text(page(f'{N[i]}: {k}',f'{d} {count}',f'c/{i}.html',body,ld([li,crumbs((N[i],f'c/{i}.html'))])))
# Views by role: each lists the entries in its categories, plus any it names. National views list the entries of their bodies, grouped by body
row=lambda e,k='':f'<li><a href="../s/{e["id"]}.html">{E(e["designation"])}</a> {pill(e)} {date(e["date"])}<br>{"" if e["title"]==e["designation"] else E(e["title"])+". "}{E(e["description"])}{k}</li>'
(D/'v').mkdir()
for v in views:
    x=[e for e in a if inview(v,e)];vc=[i for i,*_ in cats if any(e['category']==i for e in x)]
    body=f'<a href="../">All categories</a><h1>{E(v["name"])}: quantum standards</h1><p class="sub">{E(v["for"])}</p><p>{len(x)} entries from {len(vc)} categories. Last updated {date(last)}.</p>'+''.join(f'<h2><a href="../c/{i}.html">{E(N[i])}</a>{" (de facto)" if about[i][1]=="de-facto" else ""}</h2><ul class="clist">'+''.join(f'<li><a href="../s/{e["id"]}.html">{E(e["designation"])}</a> {pill(e)} {date(e["date"])}<br>{"" if e["title"]==e["designation"] else E(e["title"])+". "}{E(e["description"])}</li>' for e in x if e['category']==i)+'</ul>' for i in vc)+f'<p style="margin-top:22px"><a href="../?view={v["id"]}#list">Filter and search these entries</a></p>'
    vt=v.get('title') or f'Quantum standards: {v["name"]}'
    if v.get('kind')=='national':
        sec=[(o,[e for e in x if e['org']==o[0]]) for o in v['orgs']]
        body=f'<a href="../">All categories</a><h1>{E(vt)}</h1><p class="sub">{E(v["for"])}</p><p>{len(x)} entries. Last updated {date(last)}. <a href="../#national">How national entries are chosen</a></p>'+''.join(f'<h2 id="{o[0].lower()}">{E(o[0])}: {E(o[1][0].lower()+o[1][1:])}</h2><p>{E(o[2])}</p><ul class="clist">'+''.join(row(e,f' <span class="kindline">{E(e["type"])}. Category: <a href="../c/{e["category"]}.html">{E(N[e["category"]])}</a></span>') for e in y)+'</ul>' for o,y in sec if y)+f'<h2>A note on terms</h2><p>{E(v["about"])}</p><p style="margin-top:22px"><a href="../?view={v["id"]}#list">Filter and search these entries</a></p>'
    li={'@context':'https://schema.org','@type':'ItemList','name':vt,'description':v['for'],'numberOfItems':len(x),'itemListElement':[{'@type':'ListItem','position':n+1,'name':e['designation'],'url':f"{base}/s/{e['id']}.html"} for n,e in enumerate(x)]}
    v['n']=len(x);v['mod']=max(e['checked'] for e in x)
    (D/'v'/(v['id']+'.html')).write_text(page(vt,f'{v["for"]} {len(x)} entries.',f'v/{v["id"]}.html',body,ld([li,crumbs((v['name'],f'v/{v["id"]}.html'))])))
# Questions page
J=[e for e in a if e['track']=='de-jure'];n=lambda s:sum(e['status']==s for e in J)
orgs={}
for e in J:orgs[e['org']]=orgs.get(e['org'],0)+1
top=sorted(orgs.items(),key=lambda z:-z[1])[:8];top=[f'{o} ({m})' for o,m in top]
tok={'date':date(last),'formal':len(J),'defacto':len(a)-len(J),'published':n('Published'),'development':n('In development'),'approved':n('Approved'),'withdrawn':n('Withdrawn'),'bodies':', '.join(top[:-1])+' and '+top[-1]}
DES={e['id']:e['designation'] for e in a}
def rich(p,links):
    p=E(re.sub(r'\{\{(\w+)\}\}',lambda m:str(tok[m[1]]),p),quote=False)
    def ref(m):
        k,_,txt=m[1].partition('|');u=f'c/{k[2:]}.html' if k.startswith('c:') else f's/{k}.html';txt=txt or E(DES[k],quote=False)
        return f'<a href="{u}">{txt}</a>' if links else txt
    p=re.sub(r'\[\[([^\]]+)\]\]',ref,p)
    return re.sub(r'\[([^\]]+)\]\(([^)]+)\)',r'<a href="\2">\1</a>' if links else r'\1',p)
body='<h1>Common questions about quantum standards</h1><p class="sub">Short answers, each linked to the entries behind it.</p><ul>'+''.join(f'<li><a href="#{f["id"]}">{E(f["question"])}</a></li>' for f in faq)+'</ul>'+''.join(f'<h2 id="{f["id"]}">{E(f["question"])}</h2>'+''.join(f'<p>{rich(p,1)}</p>' for p in f['answer']) for f in faq)
import html as _h
ql={'@context':'https://schema.org','@type':'FAQPage','dateModified':last,'mainEntity':[{'@type':'Question','name':f['question'],'url':f"{base}/faq.html#{f['id']}",'acceptedAnswer':{'@type':'Answer','text':_h.unescape(' '.join(rich(p,0) for p in f['answer']))}} for f in faq]}
(D/'faq.html').write_text(page('Common questions about quantum standards','Short answers on quantum standards: who makes them, post-quantum cryptography, QKD, quantum computing, benchmarking and OpenQASM.','faq.html',body,ld(ql)))
# Home page: the list is in the HTML, so it works without JavaScript
key=[('p','Published',n('Published')),('a','Approved, not yet published',n('Approved')),('d','In development',n('In development')),('w','Withdrawn',n('Withdrawn')),('u','Status unconfirmed',n('Status unconfirmed')),('f','De facto',len(a)-len(J))]
rows=''
for i,nm,d,t in cats:
    x=[e for e in a if e['category']==i]
    if x:rows+=f'<h2 class="grp"><a href="c/{i}.html">{E(nm)}</a>{" (de facto)" if t=="de-facto" else ""}</h2><p class="gd">{E(d)}</p>'+''.join(f'<div class="row"><a href="s/{e["id"]}.html">{E(e["designation"])}</a><div>{"" if e["title"]==e["designation"] else "<p>"+E(e["title"])+"</p>"}<p>{E(e["description"])}</p></div><div>{pill(e)}<br>{date(e["date"]) or "No date"}</div></div>' for e in x)
dated=[e['date'] for e in a if e['date']]
data={'@context':'https://schema.org','@type':'Dataset','name':'Quantum Standards Zoo','alternateName':['QS Zoo','QuantumStandardsZoo'],'description':desc,'url':base+'/','creator':{'@type':'Person','name':'Michael J. Schallop'},'datePublished':min(x['date'] for x in log),'dateModified':last,'version':last,'temporalCoverage':f"{min(dated)}/{max(dated)}",'isAccessibleForFree':True,'license':'https://creativecommons.org/licenses/by/4.0/','keywords':['quantum standards','quantum computing','quantum key distribution','post-quantum cryptography'],'distribution':[{'@type':'DataDownload','encodingFormat':m,'contentUrl':f'{base}/data/standards.{x}'} for m,x in(('text/csv','csv'),('application/json','json'))]}
site={'@context':'https://schema.org','@type':'WebSite','name':'Quantum Standards Zoo','alternateName':['QS Zoo','QuantumStandardsZoo'],'url':base+'/','potentialAction':{'@type':'SearchAction','target':{'@type':'EntryPoint','urlTemplate':base+'/?q={search_term_string}'},'query-input':'required name=search_term_string'}}
h=(R/'src/index.html').read_text()
logs='';prev=''
for x in log:
    logs+=('' if x['date']==prev else f'<h2>{date(x["date"])}</h2>')+f'<p>{E(x["text"])}</p>';prev=x['date']
for k,v in{'HEAD':head('Quantum Standards Zoo (QS Zoo)',desc,'',extra=ld([site,data])),**{K:''.join(f'<a class="view" href="v/{v["id"]}.html" data-v="{v["id"]}" aria-pressed="false">{E(v["name"])} <i>{v["n"]}</i></a>' for v in views if (v.get('kind')=='national')==nat) for K,nat in(('VIEWS',False),('NATIONAL',True))},'HEADER':header(''),'FOOTER':footer(''),'ROWS':rows,'LOG':logs,'CITE':cite,
 'SUM':f'{len(J)} formal standards and projects, and {len(a)-len(J)} de facto standards. Last updated {date(last)}.',
 'KEYS':''.join(f'<span class="cells"><b class="{k}" aria-hidden="true"></b>{l} ({m})</span>' for k,l,m in key if m)}.items():
    if f'<!--{k}-->' not in h:sys.exit('index.html is missing '+k)
    h=h.replace(f'<!--{k}-->',v)
if API:h=h.replace('<html lang="en">','<html lang="en" data-form="api">',1)
(D/'index.html').write_text(h)
with open(D/'data/standards.csv','w',newline='') as fh:
    w=csv.writer(fh);k=['designation','title','track','org','committee','type','status','date','category','description','basis','note','url','checked','id'];w.writerow(k);w.writerows([e.get(x,'') for x in k] for e in a)
(D/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join(f'<url><loc>{base}/{p}</loc><lastmod>{m}</lastmod></url>' for p,m in[('',last),('about.html',last),('faq.html',last),('ipr.html',last)]+[(f'c/{i}.html',max(e['checked'] for e in x)) for i,x in used]+[(f"v/{v['id']}.html",v['mod']) for v in views]+[(f"s/{e['id']}.html",e['checked']) for e in a])+'</urlset>')
# Everyone may crawl everything. The named robots serve AI assistants and search; naming them makes the permission explicit
BOTS=['Googlebot','Bingbot','OAI-SearchBot','GPTBot','ChatGPT-User','ClaudeBot','Claude-SearchBot','Claude-User','Google-Extended','PerplexityBot','Applebot']
(D/'robots.txt').write_text('User-agent: *\nAllow: /\n\n'+''.join(f'User-agent: {b}\n' for b in BOTS)+f'Allow: /\n\nSitemap: {base}/sitemap.xml\n')
(D/'llms.txt').write_text(f'''# Quantum Standards Zoo

> {desc} {len(J)} formal standards and projects and {len(a)-len(J)} de facto standards. Edited by Michael J. Schallop. Last updated {date(last)}.

Each entry has its own page with a description, status, date, official link, sources and the date it was last checked. Official documents prevail over this catalog. Data and text: CC BY 4.0. Cite as: {re.sub('<[^>]+>','',cite)}

## Start here
- [Common questions]({base}/faq.html): short answers about quantum standards, with links to entries
- [Patent policies and IPR records]({base}/ipr.html): official patent policies, IPR records and licenses, by standards body
- [All standards (CSV)]({base}/data/standards.csv)
- [All standards (JSON)]({base}/data/standards.json)
- [About]({base}/about.html): editor, method, license and legal notices

## Views by role and country
'''+''.join(f'- [{v.get("title",v["name"])}]({base}/v/{v["id"]}.html): {v["for"]}\n' for v in views)+'''

## Categories
'''+''.join(f'- [{N[i]}{" (de facto)" if i.startswith("df-") else ""}]({base}/c/{i}.html): {len(x)} entries\n' for i,x in used))
(D/'404.html').write_text('<!DOCTYPE html><html lang="en"><meta charset="utf-8"><title>Page not found | Quantum Standards Zoo</title><meta name="viewport" content="width=device-width,initial-scale=1"><link rel="stylesheet" href="/style.css"><main class="band"><h1>Page not found</h1><p><a href="/">Browse the Quantum Standards Zoo</a></p></main></html>')
# RSS feed of the change log, newest 50 lines
import datetime as _dt,hashlib as _h
_rfc=lambda d:_dt.datetime.fromisoformat(d).replace(hour=12).strftime('%a, %d %b %Y %H:%M:%S +0000')
_kind={'new':'New','status':'Status change','correction':'Update'}
_items=''.join(f"""<item><title>{E(_kind.get(x["kind"],"Update"))}: {E(x["text"] if len(x["text"])<=100 else x["text"][:100].rsplit(" ",1)[0]+"…")}</title><link>{base}/#changes</link><guid isPermaLink="false">qsz-{x["date"]}-{_h.sha256(x["text"].encode()).hexdigest()[:12]}</guid><pubDate>{_rfc(x["date"])}</pubDate><description>{E(x["text"])}</description></item>
""" for x in log[:50])
(D/'feed.xml').write_text(f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom"><channel><title>Quantum Standards Zoo: changes</title><link>{base}/</link><atom:link href="{base}/feed.xml" rel="self" type="application/rss+xml"/><description>New entries, status changes and updates in the Quantum Standards Zoo catalog.</description><language>en</language><lastBuildDate>{_rfc(last)}</lastBuildDate>
{_items}</channel></rss>
""")
# Cache-bust the stylesheet so browsers fetch the new one after every change
import hashlib
_v=hashlib.sha256((R/'src/style.css').read_bytes()).hexdigest()[:10]
for _f in D.rglob('*.html'):
    _t=_f.read_text();_n=re.sub(r'href="(/?(?:\.\./)*)style\.css"',lambda m:f'href="{m.group(1)}style.css?v={_v}"',_t)
    if _n!=_t:_f.write_text(_n)
print('Built',len(a),'entries into',D)
