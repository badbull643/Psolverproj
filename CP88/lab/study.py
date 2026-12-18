from lab import search,audit
import random,json


def product(x,y):
    return ['*',x,y]


def cases():
    m=product
    chain=[['c',m('b','y')],['b',m('a','x')]]
    assoc=[m(m('?u','?v'),'?w'),m('?u',m('?v','?w'))]
    yield 'divisibility',dict(start='c',goal=m('a','?z'),rules=chain+[assoc])
    yield 'without_assoc',dict(start='c',goal=m('a','?z'),rules=chain)
    yield 'context_only',dict(start=['f','a'],goal=['f','b'],
                           rules=[[['f','a'],'k'],['k',['f','b']]])
    yield 'shared_witness',dict(start=['pair','a','b'],goal=['pair','?z','?z'],rules=[['a','c'],['b','c']])
    yield 'incompatible',dict(start=['pair','a','b'],goal=['pair','?z','?z'],rules=[])
    yield 'noninjective',dict(start='a',goal='b',rules=[[['f','a'],['f','b']]])


def panel():
    # All edges are given equations. A path exists by construction.
    rng=random.Random(86192)
    for family in ('independent','detour','mixed'):
        for i in range(40):
            n=rng.choice((3,4,5))
            source=['F',*('a'+str(j) for j in range(n))]
            goal=['F',*('b'+str(j) for j in range(n))]
            rules=[]
            for j,(x,y) in enumerate(zip(source[1:],goal[1:])):
                if family=='detour' or (family=='mixed' and rng.randrange(2)):
                    via=['H',x+'p']
                    rules.extend([[x,via],[via,y]])
                else:
                    rules.append([x,y])
                for k in range(rng.randint(1,3)):
                    rules.append([x,'d%d_%d'%(j,k)])
            rng.shuffle(rules)
            yield family,dict(start=source,goal=goal,rules=rules)


if __name__=='__main__':
    for name,case in [*cases(),*panel()]:
        out={}
        for mode in ('breadth','strict','guided','fair'):
            record=search(case,mode,64)
            if record['steps'] is not None:
                audit(case,record)
            out[mode]=record
        print(json.dumps([name,case,out],separators=(',',':')))
