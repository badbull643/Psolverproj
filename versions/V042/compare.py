import json,itertools
for p in ['seven','four']:
 changed=0;total=0
 for a,b in itertools.zip_longest(*[map(json.loads,open(s+p+'.jsonl')) for s in ['original_','']]):
    assert a[:3]==b[:3] and len(a[4])==len(b[4])
    for i,j in zip(a[4],b[4]):
        assert i[:3]==j[:3] and i[-1]==j[-1]
        changed+=int(i!=j);total+=1
 print(p,'gap records',total,'records with different trees',changed,'numeric changes',0)
