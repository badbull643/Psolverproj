"""Make a standalone source archive using the pinned runtime file list."""
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
import sys

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent


def bundle(target):
    files = (HERE/'runtime.txt').read_text().splitlines()
    files += ['START_HERE.md','CP103/runtime.txt','CP103/bundle.py','CP103/test_full.py',
              'CP103/requirements.txt','CP103/checkpoint.json']
    files += [str(x.relative_to(ROOT)) for x in HERE.glob('*_*.json')]
    with ZipFile(target,'w') as z:
        for name in sorted(set(files)):
            z.writestr(ZipInfo('PSolver/'+name), (ROOT/name).read_bytes(),
                       compress_type=ZIP_DEFLATED,compresslevel=9)


if __name__=='__main__':
    bundle(sys.argv[1] if len(sys.argv)>1 else 'PSolver.zip')
