"""Build the git repository from plan.json, tree.json and the content store blobs/.

One commit per save point, dated with the save point's own timestamps, tagged with its label.
Every member of every nested zip is recorded in tools/original_manifest.tsv.gz with what happened to it.
"""
import json, os, re, sys, gzip, subprocess, shutil

REPO = sys.argv[1]
T = json.load(open('tree.json')); N = T['nodes']
P = json.load(open('plan.json')); role, label, pkg_home = P['role'], P['label'], P['pkg_home']
GZ_OVER = 5_000_000
DOCS = {'RESEARCH_STRATEGY_GUIDE.md', 'RESEARCH_DIRECTION.md', 'MASTER_HANDOVER.md', 'NEW_CHAT_HANDOVER.md', 'START_HERE.md'}
AUTHOR = ('Shape of a Problem archive', 'archive@shape-of-a-problem.invalid')

present = {}      # sha -> repo path (cumulative tree; nothing is ever deleted)
manifest = []     # rows: node, member path, sha, size, mtime, action, repo path

def git(*a, env=None):
    return subprocess.run(['git', *a], cwd=REPO, check=True, capture_output=True, text=True, env=env).stdout

def write(sha, size, rel):
    """Write a blob at rel (gzipped if large). Returns the repo path actually used."""
    if size > GZ_OVER: rel = rel + '.gz'
    dst = os.path.join(REPO, rel)
    if os.path.exists(dst):
        raise SystemExit(f'collision: {rel}')
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    data = open(os.path.join('blobs', sha), 'rb').read()
    if size > GZ_OVER:
        with open(dst, 'wb') as f: f.write(gzip.compress(data, compresslevel=9, mtime=0))
    else:
        open(dst, 'wb').write(data)
    present.setdefault(sha, rel); return rel

def place(node, base, keep_all, strip=None, route=None):
    """Place a node's members under base. keep_all: write even if the content is already in the tree.
    strip: path prefix that is content (kept complete); route(path)->repo path or None for custom routing."""
    nm = N[node]['name']
    for m in N[node]['members']:
        p = m['path']
        if 'zip' in m:
            ch = m['zip']
            if role[ch] == 'PKG' and pkg_home[ch] == [node, p]:
                sub = (route(p) if route else None) or os.path.join(base, p[:-4])
                manifest.append((nm, p, m['sha'], m['size'], m['mtime'], 'unpacked', sub))
                place(ch, sub, True)
            else:
                tgt = label[ch] if role[ch] != 'PKG' else 'package unpacked at ' + present_pkg.get(ch, '?')
                manifest.append((nm, p, m['sha'], m['size'], m['mtime'], 'zip-replaced', 'versions/' + tgt if role[ch] != 'PKG' else tgt))
            if role[ch] == 'PKG' and pkg_home[ch] == [node, p]: present_pkg[ch] = sub
            continue
        rel = None
        if route: rel = route(p)
        if rel is None:
            if strip and p.startswith(strip): rel, keep = os.path.join(base, p[len(strip):]), True
            elif strip: rel, keep = os.path.join(base, 'handover', p), False
            else: rel, keep = os.path.join(base, p), keep_all
        else: keep = True
        if not keep and m['sha'] in present:
            manifest.append((nm, p, m['sha'], m['size'], m['mtime'], 'duplicate', present[m['sha']])); continue
        got = write(m['sha'], m['size'], rel)
        manifest.append((nm, p, m['sha'], m['size'], m['mtime'], 'gzipped' if got.endswith('.gz') and not p.endswith('.gz') else 'file', got))

present_pkg = {}

OVERRIDE = {'N01_quantitative_interface_research': 'Quantitative interface consequence calculus: theoretical branch after N223, with the N100–N223 sources',
            'V077': 'Symmetry witnesses: obstructions and mismatches (exploratory)',
            'V103_handover': 'Hand-over for a new chat, after V103 and the BMO1 2026/27 olympiad test'}

