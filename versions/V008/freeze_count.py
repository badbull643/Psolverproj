"""Fresh counting protocol, frozen before executing any counting solver."""
from freeze import *

def reach_count(i,r):
    # Two small coupled controls, others multi-block with nonaffine reachable sets.
    coupled=i%4==3;k=3+i%2;w=3 if coupled else 6+i%3;n=k*w;acts=[]
    for b in range(k):
        a,c=1<<(b*w),1<<(b*w+1);acts.extend([[a,a|c,0],[c,a|c,0]])
        for j in range(2,w):
            e=1<<(b*w+j);acts.append([e,0,0]);acts.append([e,a|c|e,1]) # joins support, preserves pair restriction
        if coupled and b>0:acts.append([a,1<<(b*w-1),1]) # cross-component unlock
    r.shuffle(acts);ma=[v[:] for v in acts];ops=[]
    for _ in range(12*n):
        a,b=r.sample(range(n),2);ops.append([a,b])
        for z in ma:
            if z[0]>>b&1:z[0]^=1<<a
            if z[1]>>a&1:z[1]^=1<<b
    return dict(id=f'Q-R{i+1:02}',family='reach',n=n,original=acts,mixed=ma,start=0,target=0,mixed_target=0,coordinate_ops=ops,kind='coupled' if coupled else 'independent')

def main():
    tasks=[]
    for f,fn in enumerate([int_task,bool_task,reach_count]):
        for i in range(8):
            t=fn(i,random.Random(850100+1000*f+i));t['id']='Q-'+t['id'] if not t['id'].startswith('Q-') else t['id'];t.pop('truth',None);t.pop('witness',None);tasks.append(t)
    pr=dict(version='v8-count-1',limits=dict(integer=60000,boolean=20000,reach=12000),tasks=tasks,notes='Fresh seeds. 8 per domain. Compare exact global count and factor count, same per-domain algorithm; original factor reference is independent input but same algorithm; separate brute-force audit. Capped count is unknown, not zero.')
    p=P/'count_protocol.json';p.write_text(json.dumps(pr,indent=2)+'\n');(P/'COUNT_PROTOCOL.sha256').write_text(hashlib.sha256(p.read_bytes()).hexdigest()+'  count_protocol.json\n')
if __name__=='__main__':main()
