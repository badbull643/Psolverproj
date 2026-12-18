"""Check the stored records and replay the longer CP88 workspace."""
from run import *
import subprocess

def main():
    def check(script,name):
        assert subprocess.check_output([sys.executable,HERE/script])==(HERE/name).read_bytes()
    check('score.py','scores.json')
    check('boundary.py','boundary.json')
    check('audit.py','audit.txt')
    p=json.loads((HERE/'probe.json').read_text())
    assert len(p['extended'])==19 and sum(e['answer'] is not None for e in p['extended'])==18
    assert sum(e['answer'] is not None and sum(e['extra'])==164 for e in p['extended'])==18
    assert [r['errors'] for r in p['panels']]==[0,1176,1176]
    assert [e['errors'] for e in json.loads((HERE/'repair.json').read_text())]==[1176,1175]*2
    for path in (HERE,HERE/'longer'):
        raw=(path/'state.json').read_bytes()
        report=json.loads((path/'original_shared-both.json').read_text())
        assert hashlib.sha256(raw).hexdigest()==report['sha256']
        if path!=HERE:
            w=Workspace.restore(json.loads(raw))
            assert not w.queue
        tests=[e for e in report['events'] if 'predicted' in e]
        assert all(e['held']==e['predicted'] for e in tests)
        assert sum(len(e['held']) for e in tests)==(122 if path==HERE else 245)
    print('Verified scores, boundary witness, external evaluations, state digests and longer replay.')

if __name__=='__main__':main()