def title_for(lbl):
    if lbl in OVERRIDE: return OVERRIDE[lbl]
    d = os.path.join(REPO, 'versions', lbl)
    m = re.match(r'V0*(\d+[ab]?)', lbl); n = m.group(1) if m else None
    own = rf'V{n}_' if n else None
    pats = ([rf'^V{n}_RESEARCH_REPORT\.md$', rf'^V{n}_REPORT\.md$', rf'^V{n}/V{n}_RESEARCH_REPORT\.md$'] if n else []) + \
           [r'^RESEARCH_REPORT\.md$', (rf'^V{n}_[A-Z_]*RESULTS\.md$' if n else r'^$'), r'^[A-Z0-9_]*REPORT[A-Z0-9_]*\.md$',
            r'^(Tensor_Geometry_Review|WHY_ORBITS_NOTE|OPERATIONS_MAP|ATTEMPTS_FROZEN|MASTER_HANDOVER|INDEX|README|FACILITATOR)\.md$']
    files = sorted(f for f in os.listdir(d) if os.path.isfile(os.path.join(d, f)))
    for pat in pats:
        for f in files:
            other = re.match(r'V(\d+[ab]?)_', f)
            if other and n and other.group(1) != n: continue      # inherited copy of an earlier version's report
            if re.search(pat, f):
                for line in open(os.path.join(d, f), encoding='utf-8', errors='replace'):
                    if line.startswith('#'):
                        t = line.lstrip('#').strip()
                        t = re.sub(r'^(The )?Shape of a Problem\s*[·:—|-]*\s*', '', t)
                        t = re.sub(r'^(Qwen )?V\d+[ab]?( report)?\s*[·:—|-]\s*', '', t).strip()
                        if t and not re.fullmatch(r'V\d+[ab]?( report)?|Shape of a Problem', t): return t[:100]
    return ''

def commit(lbl, when, msg_body):
    git('add', '-A')
    env = dict(os.environ, GIT_AUTHOR_NAME=AUTHOR[0], GIT_AUTHOR_EMAIL=AUTHOR[1], GIT_COMMITTER_NAME=AUTHOR[0],
               GIT_COMMITTER_EMAIL=AUTHOR[1], GIT_AUTHOR_DATE=when + ' +0000', GIT_COMMITTER_DATE=when + ' +0000')
    t = title_for(lbl)
    subprocess.run(['git', 'commit', '-q', '--allow-empty', '-m', f'{lbl}: {t}' if t else lbl, '-m', msg_body],
                   cwd=REPO, check=True, env=env)
    git('tag', lbl)
    return t

if os.path.exists(REPO): shutil.rmtree(REPO)
os.makedirs(REPO); git('init', '-q', '-b', 'main'); git('config', 'core.autocrlf', 'false')
open(os.path.join(REPO, '.gitattributes'), 'w').write('# Keep every file byte-identical to the archived originals: no line-ending conversion.\n* -text\n*.gz binary\n')
titles = []
for g in P['order']:
    lbl = g['label']; base = os.path.join('versions', lbl)
    for k in g['nodes']:
        r, nm = role[k], N[k]['name']
        if r == 'SP': place(k, base, True)
        elif r == 'W': place(k, os.path.join(base, 'handover'), False)
        elif r == 'WOWN': place(k, base, False)
        elif r == 'SPM':
            tops = sorted({m['path'].split('/')[0] for m in N[k]['members'] if '/' in m['path'] and m['path'].split('/')[0] != 'Archive'})
            assert len(tops) == 1, (nm, tops)
            place(k, base, True, strip=tops[0] + '/')
        elif r == 'FINAL':
            def route(p):
                for a, b in (('Code/Unified_engine_V94_V95/', 'engines/unified_engine_V94_V95/'), ('Code/Law_engine_V103/', 'engines/law_engine_V103/'),
                             ('Code/Olympiad_engine/', 'engines/olympiad_engine/'), ('Olympiad_Test/', 'olympiad/BMO1_2026_27/')):
                    if p.startswith(a): return b + p[len(a):]
                if p == 'RESEARCH_STRATEGY_GUIDE.md': return p          # the guide asks to stay at the root
                if p in DOCS: return 'docs/' + p
                return None
            place(k, base, True, route=route)
    body = 'Save point(s): ' + ', '.join(N[k]['name'] + '.zip' for k in g['nodes']) + \
           '\nRebuilt from the nested archive chain in Shape_of_a_Problem_NewChat_Master.zip; dated with the save point\'s own file times.'
    t = commit(lbl, g['time'], body)
    titles.append((lbl, g['time'], t))
    print(lbl, '|', t)

json.dump(titles, open('titles.json', 'w'), indent=0)
with gzip.open('original_manifest.tsv.gz', 'wt', encoding='utf-8', compresslevel=9) as f:
    f.write('zip\tmember_path\tsha256\tsize\tmtime\taction\trepo_path\n')
    for row in manifest: f.write('\t'.join(map(str, row)) + '\n')
print(len(manifest), 'manifest rows;', len(present), 'distinct contents in tree')
