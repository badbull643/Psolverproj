"""Write every non-zip member of every nested zip to blobs/<sha256> (content-addressed)."""
import zipfile, io, hashlib, os, sys
src, out = sys.argv[1], sys.argv[2]; os.makedirs(out, exist_ok=True); seen = set()
def walk(data):
    k = hashlib.sha256(data).hexdigest()
    if k in seen: return
    seen.add(k); z = zipfile.ZipFile(io.BytesIO(data))
    for info in z.infolist():
        if info.is_dir(): continue
        b = z.read(info)
        if info.filename.lower().endswith('.zip'):
            try: walk(b); continue
            except zipfile.BadZipFile: pass
        p = os.path.join(out, hashlib.sha256(b).hexdigest())
        if not os.path.exists(p): open(p, 'wb').write(b)
walk(open(src, 'rb').read()); print(len(os.listdir(out)), 'blobs')
