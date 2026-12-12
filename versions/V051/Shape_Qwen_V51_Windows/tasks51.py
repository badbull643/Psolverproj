from math49 import Random
def draw(seed,n,label):
 r=Random(seed)
 for i in range(1,n+1):
  A=[];span={0}
  while len(A)<5:
   m=r.randrange(1,256)
   if m in span:continue
   span|={x^m for x in span};A.append(m)
  yield dict(id=label+str(i).zfill(2),A=A,b=r.randrange(1,32))
def tasks():
 yield from draw(510071,12,'F')
 yield dict(id='S15',A=[229,77,84,132,154],b=10)
 yield dict(id='S76',A=[60,244,117,205,26],b=18)
