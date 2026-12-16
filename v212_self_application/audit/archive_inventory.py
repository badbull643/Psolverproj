"""Read-only Git and archive census. Never imports historical source or runs archive code.

Stores searchable symbol/heading and blob/path indexes; verifies full archive
hashes against available recorded checksums and inventories their *contents*.
The census is NOT independent semantic review of each function.
"""
import ast, collections, hashlib, io, json, lzma, pathlib, re, subprocess, tarfile, zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'v212_self_application'/'audit'
def git(*args):
    return subprocess.check_output(['git','-C',str(ROOT),*args])
def sha(data):return hashlib.sha256(data).hexdigest()
def dump(name,data):
    (OUT/name).write_text(json.dumps(data,separators=(',',':'),sort_keys=True)+'\n')
def source(data):
    try: t=ast.parse(data)
    except (SyntaxError,ValueError) as e:return {'parse_error':str(e)[:90]}
    classes=[];functions=[];imports=[]
    for n in ast.walk(t):
        if isinstance(n,ast.ClassDef):
            classes.append([n.name,n.lineno,[m.name for m in n.body if isinstance(m,(ast.FunctionDef,ast.AsyncFunctionDef))]])
        elif isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)):
            functions.append([n.name,n.lineno,n.end_lineno])
        elif isinstance(n,ast.Import):imports.extend(x.name for x in n.names)
        elif isinstance(n,ast.ImportFrom):imports.append('.'*n.level+(n.module or '')+':'+','.join(x.name for x in n.names))
    return dict(classes=classes,functions=functions,imports=sorted(set(imports)))
def headings(data):
    return [l[:200].strip() for l in data.decode('utf8','replace').splitlines() if re.match(r'^#{1,5}\s+',l)][:80]
refs=[l.split(' ',1) for l in git('for-each-ref','--format=%(objectname) %(refname)').decode().splitlines()]
commits=git('rev-list','--all').decode().splitlines()
trees=collections.defaultdict(list)
for row in git('log','--all','--format=%H %T').decode().splitlines():
    commit,tree=row.split();trees[tree].append(commit)
paths=collections.defaultdict(set)
for tree in trees:
    for row in git('ls-tree','-r','-z',tree).split(b'\0'):
        if not row:continue
        meta,p=row.split(b'\t',1);mode,kind,oid=meta.decode().split()
        if kind=='blob':paths[oid].add(p.decode('utf8','replace'))
print('Git commits',len(commits),'trees',len(trees),'unique blobs',len(paths),'path/blob pairs',sum(map(len,paths.values())),flush=True)
dump('git_history_index.json',{'refs':refs,'trees':trees,'paths':{k:sorted(v) for k,v in paths.items()}})
batch=subprocess.Popen(['git','-C',str(ROOT),'cat-file','--batch'],stdin=subprocess.PIPE,stdout=subprocess.PIPE)
symbols={};docs={}
for oid,ps in paths.items():
    if not any(p.endswith(('.py','.md','.rst')) for p in ps):continue
    batch.stdin.write((oid+'\n').encode());batch.stdin.flush()
    h=batch.stdout.readline().decode().split();n=int(h[2]);b=batch.stdout.read(n);batch.stdout.read(1)
    if any(p.endswith('.py') for p in ps):symbols[sha(b)]={'git_blob':oid,'paths':sorted(ps),**source(b)}
    else:docs[oid]={'paths':sorted(ps),'headings':headings(b)}
batch.stdin.close();batch.wait()
dump('historical_symbols.json',symbols);dump('historical_headings.json',docs)
print('Python unique source blobs',len(symbols),'documentation blobs',len(docs),flush=True)
# All archives present and tracked at this checkout, excluding new primary
# evidence and raw sealed answers. Includes split archive indexes.
tracked={p.decode('utf8','replace') for p in git('ls-files','-z').split(b'\0') if p}
entries={};archive_docs={}
def read_tar(name,data,expected=None,part_checks=None):
    rec={'sha256':sha(data),'bytes':len(data),'outer_digest_expected':expected,
         'outer_digest_match':None if expected is None else sha(data)==expected,
         'parts':part_checks or [],'files':0,'source':[],'manifest_checks':[]}
    entries[name]=rec
    if expected is not None and not rec['outer_digest_match']:return
    if any(not r['match'] for r in rec['parts']):return
    try:
        fs={};man=[]
        with tarfile.open(fileobj=io.BytesIO(data),mode='r:*') as t:
            for m in t:
                if not m.isfile():continue
                f=t.extractfile(m);b=f.read();p=m.name
                if p in fs:rec.setdefault('duplicate_paths',[]).append(p)
                fs[p]=sha(b)
                if p.endswith('.py'):
                    d=symbols.setdefault(fs[p],{'paths':[],**source(b)})
                    d.setdefault('archive_paths',[]).append(name+':'+p);rec['source'].append([p,fs[p]])
                if p.endswith(('.md','.rst')):
                    d=archive_docs.setdefault(fs[p],{'headings':headings(b),'paths':[]})
                    d['paths'].append(name+':'+p)
                if p.rsplit('/',1)[-1] in ('MANIFEST.sha256','SHA256SUMS.txt','MANIFEST.SHA256'):
                    man.append((p,b.decode('utf8','replace')))
        rec['files']=len(fs)
        for p,raw in man:
            parent=str(pathlib.PurePosixPath(p).parent);good=bad=missing=0
            for line in raw.splitlines():
                mt=re.match(r'^([0-9a-fA-F]{64})\s+\*?(.+)$',line)
                if not mt:continue
                q=mt[2];q1=str(pathlib.PurePosixPath(parent)/q).removeprefix('./')
                candidate=next((fs[k] for k in (q,q1,'./'+q1,'./'+q) if k in fs),None)
                if candidate is None:missing+=1
                elif candidate==mt[1].lower():good+=1
                else:bad+=1
            rec['manifest_checks'].append({'path':p,'match':good,'mismatch':bad,'unresolved_path':missing})
    except (tarfile.TarError,EOFError,OSError) as e:rec['error']=str(e)[:200]
    print('Archive',name,'files',rec['files'],'source',len(rec['source']),'digest',rec['outer_digest_match'],flush=True)
