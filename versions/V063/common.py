import csv,json
from pathlib import Path
from time import perf_counter_ns as now
from math import isqrt
def save(f,a):
    Path(f).write_text(json.dumps(a,sort_keys=True,separators=(',',':'))+'\n')
def table(f,rows):
    with open(f,'w',newline='') as out:
        w=csv.DictWriter(out,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def primes(N):
    b=bytearray([1])*(N+1);b[0:2]=bytes([0,0])
    for i in range(2,isqrt(N)+1):
        if b[i]:b[i*i::i]=bytes((N-i*i)//i+1)
    return [i for i in range(2,N+1) if b[i]]
