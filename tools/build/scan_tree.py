"""Walk the uploaded save point recursively (zips inside zips) and record every zip node:
its name, parent, path inside parent, and members (path, sha256, size, mtime). Output: tree.json."""
import zipfile, io, hashlib, json, sys, os
src = sys.argv[1]; out = sys.argv[2]
nodes = {}   # key: sha256 of zip bytes
order = []
def walk(data, name, parent, inner_path):
    k = hashlib.sha256(data).hexdigest()
    first = k not in nodes
    if first:
        nodes[k] = dict(sha=k, name=name, parents=[], members=[], children=[])
        order.append(k)
    nodes[k]['parents'].append([parent, inner_path])
    if not first: return k
    z = zipfile.ZipFile(io.BytesIO(data))
    for info in z.infolist():
        if info.is_dir(): continue
        b = z.read(info)
        m = dict(path=info.filename, sha=hashlib.sha256(b).hexdigest(), size=len(b),
                 mtime='%04d-%02d-%02dT%02d:%02d:%02d' % info.date_time)
        if info.filename.lower().endswith('.zip'):
            try:
                ck = walk(b, os.path.basename(info.filename)[:-4], k, info.filename)
                m['zip'] = ck; nodes[k]['children'].append(ck)
            except zipfile.BadZipFile: m['badzip'] = True
        nodes[k]['members'].append(m)
    return k
root = walk(open(src, 'rb').read(), 'NewChat_Master', None, None)
json.dump(dict(root=root, order=order, nodes=nodes), open(out, 'w'))
print(len(nodes), 'zip nodes;', sum(len(n['members']) for n in nodes.values()), 'members')
