#!/usr/bin/env python3
"""Restore the checked V162 regression and challenge fixture subset."""
import argparse, hashlib, json, pathlib, tarfile
HERE=pathlib.Path(__file__).resolve().parent
ROOT=HERE.parent
def main():
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('--verify-only',action='store_true')
    a.add_argument('--overwrite',action='store_true',help='replace locally modified fixture files')
    args=a.parse_args()
    manifest=json.loads((HERE/'regression_manifest.json').read_text())
    seen=set();restored=0
    with tarfile.open(HERE/'regression_data.tar.gz','r:gz') as t:
        for member in t:
            name=member.name;path=pathlib.PurePosixPath(name)
            if not member.isfile() or name not in manifest or name in seen or path.is_absolute() or '..' in path.parts or path.parts[0]!='runs':
                raise ValueError(f'Unexpected fixture member: {name}')
            seen.add(name);data=t.extractfile(member).read();record=manifest[name]
            if len(data)!=record['size'] or hashlib.sha256(data).hexdigest()!=record['sha256']:raise ValueError(f'Fixture hash mismatch: {name}')
            if args.verify_only:continue
            target=ROOT/path
            if not target.resolve().is_relative_to(ROOT):raise ValueError(f'Fixture path escapes root: {name}')
            if target.exists():
                if hashlib.sha256(target.read_bytes()).hexdigest()==record['sha256']:continue
                if not args.overwrite:raise FileExistsError(f'Local fixture differs: {name}. Use --overwrite only if intended.')
            target.parent.mkdir(parents=True,exist_ok=True)
            tmp=target.with_suffix(target.suffix+'.fixture_tmp')
            tmp.write_bytes(data);tmp.replace(target);restored+=1
    if seen!=set(manifest):raise ValueError('Missing fixtures')
    print(f'{len(seen)} fixture hashes verified; {restored} restored.')
if __name__=='__main__':main()
