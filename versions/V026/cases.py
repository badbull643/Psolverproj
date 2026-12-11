import random
from sympy import Matrix,eye
def cases():
 out=[]
 def add(name,ms,p,q):
  n=len(p)
  def aug(m):
   M=Matrix(m)
   if M.cols==n:M=M.row_join(Matrix.zeros(n,1))
   return [list(map(int,M.row(i))) for i in range(n)]+[[0]*n+[1]]
  out.append((name,[aug(m) for m in ms],p+[1],q+[1]))
 add('transfer',[[[1,0,1],[0,1,-1]]],[1,2],[3,1])
 add('reachable',[[[1,0,1],[0,1,-1]]],[1,2],[3,0])
 add('parity',[[[1,2]]],[0],[1])
 add('lost',[[[1]]],[1],[1])
 add('turn',[[[0,-1],[1,0]]],[1,0],[1,1])
 add('dilation',[[[2,0],[0,2]]],[1,0],[0,1])
 add('orbit',[[[0,1],[1,0]],[[-1,0],[0,1]]],[5,0],[3,4])
 add('recurrence',[[[0,1],[1,1]]],[1,0],[2,1])
 add('moments',[[[1,0,0],[1,1,0],[1,2,1]]],[1,0,0],[1,1,2])
 add('shears',[[[1,1,0,0],[0,1,0,0],[0,0,1,1],[0,0,0,1]],[[1,0,0,0],[1,1,0,0],[0,0,1,0],[0,0,1,1]]],[1,0,0,1],[1,1,1,1])
 for k in [3,4,5]:
  n=k
  # cyclic change of signs of adjacent coordinates plus permutations
  ms=[eye(n)[list(range(1,n))+[0],:],eye(n)[[1,0]+list(range(2,n)),:],Matrix.diag(-1,-1,*([1]*(n-2)))]
  add('sign'+str(k),ms,[1]*n,[-1]+[1]*(n-1))
 r=random.Random(2601)
 dense=[]
 for i in range(12):
  n=5;ms=[]
  for j in range(2):
   perm=r.sample(range(n),n)
   ms.append(Matrix.diag(*[r.choice([-1,1]) for _ in perm])*eye(n)[perm,:])
  p=r.sample([0,0,0,3,4],n);q=r.sample([0,0,0,0,5],n)
  add('S'+str(i),ms,p,q)
  C=eye(n)
  for j in range(10):
   a,b=r.sample(range(n),2);C[a,:]+=C[b,:]
  dense.append(('D'+str(i),[C*m*C.inv() for m in ms],list(map(int,C*Matrix(p))),list(map(int,C*Matrix(q)))))
 for t in dense:add(*t)
 return out