consumed=set()
for p in sorted(ROOT.glob('v*_complete.sha256')):
    exp,name=p.read_text().split()[:2]; full=ROOT/name
    if full.is_file():parts=[full]
    else:parts=sorted(ROOT.glob(name+'.part*'))
    if not parts:entries[name]={'missing_parts':True};continue
    vals=[x.read_bytes() for x in parts];consumed.update(str(x.relative_to(ROOT)) for x in parts)
    side=ROOT/(name.split('_complete')[0]+'_parts.sha256')
    expected_parts={}
    if side.is_file():
        for l in side.read_text().splitlines():
            k,f=l.split()[:2];expected_parts[Path(f).name]=k
    checks=[dict(path=x.name,expected=expected_parts[x.name],match=sha(b)==expected_parts[x.name]) for x,b in zip(parts,vals) if x.name in expected_parts]
    read_tar(name,b''.join(vals),exp,checks)
for f in sorted(ROOT.glob('v*_development/archive_index.json')):
    d=json.loads(f.read_text());parts=d.get('parts',[]); data=[]; checks=[];missing=[]
    for r in parts:
        p=f.parent/r['path'];s=str(p.relative_to(ROOT));consumed.add(s)
        if not p.is_file():missing.append(s);continue
        b=p.read_bytes();data.append(b);checks.append(dict(path=r['path'],expected=r['sha256'],match=sha(b)==r['sha256']))
    a=d.get('archive','archive')
    archive_name=a.get('path','archive') if isinstance(a,dict) else a
    expected=a.get('sha256') if isinstance(a,dict) else d.get('sha256')
    name=str(f.parent.relative_to(ROOT))+'/'+archive_name
    if missing:entries[name]={'missing_parts':missing};continue
    if data:read_tar(name,b''.join(data),expected,checks)
for p in sorted(tracked-consumed):
    if p.startswith(('v211_full_structure/','v212_self_application/')):continue
    if not p.endswith(('.tar.gz','.tgz','.tar.xz','.tar','.zip')):continue
    f=ROOT/p
    if not f.is_file():entries[p]={'missing_file':True};continue
    b=f.read_bytes()
    if p.endswith('.zip'):
        try:
            with zipfile.ZipFile(io.BytesIO(b)) as z:
                rows=[]
                for i in z.infolist():
                    if not i.is_dir() and i.filename.endswith('.py'):
                        s=z.read(i);k=sha(s);d=symbols.setdefault(k,{'paths':[],**source(s)})
                        d.setdefault('archive_paths',[]).append(p+':'+i.filename);rows.append([i.filename,k])
                entries[p]={'sha256':sha(b),'files':len(z.infolist()),'source':rows,'outer_digest_match':None,'note':'no expected digest located by census'}
        except zipfile.BadZipFile as e:entries[p]={'error':str(e)}
    else:
        read_tar(p,b)
dump('archive_contents_index.json',entries)
dump('archive_document_index.json',archive_docs)
dump('historical_symbols.json',symbols)
summary=dict(commits=len(commits),trees=len(trees),refs=len(refs),git_blob_count=len(paths),
             path_blob_pairs=sum(map(len,paths.values())),unique_python_with_archives=len(symbols),docs=len(docs),unique_archived_documents=len(archive_docs),archives=len(entries),
             expected_archive_hashes=sum(x.get('outer_digest_expected') is not None for x in entries.values()),
             matched_expected_hashes=sum(x.get('outer_digest_match') is True for x in entries.values()),
             archive_file_entries=sum(x.get('files',0) for x in entries.values()),
             archived_source_entries=sum(len(x.get('source',[])) for x in entries.values()),
             manifests_checked=sum(len(x.get('manifest_checks',[])) for x in entries.values()),
             manifests_good=sum(m['match'] for x in entries.values() for m in x.get('manifest_checks',[])),
             manifests_bad=sum(m['mismatch'] for x in entries.values() for m in x.get('manifest_checks',[])),
             manifests_unresolved=sum(m['unresolved_path'] for x in entries.values() for m in x.get('manifest_checks',[])),
             issues={k:{a:v for a,v in x.items() if a in ('error','missing_parts','missing_file','outer_digest_match','duplicate_paths')} for k,x in entries.items() if x.get('error') or x.get('missing_parts') or x.get('missing_file') or x.get('outer_digest_match') is False or x.get('duplicate_paths')})
dump('inventory_summary.json',summary)
print(json.dumps(summary,indent=2),flush=True)
