"""External finite oracle, no imports from candidate or its proof kernel."""
import ast
import json
import operator
import sys
from fractions import Fraction

OPS={ast.Add:operator.add,ast.Sub:operator.sub,ast.Mult:operator.mul,ast.Div:operator.truediv}
CMP={ast.Eq:operator.eq,ast.GtE:operator.ge,ast.LtE:operator.le}
def evaluate(node,x):
    if isinstance(node,ast.Constant) and type(node.value) is int:
        return Fraction(node.value)
    if isinstance(node,ast.Name) and node.id=='x':
        return Fraction(x)
    if isinstance(node,ast.UnaryOp) and isinstance(node.op,ast.USub):
        return -evaluate(node.operand,x)
    if isinstance(node,ast.BinOp) and type(node.op) in OPS:
        return OPS[type(node.op)](evaluate(node.left,x),evaluate(node.right,x))
    if isinstance(node,ast.Compare) and len(node.ops)==1 and type(node.ops[0]) in CMP:
        return CMP[type(node.ops[0])](evaluate(node.left,x),evaluate(node.comparators[0],x))
    raise ValueError(ast.dump(node))

def check(expr,lo,hi):
    node=ast.parse(expr,mode='eval').body
    witnesses=[];undefined=[]
    for x in range(lo,hi+1):
        try:
            result=evaluate(node,x)
        except ZeroDivisionError:
            undefined.append(x)
            continue
        if type(result) is not bool:
            raise ValueError('not a predicate')
        if result: witnesses.append(x)
    return dict(expression=expr,lo=lo,hi=hi,truth=bool(witnesses),witnesses=witnesses,undefined=undefined)

if __name__=='__main__':
    sources=json.load(open(sys.argv[1]))
    result=[]
    for i,s in enumerate(sources,4):
        r=check(s['expression'],-50,50)
        assert r['truth']==s['expected'],(s,r)
        result.append(dict(r,claim_ordinal=i,family=s['family'],exercise=s['exercise']))
    print(json.dumps(result,sort_keys=True,indent=2))
