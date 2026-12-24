"""Check the built site in dist/ before it is published. Run build.py first.
   python3 tools/check_site.py            checks the files; exit code 1 if anything is wrong
   python3 tools/check_site.py --links    also opens every outside link and lists dead ones (a warning, never a failure,
                                          because another organization's website must not stop a correction from being published)
   python3 tools/check_site.py --links --strict   same, but exit code 1 if any link is dead (404 or 410). Used by the weekly
                                          link check, which publishes nothing.
   Sites in BOT_BLOCKS refuse automated checks; those are listed as expected, so real problems stand out."""
import csv,json,os,re,sys,pathlib,html
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor
BOT_BLOCKS=('datatracker.ietf.org','www.iso.org','iso.org','doi.org','dx.doi.org','www.linkedin.com')  # refuse automated checks (403, or 999 and 202 at LinkedIn and DOI) even when the page exists
R=pathlib.Path(__file__).resolve().parent.parent;D=R/'dist';bad=[]
def ok(c,m):
    if not c:bad.append(m)
a=json.loads((D/'data/standards.json').read_text());ids={e['id'] for e in a}
for f in(D/'data').glob('*.json'):json.loads(f.read_text())
ok(not(D/'data/proposals.json').exists() and not(D/'data/watchlist.json').exists(),'working files are in the public site')
try:
    import jsonschema;jsonschema.validate(a,json.loads((D/'data/standards.schema.json').read_text()))
except ImportError:print('note: jsonschema is not installed, so the schema was not checked')
except jsonschema.ValidationError as e:bad.append('schema: '+e.message)
with open(D/'data/standards.csv',newline='') as fh:rows=list(csv.DictReader(fh))
ok([r['id'] for r in rows]==[e['id'] for e in a],'CSV and JSON list different entries')
locs=[x.text for x in ET.parse(D/'sitemap.xml').iter('{http://www.sitemaps.org/schemas/sitemap/0.9}loc')]
mods=list(ET.parse(D/'sitemap.xml').iter('{http://www.sitemaps.org/schemas/sitemap/0.9}lastmod'))
ok({u.rsplit('/',1)[1][:-5] for u in locs if '/s/' in u}==ids,'sitemap and entries do not match');ok(len(locs)==len(mods)==len(a)+4+len(list((D/'c').glob('*.html')))+len(list((D/'v').glob('*.html'))),'sitemap count is wrong')
ok({p.stem for p in(D/'s').glob('*.html')}==ids,'entry pages and entries do not match')
ok({p.stem for p in(D/'v').glob('*.html')}=={v['id'] for v in json.loads((D/'data/views.json').read_text())},'role pages and views.json do not match')
home=(D/'index.html').read_text();ok(home.count('<div class="row"><a href="s/')==len(a)+1,'home page list is incomplete')  # +1 is the script's template
out={u for e in a for u in[e['url'],e.get('body_url')]+[s[1] for s in e['sources']+e.get('related',[])+[r[::2] for r in e.get('relations',[])]] if u}
for p in[D/'index.html',D/'about.html',D/'faq.html',*sorted((D/'c').glob('*.html')),*sorted((D/'v').glob('*.html')),*sorted((D/'s').glob('*.html'))]:
    t=p.read_text();n=p.relative_to(D);j=re.findall(r'<script type="application/ld\+json">(.*?)</script>',t,re.S)
    ok(not re.search(r'(?:href|action)="[^":]*index\.html',t),f'{n}: links to index.html; link to the home page as ./ or ../ so search engines see one address')
    ok(len(j)==(0 if p.name=='about.html' else 1),f'{n}: structured data missing')
    for x in j:
        try:ok(all('@type' in y for y in(lambda z:z if isinstance(z,list) else[z])(json.loads(x))),f'{n}: structured data has no type')
        except ValueError:bad.append(f'{n}: structured data does not parse')
    ok(not re.search(r'<!--[A-Z]+-->',t),f'{n}: a placeholder was not filled')
    ok(not re.search(r'[\w.]+@berkeley\.edu',t),f'{n}: the email address is in plain text')
    for u in re.findall(r'(?:href|src)="([^"]+)"',re.sub(r'<script>.*?</script>','',t,flags=re.S)):
        u=html.unescape(u)
        if u.startswith('http'):
            if 'quantumstandardszoo.org' not in u:out.add(u)
        elif not u.startswith(('#','mailto:')):ok((p.parent/re.split('[#?]',u)[0]).exists(),f'{n}: broken link {u}')
print('\n'.join(bad) or f'OK: {len(a)} entries, {len(locs)} sitemap addresses, {len(out)} outside links');
dead=[]
if '--links' in sys.argv and not bad:
    import urllib.request,urllib.error
    def get(u):
        r=urllib.request.Request(u.split('#')[0],headers={'User-Agent':'Mozilla/5.0 (compatible; QuantumStandardsZoo link check; +https://quantumstandardszoo.org)'})
        for i in(0,1):
            try:
                with urllib.request.urlopen(r,timeout=25) as x:return u,x.status
            except urllib.error.HTTPError as e:return u,e.code
            except Exception as e:err=type(e).__name__
        return u,err
    with ThreadPoolExecutor(8) as ex:res=list(ex.map(get,sorted(out)))
    from urllib.parse import urlparse
    dead=[x for x in res if x[1] in(404,410)]
    blocked=[x for x in res if x[1] in(403,202,999) and urlparse(x[0]).netloc in BOT_BLOCKS]
    odd=[x for x in res if x[1]!=200 and x not in dead and x not in blocked]
    L=[f'Outside links: {len(res)} checked, {len(dead)} dead, {len(odd)} could not be confirmed, {len(blocked)} blocked automated checks as expected (IETF Datatracker, ISO, DOI, LinkedIn).']+[f'- DEAD {c}: {u}' for u,c in dead]+[f'- not confirmed ({c}): {u}' for u,c in odd]
    print('\n'.join(L))
    for u,c in dead:print(f'::warning::Dead link ({c}): {u}')
    for u,c in odd:print(f'::notice::Link not confirmed ({c}): {u}')
    if os.environ.get('GITHUB_STEP_SUMMARY'):open(os.environ['GITHUB_STEP_SUMMARY'],'a').write('\n'.join(L)+'\n')
sys.exit(bool(bad) or ('--strict' in sys.argv and '--links' in sys.argv and bool(dead)))
