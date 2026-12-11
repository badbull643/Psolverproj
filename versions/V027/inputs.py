import itertools as I,math
def dev():
 out=[]
 def add(key,g,F,A=()):
  assert sum(g)==0 and all(len(f)==len(g) for f in F)
  out.append((key,(g,F,list(A))))
 for m in [1,2,3,4,5,8,9,16]:
  add('diff'+str(m),[(-1)**j*math.comb(m,j) for j in range(m+1)],[list(range(m+1))])
 for k in range(2,6):
  X=list(I.product([0,1],repeat=k))
  add('cube'+str(k),[(-1)**sum(x) for x in X],list(map(list,zip(*X))))
 for m in [4,6,8,9,10,12,15]:
  x=list(range(m));add('residue'+str(m),[1,-1]+[0]*(m-2),[[j*j%m for j in x]],[[[int(v==(u+1)%m) for v in x] for u in x]])
  add('hidden'+str(m),[0,1]+[0]*(m-3)+[-1],[[j*j%m for j in x]])
 for h in [1,2,4]:
  # layers of two chains, then sample from a common pool
  n=2*h+3;A=[[0]*n for _ in range(n)]
  for j in range(2*h-2):A[j][j+2]=2
  A[-5][-3:]=[1,0,1];A[-4][-3:]=[0,2,0]
  for j in range(n-3,n):A[j][j]=2
  add('lottery'+str(h),[1,-1]+[0]*(n-2),[[0]*(n-3)+[0,1,2]],[A])
 # multiple actions, separate marginals and joint samples
 for h in [1,3]:
  n=2*h+4;A=[[0]*n for _ in range(n)]
  for j in range(2*h-2):A[j][j+2]=2
  A[-6][-4:]=[1,0,0,1];A[-5][-4:]=[0,1,1,0]
  B=[[int(j==n-1-i) for j in range(n)] for i in range(n)]
  add('joint'+str(h),[1,-1]+[0]*(n-2),[[0]*(n-4)+l for l in ([0,0,1,1],[0,1,0,1])],[A,B])
 add('cancel',[1,-1,-1,1],[[0,0,1,1],[0,1,0,1]])
 add('zero',[0,0],[[1,2]])
 add('shift',[1,-1,0,0],[[0,0,0,1]],[[[int(j==(i+1)%4) for j in range(4)] for i in range(4)]])
 return out
def graphs():
 n=6;E=list(I.combinations(range(n),2));P=list(I.permutations(range(n)))
 maps=[[1<<E.index(tuple(sorted((p[i],p[j])))) for i,j in E] for p in P]
 pool=set(range(1<<len(E)));groups={};reps=[]
 while pool:
  v=min(pool);S=[i for i in range(len(E)) if v>>i&1]
  pool.difference_update(sum(p[i] for i in S) for p in maps)
  A=[[0]*n for i in range(n)]
  for i in S:
   a,b=E[i];A[a][b]=A[b][a]=1
  reps.append(v);groups.setdefault(tuple(sorted(map(sum,A))),[]).append((v,A))
 out=[]
 for group in groups.values():
  for (i,A),(j,B) in I.combinations(group,2):out.append((str(i)+'_'+str(j),A,B))
  for i,A in group:out.append((str(i)+'_copy',A,[r[::-1] for r in A[::-1]]))
 return reps,out
def encode(A,B,marked):
 n=len(A);X=[(s,r,i) for s in range(2) for r in (range(n) if marked else [-1]) for i in range(n)]
 return ([(-1)**s*int(r<0 or r==i) for s,r,i in X],[[int(r==i) for s,r,i in X]] if marked else [],
 [[[int(s==t and r==u)*(A,B)[s][i][j] for t,u,j in X] for s,r,i in X]])
