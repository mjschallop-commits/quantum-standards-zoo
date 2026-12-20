"""What kind of page each link in the catalog goes to, so visitors know what they will find before they click.

An entry can name the kind of its main link in "url_kind", and of a source as a third item: [name, url, kind].
Otherwise the kind is worked out from the address below. Used by build.py and tools/validate.py."""
from urllib.parse import urlparse

# kind: (label shown beside a source, text of the main button)
KINDS = {
    'official':        ('Official document page', 'Open the official document page'),
    'official-pdf':    ('Official document (PDF)', 'Open the official document (PDF)'),
    'official-record': ('Official record', 'Open the official record'),
    'project':         ('Project page', 'Open the project page'),
    'workitem':        ('Work-item record', 'Open the work-item record'),
    'draft':           ('Draft tracker', 'Open the draft tracker'),
    'committee':       ('Committee page', 'Open the committee page'),
    'search':          ('Committee search', 'Open the committee search'),
    'approval':        ('Approval record', 'Open the approval record'),
    'withdrawal':      ('Withdrawal notice', 'Open the withdrawal notice'),
    'overview':        ('Official overview or list', 'Open the official overview'),
    'tracker':         ('Third-party tracker', 'Open the third-party tracker'),
    'paper':           ('Paper', 'Open the paper'),
    'repository':      ('Code repository', 'Open the code repository'),
    'reference':       ('Main reference', 'Open the main reference'),
    'web':             ('Web page', 'Open the web page'),
}


def guess(url, status='', role='source'):
    """Kind of page for a link, from its address. role is 'main', 'body' or 'source'."""
    if role == 'body':
        return 'committee'
    u = urlparse(url)
    h, p = u.netloc.lower(), (u.path + '?' + u.query).lower()
    pdf = p.split('?')[0].endswith('.pdf')
    if 'itu.int' in h:
        if 'workprog/wp_item' in p: return 'workitem'
        if 'landscape' in p: return 'search' if 'search_text=' in p and not p.endswith('search_text=') else 'overview'
        if '/rec/t-rec' in p or '/pub/' in p or 'epublications' in p: return 'official'
        if 'dms_pub' in p or pdf: return 'official-pdf'
        if '/md/' in p: return 'official-record'
        return 'committee'
    if 'ieee' in h:
        if '/sasb/sba/' in p or 'sasbmin' in p or 'nescom' in p:
            return 'withdrawal' if status == 'Withdrawn' else 'approval'
        if '/ieee/' in p and h == 'standards.ieee.org': return 'official' if status == 'Published' else 'project'
        if pdf: return 'official-record'
        return 'overview' if 'quantum' in p else 'web'
    if 'etsi.org' in h:
        if '/deliver/' in p or pdf: return 'official-pdf'
        if 'technical-groups' in p or '/committee' in p: return 'committee'
        if 'portal.etsi.org' in h or 'workprogram' in p or 'standards-search' in p: return 'workitem'
        return 'official'
    if 'rfc-editor.org' in h: return 'official'
    if 'datatracker.ietf.org' in h: return 'official' if status == 'Published' else 'draft'
    if 'iso.org' in h:
        if '/committee/' in p: return 'overview'
        return 'official' if status == 'Published' else 'project'
    if 'nist.gov' in h:
        if '/pubs/' in p: return 'official'
        return 'project' if '/projects/' in p else 'overview'
    if 'cencenelec.eu' in h: return 'committee'
    if 'genorma' in h: return 'tracker'
    if 'oasis-open.org' in h: return 'official' if 'docs.' in h else 'committee'
    if 'arxiv.org' in h or 'doi.org' in h: return 'paper'
    if 'github.com' in h: return 'repository'
    if h.endswith(('europa.eu', '.public.lu')) or 'gisc.or.kr' in h: return 'overview'
    if pdf: return 'official-record'
    return 'web'


def main_kind(e):
    if e.get('url_kind'): return e['url_kind']
    if e['track'] == 'de-facto': return 'reference'
    if e['url'] == e.get('body_url'): return 'committee'
    return guess(e['url'], e['status'], 'main')


def source_kind(e, s):
    return s[2] if len(s) > 2 else guess(s[1], e['status'])
