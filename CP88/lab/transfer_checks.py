"""Recheck stored results under the intended fixture assumptions."""
from transfer import *
from pathlib import Path
from collections import Counter
import json

def rejects(fn,*args):
    try:
        fn(*args)
    except (ValueError,KeyError):
        return
    raise AssertionError('invalid evidence accepted')

def main():
    fixtures={'divides':('*','integer',True),'lt':('plus','positive',True),
              'prefix':('concat','word',True),'suffix':('reverse_concat','word',True),
              'congruent_mod_3':('add','multiple_of_3',True),
              'adjacent':('plus','signed_unit',False),'unequal':('plus','nonzero',False)}
    ops={'subset':'intersection','le':'minimum','bits':'bit_and','equals':None}
    rows=[json.loads(s) for s in Path(__file__).with_name('transfer.jsonl').read_text().splitlines()]
    a=Arena()
    rec=a.unpack(rows[0]['recipe'])
    counts=Counter()
    for r in rows:
        if 'label' in r:
            name=r['label']
            op,sort,closed=fixtures[name]
            p=r['p']
            expected=task(name,op,len(p['facts']))
            require(sorted(p['facts'])==expected['facts'] and dict(p,facts=expected['facts'])==expected)
            require(sort==r['sort'] and r['closures']==([[sort,op]] if closed else []))
            cert=r['result']['certificate']
            verify(p,cert)
            if closed:
                require(guarded(p,cert,sort,[[sort,op]])==r['result']['membership'])
                rejects(guarded,p,cert,sort,[['unrelated',op],[sort,'wrong']])
            else:
                rejects(guarded,p,cert,sort,[])
            counts['witness']+=1
        if 'plain' in r:
            name=r['plain']
            op=ops[name]
            p=r['input']
            require(p['eq']==([associative(op)] if op else []))
            require(plain_case(p,op)==r['case'])
            audit(r['case'],r['proof'])
            counts['plain']+=1
        if 'counterexample' in r:
            x,y,z=r['example']['values']
            relation=r['model']
            require([x,y] in relation and [y,z] in relation and [x,z] not in relation)
            counts['countermodels']+=1
    require(counts==dict(witness=224,plain=128,countermodels=3))
    p=task('prefix','concat')
    prog=apply_transform(a,rec,p)
    altered=deepcopy(prog)
    altered[2][1:]=reversed(altered[2][1:])
    require(not test_program(p,altered,(0,1),'word',[['word','concat']])['proved'])
    p['laws'][0][1:]=reversed(p['laws'][0][1:])
    rejects(apply_transform,a,rec,p)
    print(counts,'Wrong sort, operation, witness order and changed definition layout rejected.')
if __name__=='__main__':
    main()
