from pathlib import Path
from hashlib import sha256
from zipfile import ZipFile
from io import BytesIO
import sys,subprocess,shutil
if not __debug__:raise RuntimeError('Run without -O')
root=Path(__file__).resolve().parent
digest=lambda b:sha256(b).hexdigest()
def check(manifest,read):
    for line in manifest.decode().splitlines():
        h,name=line.split('  ',1)
        assert digest(read(name))==h,name
check((root/'SHA256SUMS.txt').read_bytes(),lambda f:(root/f).read_bytes())
history={76:'88063fc8af1a888e805772744aa3fbb1b00d58f87c7f952ccb07e2c2fb7ee87e',75:'be845b2bdd4cb9d310843d2669dd6de30ae156ea1bf68b5e7b63221e8e4c884c',74:'cb3194c8ebf13c1694534f6f06d3f05ff2f9e203465da08b1205a45226f9e462'}
data=(root/'Archive/Shape_of_a_Problem_V76_Master.zip').read_bytes()
for i,h in history.items():
    assert digest(data)==h
    with ZipFile(BytesIO(data)) as z:
        assert z.testzip() is None
        check(z.read('SHA256SUMS.txt'),z.read)
        if i==76:
            for k in z.namelist():
                if k.startswith('V76/') or k in ('RESEARCH_DIRECTION.md','RESEARCH_STRATEGY_GUIDE.md'):
                    assert z.read(k)==(root/k).read_bytes()
        if i>74:data=z.read(f'Archive/Shape_of_a_Problem_V{i-1}_Master.zip')
    print('Verified master',i,flush=True)
data=(root/'Archive/Shape_of_a_Problem_Tensor_Geometry_Study.zip').read_bytes()
assert digest(data)=='af02f2c324bee33736cf3631f73ca4e00f1d15a14ce95d68f1ded634d94e4f88'
with ZipFile(BytesIO(data)) as z:
    assert z.testzip() is None
    for k in z.namelist():assert z.read(k)==(root/'Tensor_Geometry'/k).read_bytes()
for file in ('inputs.json','extension.json','coefficients.json'):
    assert (root/'V76'/file).read_bytes()==(root/'Tensor_Geometry/data'/file).read_bytes()
print('Verified combined save and supplement',flush=True)
if '--replay' in sys.argv:
    for d in ('V76','Tensor_Geometry'):
        subprocess.run([sys.executable,'-B','replay.py'],cwd=root/d,check=True)
    if shutil.which('node'):subprocess.run(['node','test.js'],cwd=root/'Tensor_Geometry',check=True)
