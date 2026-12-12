from math49 import Random,tasks
def cases():
 yield from tasks()
 r=Random(500071)
 for i in range(6):
  A=[];span={0}
  while len(A)<5:
   m=r.randrange(1,256)
   if m in span:continue
   span|={x^m for x in span};A.append(m)
  yield dict(id='N'+str(i+1),A=A,b=r.randrange(1,32))
