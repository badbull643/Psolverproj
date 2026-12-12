from pathlib import Path
import csv,json,statistics,collections
R=list(csv.DictReader(open('scores.csv')));T=json.load(open('times.json'))
def cost(x):
    t=T['rows'][x['case']+':'+x['arm']]
    return [sum(z) for z in t]
def report(G):
    out=[]
    for a in dict.fromkeys(r['arm'] for r in G):
        K=[r for r in G if r['arm']==a];times=[sum(t) for t in zip(*(cost(x) for x in K))]
        vals={h:sum(int(x[h]) for x in K) for h in ('proposals','tried','states','splits','pruned','rejected','calls','ands','oracles','certs')}
        out.append((a,*vals.values(),*[round(t/1e6,3) for t in times],round(statistics.median(times)/1e6,3)))
    print('arm proposals tried states splits pruned rejected calls ands oracles certs ms1 ms2 ms3 median')
    for row in out:print(*row)
M=[r for r in R if r['group']=='main'];H=[r for r in R if r['group']=='stress']
for name,G in [('main',M),('stress',H)]+[(d,[r for r in M if r['domain']==d]) for d in ['pick','match','path']]+[(str(i),[r for r in H if r['case'].endswith(str(i))]) for i in range(2,7)]:
    print(name);report(G)
K={x['case']:{r['arm']:r for r in M if r['case']==x['case']} for x in M}
print('optima',collections.Counter((int(v['plain']['cost']),int(v['dp']['cost'])) for v in K.values()))
for a,b in [('core','pairs'),('cover','core'),('recursive','dp'),('recursive','root')]:
 print(a,b,'faster',sum(statistics.median(cost(v[a]))<statistics.median(cost(v[b])) for v in K.values()))
print('generation and total ns',T['generation'],T['total'])
