"""Build the public site into dist/. Python 3.9+, no packages needed.
   python3 build.py [https://your-domain] [--no-form]
   --no-form: for hosts that cannot receive the contact form; shows a notice in its place."""
import json,shutil,subprocess,sys,pathlib,csv
from html import escape as E
R=pathlib.Path(__file__).resolve().parent;D=R/'dist';args=[x for x in sys.argv[1:] if x!='--no-form'];base=(args[0] if args else '').rstrip('/')
subprocess.run([sys.executable,R/'tools/validate.py'],check=True)
shutil.rmtree(D,ignore_errors=True);(D/'s').mkdir(parents=True)
shutil.copytree(R/'data',D/'data',ignore=shutil.ignore_patterns('proposals.json','watchlist.json'));shutil.copy(R/'src/index.html',D);shutil.copy(R/'src/style.css',D)
if '--no-form' in sys.argv:
    h=(D/'index.html').read_text();n=h.replace('<form id="fb"','<p><strong>The submission form is not open yet.</strong> It will be available here soon.</p><form style="display:none" id="fb"',1)
    if n==h:sys.exit('contact form not found in index.html')
    (D/'index.html').write_text(n)
a=json.loads((R/'data/standards.json').read_text());c=json.loads((R/'data/categories.json').read_text())
N={x[0]:x[1] for t in c.values() for g in t for x in g[1]}
for e in a:
    f=e['track']=='de-facto';ttl=e['designation']+('' if e['title']==e['designation'] else ': '+e['title'])
    cls='p' if e['status'] in('Published','Established') else 'd' if e['status'] in('In development','Widely used') else 'w' if e['status']=='Withdrawn' else 'u'
    src=([] if f else[[f"{e['org']} {e['committee']}",e['body_url']]])+e['sources']
    dl=[('Steward' if f else 'Body',e['org']),('Committee',e['committee']),('Type',e['type']),('Date',e['date']),('Category',N[e['category']]),('Checked',e['checked'])]
    (D/'s'/(e['id']+'.html')).write_text(f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>{E(e['designation'])} | Quantum Standards Zoo</title><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="description" content="{E(e['description'])}">{f'<link rel="canonical" href="{base}/s/{e["id"]}.html">' if base else ''}<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600&amp;family=Space+Grotesk:wght@600&amp;display=swap"><link rel="stylesheet" href="../style.css"></head><body>
<header class="band"><div class="in"><a class="name" href="../index.html">Quantum Standards Zoo</a><nav><a href="../index.html#browse">Browse</a><a href="../index.html#method">Method</a><a href="../index.html#contact">Contact</a></nav></div></header>
<main class="band"><div class="in"><article class="entry"><a href="../index.html#c-{e['category']}">{E(N[e['category']])}</a><h1>{E(e['designation'])}</h1>{'' if e['title']==e['designation'] else f'<p class="sub">{E(e["title"])}</p>'}<span class="st {cls}">{E(e['status'])}</span><h2>What it covers</h2><p>{E(e['description'])}</p>{f"<h2>Why it is listed as de facto</h2><p>{E(e['basis'])}</p>" if f else ''}{f"<h2>Note</h2><p>{E(e['note'])}</p>" if e.get('note') else ''}<a class="go" href="{E(e['url'])}">Open the main reference</a><dl>{''.join(f'<dt>{k}</dt><dd>{E(v)}</dd>' for k,v in dl if v)}</dl><h2>Sources</h2><ul>{''.join(f'<li><a href="{E(u)}">{E(n)}</a></li>' for n,u in src)}</ul></article></div></main>
<footer class="band"><div class="in">Independent catalog, not affiliated with any standards body. Official documents prevail.<p class="foot"><a href="../index.html#contact">Contact: send a correction or suggest a standard</a><span>Copyright (C) 2026 Michael J. Schallop</span></p></div></footer></body></html>''')
with open(D/'data/standards.csv','w',newline='') as fh:
    w=csv.writer(fh);k=['designation','title','track','org','committee','type','status','date','category','description','url','checked','id'];w.writerow(k);w.writerows([e.get(x,'') for x in k] for e in a)
if base:
    (D/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join(f'<url><loc>{base}/{p}</loc></url>' for p in['']+[f"s/{e['id']}.html" for e in a])+'</urlset>')
    (D/'robots.txt').write_text(f'User-agent: *\nAllow: /\nSitemap: {base}/sitemap.xml\n')
(D/'404.html').write_text('<!DOCTYPE html><meta charset="utf-8"><title>Page not found</title><link rel="stylesheet" href="/style.css"><main class="band"><h1>Page not found</h1><p><a href="/">Browse the Quantum Standards Zoo</a></p></main>')
print('Built',len(a),'entries into',D)
