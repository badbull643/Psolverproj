"""Replay saved V118 discovery queries and transported return certificates."""
import json,sys
from psolve import synthesis as Y, reasoning as R, obligations as O
from psolve.evaluate import witness_term

def verify_direct(direct):
    discovered=reused=0
    templates={}
    for row in direct.get('symbolic_obligations',[]):
        if row.get('certificate') is None: continue
        cert=O.BoundCertificate.from_data(row['certificate'])
        assert cert.verify()
        if row['status']=='proved_bound' and 'query' in row:
            q=R.decode(row['query'])
            result=witness_term(q,{})
            assert result['value'] and result['witness'][0]==R.decode(row['path'])
            discovered+=1
            if 'template_id' in row: templates[row['template_id']]=Y.ProgramTemplate.from_data(row['template'])
        elif row['status']=='reused_program':
            template=Y.ProgramTemplate.from_data(row['template']) if 'template' in row else templates[row['template_id']]
            c=template.instantiate(Y.Goal(cert.program.obligation),dict(cert.environment))
            assert c and c.limit==cert.limit and c.verify()
            reused+=1
    return discovered,reused

if __name__=='__main__':
    r=json.load(open(sys.argv[1]))
    if isinstance(r,list):
        a,b=map(sum,zip(*(verify_direct(row['direct']) for row in r)))
    else:
        a,b=verify_direct(r['stages']['direct'])
    assert a>0
    print(f'{a} synthesis queries rerun; {b} transported certificates replayed')
