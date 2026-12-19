from transfer import *
from pathlib import Path
import json

def run():
    a=Arena()
    report,cold=learn(a)
    src=problem()
    base=cold['program']
    order=task('lt','plus')
    learned=search_panel(order)
    require(guarded(order,learned['proof'],'positive',[['positive','plus']]))
    recipe=synthesize(a,src,base,order,learned['program'])
    require(len(recipe.args[1].children)>0)
    require(a.unpack(a.pack(recipe)) is recipe)
    print('training',cold['whole'],learned['whole'],'edits',[(a.value(k),a.value(v)) for k,v in (item.args for item in recipe.args[1].children)])
    rows=[dict(training=[cold,learned],recipe=a.pack(recipe))]
    for label,op,sort,closed in [
        ('divides','*','integer',True),('lt','plus','positive',True),
        ('prefix','concat','word',True),('suffix','reverse_concat','word',True),
        ('congruent_mod_3','add','multiple_of_3',True),
        ('adjacent','plus','signed_unit',False),('unequal','plus','nonzero',False)]:
        count=hit=raw_ok=checks=0
        for n in (2,3,4):
            for indices in permutations(range(n)):
                p=task(label,op,n)
                p['facts']=[p['facts'][j] for j in indices]
                tree=placement(a,report,p)
                require(tree is not None)
                closures=[[sort,op]] if closed else []
                literal=test_program(p,base,tree,sort,closures)
                prog=apply_transform(a,recipe,p)
                manual,mapping=translate(a,base,src,p)
                require(manual==prog)
                result=test_program(p,prog,tree,sort,closures)
                require(result['equation'] and result['proved']==closed)
                raw_ok+=literal['proved']
                count+=1
                hit+=result['proved']
                checks+=result['equation']
                rows.append(dict(label=label,p=p,sort=sort,closures=closures,tree=tree,
                                 literal=literal['proved'],prog=prog,result=result))
        print(label,count,'literal',raw_ok,'equations',checks,'guarded',hit)
        if label=='prefix':
            fresh=search_panel(task(label,op))
            require(fresh['program']==apply_transform(a,recipe,task(label,op)))
            require(guarded(task(label,op),fresh['proof'],sort,closures))
            print('prefix cold',fresh['whole'])
            rows.append(dict(cold_prefix=fresh))
        if closed:
            p=task(label,op)
            p['eq'].append(associative('unused'))
            cs=closures+[['other','unused']]
            pr=apply_transform(a,recipe,p)
            evidence=supports(p,pr,(0,1),sort,cs)
            require(list(evidence.values())==[False,True,False,True])
            rows.append(dict(support=label,deletions=evidence,task=p,closures=cs))
    # Equal outer template, a different proof grammar.
    scripts={}
    for name,op in [('subset','intersection'),('le','minimum'),('bits','bit_and'),('equals',None)]:
        wins=transferred=0
        for n in (2,3,4):
            for indices in permutations(range(n)):
                p=dict(facts=[[name,chr(97+i),chr(98+i)] for i in indices],
                       goal=[name,'a',chr(97+n)],eq=[associative(op)] if op else [])
                tree=placement(a,report,p)
                require(tree is not None)
                case=plain_case(p,op)
                if name not in scripts:
                    scripts[name],rec=find_plain(case)
                    rows.append(dict(cold_equation=name,record=rec))
                from_subset=plain_replay(case,expand_plain(scripts['subset'],tree,n))
                transferred+=bool(from_subset)
                literal=plain_replay(case,expand_plain(base[1],tree,n))
                require(literal is None)
                own=plain_replay(case,expand_plain(scripts[name],tree,n))
                wins+=bool(own)
                require(own and bool(from_subset)==bool(op))
                rows.append(dict(plain=name,input=p,case=case,proof=own,tree=tree,
                                 subset_transfer=bool(from_subset),divides_transfer=bool(literal)))
        print(name,'subset script',transferred,'own',wins)
    # Finite countermodels, evaluated directly. Distinguish semantically different
    # restrictions even when the formula used for the underlying equation agrees.
    edges={(0,1),(1,0),(1,2),(2,1)}
    for name,rel in [('friendship',lambda x,y:(x,y) in edges),
                     ('adjacent',lambda x,y:abs(y-x)==1),
                     ('unequal',lambda x,y:x!=y)]:
        xs=range(3)
        c=counterexample(xs,rel)
        require(c and c['truth']==[True,True,False])
        p=dict(facts=[[name,'a','b'],[name,'b','c']],goal=[name,'a','c'])
        require(placement(a,report,p)==(0,1))
        if name!='unequal':
            require(rel(0,1) and rel(1,2) and not rel(0,2))
            c=dict(values=[0,1,2],truth=[True,True,False])
        rows.append(dict(counterexample=name,model=[[i,j] for i in xs for j in xs if rel(i,j)],example=c))
        print(name,c)
    # Isolate a missing law from a false claim.
    withheld=test_program(order,apply_transform(a,recipe,order),(0,1),'positive',[])
    require(withheld['equation'] and not withheld['proved'])
    rows.append(dict(withheld=withheld))
    # Distinguish two witness restrictions by constructing closure counterexamples.
    for name,domain in [('signed_unit',[-1,1]),('nonzero',[-2,-1,1,2])]:
        x,y=next((x,y) for x,y in product(domain,repeat=2)
                 if (abs(x+y)!=1 if name=='signed_unit' else x+y==0))
        rows.append(dict(closure_failure=name,x=x,y=y,total=x+y))
    path=Path(__file__).with_name('transfer.jsonl')
    data=''.join(json.dumps(r,sort_keys=True)+'\n' for r in rows)
    if path.exists():
        require(path.read_text()==data)
    else:
        path.write_text(data)
if __name__=='__main__':
    run()
