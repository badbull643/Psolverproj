"""External engineering isolation diagnostic. Not part of the strict worker."""
import errno,json,os,socket,sys
from pathlib import Path
checks={}
def check(name,ok):
    checks[name]=bool(ok)
def not_open(path,mode):
    try:
        with open(path,mode):pass
    except OSError:return True
    return False
status=dict(line.split(':',1) for line in Path('/proc/self/status').read_text().splitlines() if ':' in line)
check('unprivileged_uid',os.getuid()!=0)
check('zero_effective_caps',int(status['CapEff'].strip(),16)==0)
check('no_new_privileges',status['NoNewPrivs'].strip()=='1')
check('seccomp_filter',status['Seccomp'].strip()=='2')
check('source_readable',Path('/source/psolve/worker.py').is_file())
check('source_write_refused',not_open('/source/psolve/worker.py','r+'))
check('input_write_refused',not_open('/input/probe.py','r+'))
check('host_reference_not_readable',not_open(sys.argv[1],'rb'))
check('host_git_not_readable',not_open(sys.argv[2],'rb'))
check('docker_socket_absent',not Path('/var/run/docker.sock').exists())
check('root_filesystem_write_refused',not_open('/tmp/v211_probe_write','w'))
check('environment_minimized',set(os.environ)=={'PATH','LANG','PYTHONPATH','PYTHONHASHSEED','PYTHONDONTWRITEBYTECODE'})
try:
    with socket.create_connection(('192.0.2.1',443),timeout=1):
        unreachable=False
except OSError as e:
    unreachable=e.errno in (errno.ENETUNREACH,errno.EHOSTUNREACH,errno.EACCES,errno.EPERM)
check('external_network_unreachable',unreachable)
routes=Path('/proc/net/route').read_text().splitlines()[1:]
check('no_external_route',not routes)
out=Path('/out/probe-write.txt')
out.write_text('engineering output test\n')
check('dedicated_output_writable',out.read_text()=='engineering output test\n')
Path('/out/probe.json').write_text(json.dumps(checks,indent=2,sort_keys=True)+'\n')
print(json.dumps(checks,sort_keys=True))
if not all(checks.values()):raise SystemExit(1)
