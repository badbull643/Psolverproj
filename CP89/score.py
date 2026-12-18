from run import *
from collections import Counter

def score(order,arm):
    d=json.loads((HERE/f'{order}_{arm}.json').read_text())
    assert (d['arm'],d['order'])==(arm,order)
    es=d['events']
    rows=[e for e in es if e['kind']=='integer']
    fin=[e for e in es if e['kind'] in ('separate','fit') and not e['parent']]
    questions=[e for e in es if e['parent']]
    ps=[e for e in es if e['kind']=='panel']
    done=[e for e in ps if e['status']!='waiting']
    assert len(done)==6 and len(rows)==120 and len(set(e['task'] for e in rows))==120
    assert len({e['task'] for e in fin if e['status']!='continue'})==120
    assert len([e for e in fin if e['status']!='continue'])==120
    assert all(e['metrics'].get('tests',0)<=96 for e in es)
    def total(items,k):return sum(e['metrics'].get(k,0) for e in items)
    passed={e['task'] for e in rows if e['grade']=='ok'}
    solved={e['task'] for e in fin if e['status']=='verified'}
    m=Counter()
    for e in rows:m.update(e['metrics']['counts'])
    info=dict(order=order,arm=arm,finite=len(solved),tests=total(fin,'tests'),
              cross=total(fin,'cross'),via={k:total(fin,'via_'+k) for k in ['answer','component','procedure','tested','generated']},
              questions=len(ps)-6,separators=total(questions,'solved'),child_tests=total(questions,'tests'),
              panel_ok=sum(e['status']=='verified' for e in done),
              ambiguity=[e['metrics']['ambiguity'] for e in done],
              replay=sum(e['metrics']['replay'].get('cell_reads',0) for e in ps),
              correct=len(passed),wrong=sum(e['grade'] in ('wrong','overflow') for e in rows),
              work=total(rows,'work'),reflection=total(rows,'reflection_work'),counts=dict(m),
              by_family=dict(Counter(e['family'] for e in rows if e['grade']=='ok')),
              blocks=[sum(e['grade']=='ok' and e['block']==b for e in rows) for b in range(6)])
    return info,solved,passed

def main():
    data=[]
    for order in ORDERS:
        ref,s,p=score(order,ARMS[0])
        for arm in ARMS:
            info,f,i=score(order,arm)
            info.update(finite_gain=sorted(f-s),finite_loss=sorted(s-f),integer_gain=sorted(i-p),integer_loss=sorted(p-i))
            data.append(info)
    print(json.dumps(data,indent=2,sort_keys=True))
if __name__=='__main__':main()
