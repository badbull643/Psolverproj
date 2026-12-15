"""Independent residue enumeration and binomial moment arithmetic after primary."""
import functools,itertools,json,math
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
@functools.lru_cache(None)
def prefix(n,d):
 if n<0:return 0
 if d==0:return n+1
 return ((n+1)**(d+1)-sum(math.comb(d+1,k)*prefix(n,k) for k in range(d)))//(d+1)
def moment(lo,hi,d):
 if hi<lo:return 0
 if lo<0:
  return (-1)**d*(prefix(-lo,d)-prefix(-min(-1,hi)-1,d))+(prefix(hi,d) if hi>=0 else 0)
 return prefix(hi,d)-prefix(lo-1,d)
def periodic(lo,hi,period,predicate,d):
 ans=0
 for r in range(period):
  if predicate(r):
   a=-((r-lo)//period);b=(hi-r)//period
   ans+=sum(math.comb(d,k)*r**(d-k)*period**k*moment(a,b,k) for k in range(d+1))
 return ans
def poly(lo,hi,pred,period,terms):
 return sum(c*periodic(lo,hi,period,pred,k) for k,c in terms)
def moments(lo,hi,pred,period,maxd):return [periodic(lo,hi,period,pred,k) for k in range(maxd+1)]
p=lambda i:(7*i+3)%101==42 and (5*i-4)%97==13
x1=poly(-10**12,8*10**12-1,p,101*97,[(7,1),(4,3),(1,-7)])
p=lambda i:i%23==5 or i%29==13
x2=poly(-10000000,44000000,p,23*29,[(5,1),(0,7)])
p=lambda i:i%11==3 or i%17==4
x3=periodic(-8000000000,20000000000,11*17,p,0)-int(p(875))
u=moments(-4000000,7000000,lambda i:i%17==2,17,4)
v=moments(-6000000,4000000,lambda i:i%13==7,13,4)
x4=sum(math.comb(4,j)*u[j]*v[4-j] for j in range(5))+2*u[1]*v[1]
u=moments(1,1000000,lambda i:i%5==2,5,2)
v=moments(-300000,400000,lambda i:i%7==3 or i%11==4,77,2)
x5=u[2]*v[2]+u[1]*v[1]+u[0]*v[0]
x6=bool(periodic(700000001,1000000000,37*41,lambda i:(3*i-1)%37==8 and i%41==6,0))
x7=all(i%3==0 or i%3==1 or i%3==2 for i in range(3))
x8=not -10000000000<=123456789<=10000000000
x9=bool(periodic(-10**12,10**12,36,lambda i:i%12==5 and (3*i+2)%18==4,0))
p=lambda i:(-6*i+5)%42==11 and (4*i+1)%20==13
x10=poly(-2000000000,3000000000,p,math.lcm(42,20),[(4,1),(2,-3),(0,5)])-int(p(-8))*((-8)**4-3*(-8)**2+5)
x11=poly(-900000000,800000000,lambda i:(-7*i+3)%53==19,53,[(3,1),(1,2)])
x12=sum(4*i-9==15 and -3*i<=-22 for i in [6])
x13=sum(all(abs(a-b) not in (1,4) for a,b in zip(q,q[1:])) for q in itertools.permutations(range(9)))
x14=max(sum(1+i%7 for i in q) for bits in range(1<<16) for q in [[i+1 for i in range(16) if bits>>i&1]] if all(abs(a-b) not in (2,5) for a,b in itertools.combinations(q,2)))
x15=sum(i*i+3*j*j==1092 and i+j>=0 for i in range(-200,201) for j in range(-200,201))
x16=5
out=[x1,x2,x3,x4,x5,x6,x7,x8,x9,x10,x11,x12,x13,x14,x15,x16]
p=ROOT/'cases/references.json';d=json.loads(p.read_text())
d['v193_fresh']={f'{i:02}':{'answer':x,'method':'independent periodic-residue enumeration/binomial moments, finite brute force, or exact elementary bound'} for i,x in enumerate(out,1)}
p.write_text(json.dumps(d,indent=1,sort_keys=True)+'\n')
