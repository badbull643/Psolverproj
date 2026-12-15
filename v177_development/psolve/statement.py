"""Deterministic, closed mathematical-English reader, not an LLM.
The grammar constructs literal terms, never derived hints or solution code.
Unknown prose is rejected rather than guessed. No eval/exec of statement text.
"""
import re
from . import terms as T
from . import reasoning as R
class StatementError(ValueError):pass
TOKEN=re.compile(r'\s*(\d+|[A-Za-z][A-Za-z0-9_]*|\*\*|<=|>=|!=|==|//|[+\-*/%^=<>()[\],.:?])')
BP={'or':1,'and':2,'=':3,'==':3,'!=':3,'<':3,'<=':3,'>':3,'>=':3,'+':4,'-':4,'*':5,'/':5,'//':5,'%':5,'mod':5,'^':6,'**':6}
OPS={'or':'or','and':'and','=':'eq','==':'eq','!=':'ne','<':'lt','<=':'le','>':'lt','>=':'le','+':'add','-':'sub','*':'mul','/':'div','//':'floordiv','%':'mod','mod':'mod','^':'pow','**':'pow'}
class Reader:
    def __init__(self,text):
        text=re.sub(r'(?<=\d),(?=\d{3}(?:\D|$))','',text.strip())
        text=re.sub(r'\bthrough\b','to',text,flags=re.I)
        text=re.sub(r'\bfor which\b','such that',text,flags=re.I)
        text=re.sub(r'\bsquared\b','^2',text,flags=re.I)
        text=re.sub(r'\bcubed\b','^3',text,flags=re.I)
        text=re.sub(r'\bmodulo\b','mod',text,flags=re.I)
        text=text.replace('≤','<=').replace('≥','>=').replace('≠','!=').replace('−','-').replace('×','*')
        if len(text)>12000:raise StatementError('statement length cap')
        self.ts=[];i=0
        while i<len(text):
            m=TOKEN.match(text,i)
            if not m:raise StatementError('unrecognised text near '+repr(text[i:i+50]))
            self.ts.append(m.group(1).lower());i=m.end()
        if len(self.ts)>1000:raise StatementError('token cap')
        self.i=0
    def peek(self):return self.ts[self.i] if self.i<len(self.ts) else ''
    def take(self):
        z=self.peek()
        if not z:raise StatementError('unexpected end of statement')
        self.i+=1;return z
    def accept(self,*words):
        if tuple(self.ts[self.i:self.i+len(words)])==words:self.i+=len(words);return True
        return False
    def need(self,*words):
        if not self.accept(*words):raise StatementError('expected '+' '.join(words)+', found '+repr(self.peek()))
    def var(self):
        z=self.take()
        if not re.fullmatch('[a-z][a-z0-9_]*',z) or z in ('and','or','not','in','from','to','where','over','such','that','every','true','false'):raise StatementError('expected variable')
        return T.var(z)
    def condition(self,optional=False):
        if self.accept('such','that') or self.accept('where') or self.accept('satisfying') or self.accept('satisfies') or self.accept('satisfy'):return self.expr()
        if optional:return T.wrap(True)
        raise StatementError('expected constraint introduced by such that / satisfying')
    def domain(self):
        if self.accept('integers','from'):lo=self.expr();self.need('to');return T.integers(lo,self.expr())
        if self.accept('reals','from') or self.accept('real','numbers','from'):lo=self.expr();self.need('to');return T.reals(lo,self.expr())
        if self.accept('subsets','of'):
            d=self.domain();k=self.expr() if self.accept('of','size') else None;return T.subsets(d,k)
        if self.accept('sequences','of','length'):
            n=self.expr();self.need('over');return T.sequences(self.domain(),n)
        if self.accept('permutations','of'):return T.permutations(self.domain())
        if self.accept('functions','from'):
            a=self.domain();self.need('into');return T.functions(a,self.domain())
        if self.accept('tuples','of'):
            self.need('(');ds=[self.domain()]
            while self.accept(','):ds.append(self.domain())
            self.need(')');return T.tuples(*ds)
        if self.accept('colourings','of') or self.accept('colorings','of'):
            d=self.domain();self.need('with');n=self.expr()
            if not (self.accept('colours') or self.accept('colors')):raise StatementError('expected colours')
            return T.colourings(d,n)
        # The selected set is itself an admitted quantifier domain.
        return self.var()
    def expr(self,minbp=0):
        if self.accept('for','every') or self.accept('for','all'):
            v=self.var();self.need('in');d=self.domain();self.need(':');a=T.forall(v,d,self.expr())
        elif self.accept('there','exists'):
            v=self.var();self.need('in');d=self.domain();self.need(':');a=T.exists(v,d,self.expr())
        elif self.accept('count','of'):
            v=self.var();self.need('in');d=self.domain();self.need('satisfying');a=T.count(v,d,self.group())
        elif self.accept('sum','of'):
            # aggregate expression in parentheses avoids ambiguous binder scoping
            a=self.group();self.need('over');v=self.var();self.need('in');d=self.domain();a=T.total(v,d,a)
        elif self.accept('not'):a=~self.expr(3)
        elif self.accept('-'):a=-self.expr(6)
        elif self.accept('('):
            a=self.expr();self.need(')')
        elif self.accept('true'):a=T.wrap(True)
        elif self.accept('false'):a=T.wrap(False)
        elif self.peek() in ('abs','card'):
            op=self.take();self.need('(');a=self.expr();self.need(')');a=T.Node(op,a)
        elif self.peek().isdigit():
            z=self.take()
            if len(z)>15:raise StatementError('integer literal cap')
            a=T.wrap(int(z))
        else:a=self.var()
        while True:
            if self.accept('['):
                i=self.expr();self.need(']');a=a[i];continue
            if minbp<=3 and self.accept('has','remainder'):
                r=self.expr(6);self.need('mod');m=self.expr(6);a=(a%m)==r;continue
            if minbp<=3 and self.accept('is','divisible','by'):
                a=(a%self.expr(6))==0;continue
            op=self.peek();bp=BP.get(op,-1)
            if bp<minbp:break
            self.take();b=self.expr(bp+(op not in ('^','**')))
            a=T.Node(OPS[op],b,a) if op in ('>','>=') else T.Node(OPS[op],a,b)
        return a
    def group(self):
        self.need('(');z=self.expr();self.need(')');return z
    def statement(self):
        if self.accept('how','many') or self.accept('count'):
            if self.accept('integers'):
                v=self.var();self.need('from');lo=self.expr();self.need('to');d=T.integers(lo,self.expr())
            elif self.accept('real','numbers'):
                v=self.var();self.need('from');lo=self.expr();self.need('to');d=T.reals(lo,self.expr())
            else:v=self.var();self.need('in');d=self.domain()
            t=T.count(v,d,self.condition(True))
        elif self.accept('find','the'):
            op=self.take()
            if op not in ('maximum','minimum'):raise StatementError('not an admitted objective')
            self.need('of');score=self.expr();self.need('over');v=self.var();self.need('in');d=self.domain();t=getattr(T,op)(v,d,score,self.condition(True))
        elif self.accept('is','it','true','that'):t=self.expr()
        elif self.accept('does','there','exist'):
            v=self.var();self.need('in');d=self.domain();t=T.exists(v,d,self.condition())
        elif self.accept('calculate'):t=self.expr()
        else:raise StatementError('unrecognised question form')
        if self.peek() in ('.','?'):self.take()
        if self.peek():raise StatementError('unparsed suffix near '+repr(self.peek()))
        if T.free_vars(t):raise StatementError('unbound variables: '+','.join(sorted(T.free_vars(t))))
        R.encode(t);return t
def parse(text):
    try:return Reader(text).statement()
    except RecursionError as e:raise StatementError('nesting cap') from e
