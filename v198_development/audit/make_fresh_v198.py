"""Same-author literal construction tests, written after source/acquisition freeze.
No reference computations or solver calls."""
from pathlib import Path
from psolve import mission as M,mission_engine as E
ROOT=Path(__file__).resolve().parents[1]
def ints(v):return dict(type='int',values=v)
def bools():return dict(type='bool',values=[False,True])
def pairs(v):return dict(type='pair',values=v)
g=ints([-5,-2,0,1,4]);h=ints([-4,-1,0,3,6]);p=pairs([[-4,2],[0,-1],[2,2],[5,0]])
design=[
("Choose the supplied integer of greater absolute magnitude, preferring the first in a tie.",[g,h],'int',{},'(abs(x0)>=abs(x1) and result==x0) or (abs(x1)>abs(x0) and result==x1)'),
("Construct a nonnegative integer whose square equals the square of the sum of the two inputs.",[g,h],'int',dict(z=0,b=2),'result>=z and result**b==(x0+x1)**b'),
("Construct a pair whose coordinates are each equal to one of the corresponding coordinates of the two supplied pairs and no greater than either corresponding coordinate.",[p,p],'pair',dict(i=0,j=1),'result[i]<=x0[i] and result[i]<=x1[i] and (result[i]==x0[i] or result[i]==x1[i]) and result[j]<=x0[j] and result[j]<=x1[j] and (result[j]==x0[j] or result[j]==x1[j])'),
("Construct a pair whose component sum equals the input sum and whose first component minus the second equals the absolute difference of the inputs.",[g,h],'pair',dict(i=0,j=1),'result[i]+result[j]==x0+x1 and result[i]-result[j]==abs(x0-x1)'),
("Construct a Boolean that is true exactly when exactly one of the three input integers is negative.",[g,h,ints([-3,0,2])],'bool',dict(z=0),'result==((x0<z and x1>=z and x2>=z) or (x0>=z and x1<z and x2>=z) or (x0>=z and x1>=z and x2<z))'),
("Construct a nonnegative integer whose square equals one of the two input squares and is no greater than either input square.",[g,h],'int',dict(z=0,b=2),'result>=z and (result**b==x0**b or result**b==x1**b) and result**b<=x0**b and result**b<=x1**b')
]
cuts=[
("Find a strict intermediate predicate between (sum less than -2 and flag true) and (sum at most 3); the alternative is sum equal to 3.",[g,h,bools()],dict(a=-2,b=3),'x0+x1<a and x2','x0+x1==b','x0+x1<=b'),
("Find a strict intermediate predicate between equal input integers and input absolute difference less than 4; alternative absolute difference at most 1.",[g,h],dict(a=1,b=4),'x0==x1','abs(x0-x1)<=a','abs(x0-x1)<b'),
("Find a strict intermediate predicate between (product negative and flag true) and product at most 2; alternative product nonpositive with flag false.",[g,h,bools()],dict(z=0,b=2),'x0*x1<z and x2','x0*x1<=z and not x2','x0*x1<=b'),
("Find a strict intermediate predicate between (first component less than second and flag true) and (first less than second or sum nonpositive); alternative component sum at most -1.",[p,bools()],dict(i=0,j=1,a=-1,z=0),'x0[i]<x0[j] and x1','x0[i]+x0[j]<=a','x0[i]<x0[j] or x0[i]+x0[j]<=z'),
("Find a strict intermediate predicate between x greater than 1 and x nonnegative; alternative x negative.",[g],dict(a=1,z=0),'x0>a','x0<z','x0>=z'),
("Find a strict intermediate predicate between x nonpositive and x at most 1; alternative x equal to 1.",[ints([-2,0,1,3])],dict(z=0,a=1),'x0<=z','x0==a','x0<=a')
]
def main():
    rows=[j for j in E.read(ROOT/'cases/jobs.json') if j['cohort']=='new_design']+E.read(ROOT/'cases/v185_cut_archive_jobs.json')
    old=sum([E.read(ROOT/'cases'/nm) for nm in ('jobs.json','v194_jobs.json','v195_jobs.json','v196_jobs.json','v197_jobs.json')],[])
    ev=sorted((j for j in old if E.read(ROOT/j['input'])['kind']=='evaluate'),key=lambda j:M.digest(E.read(ROOT/j['input'])))
    rows+=ev[:12]
    for family,source in [('design',design),('cut',cuts)]:
        cohort='v198_fresh_'+family;dest=ROOT/'cases'/cohort;dest.mkdir()
        for k,item in enumerate(source,1):
            i=f'{k:02d}'
            if family=='design':
                statement,inputs,out,params,condition=item
                raw=dict(schema=M.SCHEMA,kind='construct',inputs=inputs,output=out,parameters=params,condition=condition)
                expected='construction'
            else:
                statement,inputs,params,a,b,c=item
                raw=dict(schema=M.SCHEMA,kind='construct',inputs=inputs,parameters=params,antecedent=a,alternative=b,conclusion=c)
                # Independent evaluator decides finite obstruction from the
                # original predicates only after execution; no target fed.
                expected=None
            d=M.normalize(raw);f=dest/(i+'.json');E.dump(f,d)
            rows.append(dict(cohort=cohort,id=i,input=str(f.relative_to(ROOT)),cap=30000,expected=expected,statement=statement,raw_parameters=params,training_overlap=False))
    assert len(rows)==84
    E.dump(ROOT/'cases/v198_jobs.json',rows)
if __name__=='__main__':main()
