"""External label comparison. Never give this module or references to PSolver.

Only use after freezing and replaying the campaign. Truth labels are
independent human reference judgements, not solver algorithms. Correct
one-sided certificates and unresolved controls are reported separately.
"""
import argparse,secrets
from pathlib import Path
import candidate_readiness as CR,discovery_campaign as DC

SCHEMA='psolver-discovery-references-1'
def descriptors(cold,curr):
    return [dict(case='cold-%02d'%(i+1),role='cold',claim_sha256=CR.sha(CR.canonical(m))) for i,m in enumerate(cold)]+[
            dict(case='curriculum-%02d'%(i+1),role=row['role'],claim_sha256=CR.sha(CR.canonical(row['mission']))) for i,row in enumerate(curr['tasks'])]

def template(private_plan,out):
    DC.require(not out.exists(),'fresh private reference file required')
    cold,curr=DC.validate_plan(CR.read(private_plan),DC.freeze())
    CR.save(out,dict(schema=SCHEMA,nonce=secrets.token_hex(32),
        claims=[dict(x,truth=None,justification='') for x in descriptors(cold,curr)]))

def score(root,expected,audit_path,audit_sha,reference_path,out):
    m=DC.check(root,expected);f=DC.freeze()
    DC.require(not out.exists() and DC.hex64(audit_sha) and CR.sha(audit_path.read_bytes())==audit_sha,'commit audit before opening reference')
    DC.require(CR.sha(reference_path.read_bytes())==m['reference_commitment_sha256'],'sealed reference commitment mismatch')
    audit=CR.read(audit_path);ref=CR.read(reference_path)
    DC.require(audit['campaign_sha256']==expected and audit['schema']=='psolver-discovery-campaign-audit-1' and [x['case'] for x in audit['cases']]==DC.case_ids(f),'audit campaign')
    DC.require(set(ref)=={'schema','nonce','claims'} and ref['schema']==SCHEMA and DC.hex64(ref['nonce']),'private reference schema')
    data=[CR.read(root/'cases'/case/'input.json') for case in DC.case_ids(f)]
    expected_rows=descriptors(data[:-1],data[-1])
    DC.require(len(ref['claims'])==len(expected_rows),'reference coverage')
    for x,y in zip(ref['claims'],expected_rows):
        DC.require(set(x)==set(y)|{'truth','justification'} and all(x[k]==v for k,v in y.items()) and type(x['truth']) is bool and type(x['justification']) is str and x['justification'].strip(),'reference label/justification or binding invalid')
    rows=[]
    def add(label,mode,status):
        truth=label['truth'];cert=status=='certified'
        if cert:assessment='correct-certificate' if truth else 'wrong-certificate'
        elif status=='bounded' or status=='unresolved':assessment='unresolved-positive' if truth else 'uncertified-negative'
        else:assessment='not-verified'
        rows.append(dict(case=label['case'],role=label['role'],mode=mode,truth=truth,status=status,assessment=assessment))
    for x,y in zip(audit['cases'][:-1],ref['claims'][:f['cold_count']]):
        r=x['replay'];status='not-verified'
        if r['status'] in ('replayed_claim','no_certified_claim'):
            DC.require(r['claim_sha256']==y['claim_sha256'],'cold reference binding');status='certified' if r['status']=='replayed_claim' else ('internal-error' if (r.get('reason') or '').startswith('internal rejection:') else 'unresolved')
        add(y,'cold',status)
    curr=audit['cases'][-1]['replay'];labels=ref['claims'][f['cold_count']:];actual={}
    if curr['status']=='replayed_curriculum':
        for z in curr['reports']:
            i=z['claim_ordinal']
            if i is None:continue # independently generated practice, not original benchmark
            DC.require(type(i) is int and 0<=i<len(labels) and labels[i]['claim_sha256']==z['claim_sha256'] and labels[i]['role']==z['role'],'curriculum reference binding')
            key=(i,z['mode']);DC.require(key not in actual,'duplicate scored arm');actual[key]=z['outcome']
    for i,y in enumerate(labels):
        for mode in (('train',) if y['role']=='train' else ('cold','candidate')):
            add(y,mode,actual.get((i,mode),'not-verified'))
    summary={}
    for r in rows:
        key=r['role']+'/'+r['mode'];bucket=summary.setdefault(key,{})
        a=r['assessment'];bucket[a]=bucket.get(a,0)+1
    result=dict(schema='psolver-discovery-score-1',campaign_sha256=expected,audit_sha256=audit_sha,
                reference_sha256=m['reference_commitment_sha256'],rows=rows,summary=summary,
                any_wrong_certificate=any(r['assessment']=='wrong-certificate' for r in rows),
                autonomous_discovery_established=False,
                required_manual_review='generated mathematical method origin, no supplied solution, complete checked dependency and actual successful fresh-instance use; not structural-only')
    CR.save(out,result);return result

def main():
    p=argparse.ArgumentParser(description=__doc__);sub=p.add_subparsers(dest='action',required=True)
    a=sub.add_parser('template');a.add_argument('private_plan',type=Path);a.add_argument('out',type=Path)
    a=sub.add_parser('score');a.add_argument('root',type=Path);a.add_argument('campaign_sha256');a.add_argument('audit',type=Path);a.add_argument('audit_sha256');a.add_argument('references',type=Path);a.add_argument('out',type=Path)
    a=p.parse_args()
    if a.action=='template':template(a.private_plan,a.out)
    else:score(a.root,a.campaign_sha256,a.audit,a.audit_sha256,a.references,a.out)
if __name__=='__main__':main()
