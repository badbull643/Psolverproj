"""Host-side assertion of the *actual* Docker configuration before start."""
import json,sys
from pathlib import Path
d=json.loads(Path(sys.argv[1]).read_text())[0]
h=d['HostConfig'];c=d['Config'];m={x['Destination']:x for x in d['Mounts']}
def is_same(x,y):return Path(x).resolve()==Path(y).resolve()
assert h['NetworkMode']=='none',h['NetworkMode']
assert h['ReadonlyRootfs'] and not h['Privileged']
assert h['IpcMode']=='none'
assert h['PidMode'] not in ('host',)
assert h['CapDrop']==['ALL'] and not h.get('CapAdd')
assert any(x.startswith('no-new-privileges') for x in h['SecurityOpt'])
assert not any('unconfined' in x for x in h['SecurityOpt'])
assert h['PidsLimit']==64 and h['Memory']==1073741824 and h['MemorySwap']==1073741824
assert h['NanoCpus']==1000000000
assert c['User']==sys.argv[5] and c['User'].split(':')[0]!='0'
assert c['Image']==sys.argv[6]
assert set(m)=={'/source','/input','/out'}
for path,expected,w in (('/source',sys.argv[2],False),('/input',sys.argv[3],False),('/out',sys.argv[4],True)):
    assert m[path]['Type']=='bind' and m[path]['RW']==w and m[path]['Propagation']=='rprivate' and is_same(m[path]['Source'],expected),m[path]
assert not h.get('Devices') and not h.get('DeviceRequests') and not h.get('PortBindings')
assert not h.get('Binds') and not h.get('VolumesFrom')
assert c['Entrypoint']==['/usr/bin/env']
assert c['WorkingDir']=='/source'
print('Actual container configuration verified before execution.')
