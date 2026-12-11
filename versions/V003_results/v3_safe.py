"""V3-safe-1: fixed-batching logit adapter; original V3 tasks and search policies unchanged."""
import argparse, hashlib, heapq, itertools, json, math, os, random, sys, time
from pathlib import Path
ROOT=Path(__file__).resolve().parent
ARMS=('A','B','C','D','E')

def parity(x): return x.bit_count() & 1

def value(bits): return sum(int(b)<<i for i,b in enumerate(bits))

def valid(t, bits):
    return len(bits)==t['n'] and all(b in (0,1) for b in bits) and sum(bits)<=t['k'] and all(parity(value(bits)&m)==r for m,r in t['rows'])

def assess(t,bits):
    """Necessary conditions; returns independently replayable obstruction or UNKNOWN, and weight lower bound."""
    n=t['n']; j=len(bits); x=value(bits); weight=sum(bits); basis={}; odd=[]
    if weight>t['k']: return {'kind':'weight'},weight
    for i,(m,r) in enumerate(t['rows']):
        a=m>>j; b=r^parity(m&x); origin=1<<i
        if b and a: odd.append((a,i))
        while a:
            p=a.bit_length()-1
            if p not in basis:
                basis[p]=(a,b,origin);break
            z,y,o=basis[p];a^=z;b^=y;origin^=o
        if not a and b: return {'kind':'parity','rows':origin},weight
    used=0; dis=[]
    for a,i in sorted(odd,key=lambda z:(z[0].bit_count(),z[1])):
        if not (used&a): used|=a;dis.append(i)
    lb=weight+len(dis)
    if lb>t['k']: return {'kind':'disjoint','rows':dis},lb
    return None,lb

def replay(t,bits,c):
    j=len(bits);x=value(bits)
    if c['kind']=='weight': return sum(bits)>t['k']
    if c['kind']=='parity':
        m=r=0; ids=c['rows'];
        if not 0<ids<1<<len(t['rows']): return False
        for i,(a,b) in enumerate(t['rows']):
            if ids>>i&1:m^=a;r^=b
        return m>>j==0 and parity(m&x)!=r
    if c['kind']=='disjoint':
        u=0
        for i in c['rows']:
            if not 0<=i<len(t['rows']):return False
            a,b=t['rows'][i];m=a>>j
            if not m or u&m or not (b^parity(a&x)):return False
            u|=m
        return sum(bits)+len(c['rows'])>t['k']
    return False

def prompt(t):
    # Linear invariant I(x)=c dot x over GF(2); move masks are row=0, last row target=1.
    def fmt(m): return ''.join(str((m>>j)&1) for j in range(t['n']))
    return ('<|im_start|>system\nYou solve finite Boolean mathematics problems. Follow the answer format exactly.<|im_end|>\n'
            '<|im_start|>user\nFind a sparse invariant for a Boolean XOR translation system. '
            f'There are {t["n"]} coordinates. Select coefficients c in the order shown, with at most {t["k"]} ones. '
            'For each allowed flip mask, the parity of the selected overlapping coordinates must be 0. '
            'For the source-to-target difference mask, this parity must be 1. '
            'Masks are written left to right in coefficient order.\nAllowed flips:\n'+ '\n'.join(fmt(m) for m,r in t['rows'] if r==0)+
            '\nTarget difference: '+fmt(t['rows'][-1][0])+f'\nAnswer with exactly {t["n"]} consecutive binary digits, no spaces, no explanation.\n<|im_end|>\n<|im_start|>assistant\n')

class Toy:
    """Not an LLM: deliberately repeat-biased or neutral proposal distribution."""
    def __init__(self,mode):self.mode=mode
    def start(self,t):self.t=t;self.forward=0;self.prefill=0
    def score(self,bits):
        self.forward+=1
        if self.mode=='neutral':return (0.,0.)
        # Repeated attraction to a fixed cheap-to-describe candidate (not derived from answer).
        return (2.2,0.) if len(bits)%4!=0 else (0.,2.2)

class Local:
    """Raw logits from llama.cpp; no /api/generate or repeated chat calls."""
    def __init__(self,path,gpu,fresh=False):
        self.fresh=fresh
        import llama_cpp
        if gpu!=0 and hasattr(llama_cpp,'llama_supports_gpu_offload') and not llama_cpp.llama_supports_gpu_offload():
            raise RuntimeError('Installed llama-cpp-python build does not support GPU offload. Install compatible GPU wheel or explicitly use --gpu-layers 0.')
        self.lib=llama_cpp;self.llm=llama_cpp.Llama(model_path=str(path),n_gpu_layers=gpu,n_ctx=1024,n_batch=256,logits_all=False,verbose=False)
        self.ids=[]
        for bit in (b'0',b'1'):
            z=self.llm.tokenize(bit,add_bos=False,special=False)
            if len(z)!=1 or self.llm.detokenize(z)!=bit:raise RuntimeError('Each digit must be one exact token.')
            self.ids.append(z[0])
        if len(set(self.ids))!=2:raise RuntimeError('Digits must have distinct token IDs')
        for bits in ((0,1,0,1),(1,1,0,0)):
            if self.llm.detokenize([self.ids[b] for b in bits])!=''.join(map(str,bits)).encode():raise RuntimeError('Digit concatenation mismatch')
    def start(self,t):
        self.base=self.llm.tokenize(prompt(t).encode(),add_bos=False,special=True)
        if len(self.base)+t['n']>=1024:raise RuntimeError('Prompt exceeds context')
        self.llm.reset();self.current=[];self.forward=0;self.prefill=0
    def score(self,bits):
        wanted=self.base+[self.ids[b] for b in bits]
        # Make the batching of every token independent of how the prefix was reached.
        # Fixed prompt prefill, followed by single-token evaluations (including the
        # last prompt token). In fresh mode no cached prefix survives between queries.
        cut=len(self.base)-1
        common=0
        if not self.fresh:
            for a,b in zip(self.current,wanted[:-1]):
                if a!=b:break
                common+=1
        if common<cut or self.fresh:
            self.llm.reset()
            if cut:
                self.llm.eval(wanted[:cut])
                self.forward+=cut;self.prefill+=cut
            common=cut
        self.llm.n_tokens=common
        for i in range(common,len(wanted)):
            self.llm.eval([wanted[i]])
            self.forward+=1;self.prefill+=int(i<len(self.base))
        if self.llm.n_tokens!=len(wanted):raise RuntimeError('Unexpected evaluated token count')
        self.current=wanted
        ptr=self.lib.llama_get_logits_ith(self.llm.ctx,-1)
        if not ptr:raise RuntimeError('No next-token logits returned')
        z=tuple(float(ptr[i]) for i in self.ids)
        if not all(math.isfinite(a) for a in z):raise RuntimeError('Non-finite logits')
        return z


def check_backend(model,tasks):
    """Compare repeat visits against the same fixed-batching fresh replay."""
    tol=0.05
    worst=0.
    requested=model.fresh
    try:
        for t in tasks:
            model.start(t)
            path=[(),(0,),(0,1),(0,1,0),(1,),(1,0),(0,1),(),(0,),(1,0)]
            seen=[(p,model.score(p)) for p in path]
            model.fresh=True
            ref={}
            for p,z in seen:
                if p not in ref:ref[p]=model.score(p)
                delta=max(abs(a-b) for a,b in zip(z,ref[p]))
                worst=max(worst,delta)
                print(f"{t['id']} prefix {''.join(map(str,p)) or '<root>'}: logits={z}, fresh={ref[p]}, max diff={delta:.6f}",flush=True)
            model.fresh=requested
        print(f'Largest logit difference: {worst:.6f} (limit {tol})',flush=True)
        if worst>tol:
            raise RuntimeError('Cache consistency check failed; do not run. '+('Fresh replay was inconsistent too.' if requested else 'Try preflight --fresh and send the output.'))
        print('Preflight OK. digit tokens:',model.ids,'mode:', 'fresh' if requested else 'stable-cache',flush=True)
    finally:
        model.fresh=requested

def pick(logits, choices, rng):
    if len(choices)==1:return choices[0]
    a,b=choices; d=max(-700,min(700,logits[b]-logits[a]));p=1/(1+math.exp(d))
    return a if rng.random()<p else b

def run_one(t,arm,backend,seed,budget):
    rng=random.Random(seed);backend.start(t);start=time.perf_counter_ns();engine_ns=0;model_ns=0
    stack=[()];heap=[(0.,(),0.)];trace=[];seen=set();calls=0;leaves=0;duplicates=0;pruned=0;deadends=0;answer=None
    # Stack is a DFS frontier of unexpanded prefixes; A alone restarts instead.
    while (heap if arm=='E' else stack):
        if arm=='E': _,p,g=heapq.heappop(heap)
        else:p=stack.pop()
        if len(p)==t['n']:
            tick=time.perf_counter_ns();ok=valid(t,p);engine_ns+=time.perf_counter_ns()-tick
            leaves+=1;duplicates+=p in seen;seen.add(p);trace.append({'leaf':list(p),'valid':ok})
            if ok:answer=list(p);break
            if arm=='A':stack=[()]
            continue
        if calls>=budget:break
        choices=[0,1];bounds={};excluded={}
        tick=time.perf_counter_ns()
        if arm in ('C','D','E','S'):
            choices=[]
            for b in (0,1):
                cert,lb=assess(t,p+(b,));bounds[b]=lb
                if cert is not None:
                    if not replay(t,p+(b,),cert):raise AssertionError('Bad exclusion certificate')
                    excluded[b]=cert;pruned+=1
                else:choices.append(b)
        engine_ns+=time.perf_counter_ns()-tick
        if not choices:
            deadends+=1;trace.append({'prefix':list(p),'excluded':excluded,'chosen':None});continue
        tick=time.perf_counter_ns();raw=backend.score(p);model_ns+=time.perf_counter_ns()-tick;calls+=1
        scores=list(raw)
        if arm in ('D','E','S'):
            for b in choices:scores[b]-=1.5*bounds[b]
        if arm=='E':
            peak=max(raw);normal=peak+math.log(sum(math.exp(z-peak) for z in raw));queued=[]
            for b in choices:
                child=p+(b,);cost=g+normal-raw[b];priority=cost+1.5*bounds[b]-1.5*len(child)
                heapq.heappush(heap,(priority,child,cost));queued.append({'bit':b,'priority':priority})
            trace.append({'prefix':list(p),'logits':list(raw),'excluded':excluded,'queued':queued,'remaining_frontier':len(heap)})
            continue
        b=pick(scores,choices,rng)
        trace.append({'prefix':list(p),'logits':list(raw),'scores':scores,'excluded':excluded,'chosen':b,'remaining_frontier':len(stack)})
        if arm!='A':
            for a in choices:
                if a!=b:stack.append(p+(a,))
        stack.append(p+(b,))
    return {'task':t['id'],'arm':arm,'seed':seed,'decision_budget':budget,'success':answer is not None,'answer':answer,'decisions':calls,'backend_eval_tokens':backend.forward,'prompt_eval_tokens':backend.prefill,'full_candidates':leaves,'duplicate_candidates':duplicates,'pruned_children':pruned,'dead_ends':deadends,'engine_ns':engine_ns,'model_ns':model_ns,'wall_ns':time.perf_counter_ns()-start,'trace':trace}

def sha(path):
    h=hashlib.sha256()
    with open(path,'rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
    return h.hexdigest()

def protocol():
    p=ROOT/'protocol.json';expected=(ROOT/'PROTOCOL.sha256').read_text().split()[0]
    if sha(p)!=expected:raise RuntimeError('Protocol hash mismatch')
    return json.loads(p.read_text())

def locate():
    base=Path(os.environ.get('OLLAMA_MODELS',str(Path.home()/'.ollama'/'models')))
    manifest=base/'manifests'/'registry.ollama.ai'/'library'/'qwen2.5'/'7b'
    obj=json.loads(manifest.read_text())
    layer=next(x for x in obj['layers'] if x['mediaType']=='application/vnd.ollama.image.model')
    path=base/'blobs'/layer['digest'].replace(':','-')
    if not path.is_file():raise FileNotFoundError(path)
    return path

def summary(rows):
    out={}
    for r in rows:
        d=out.setdefault(r['arm'],{'runs':0,'solved':0,'decisions':0,'duplicates':0,'pruned':0,'wall_ns':0,'engine_ns':0,'model_ns':0,'backend_eval_tokens':0,'prompt_eval_tokens':0})
        d['runs']+=1;d['solved']+=r['success']
        for dest,src in [('decisions','decisions'),('duplicates','duplicate_candidates'),('pruned','pruned_children'),('wall_ns','wall_ns'),('engine_ns','engine_ns'),('model_ns','model_ns'),('backend_eval_tokens','backend_eval_tokens'),('prompt_eval_tokens','prompt_eval_tokens')]:d[dest]+=r[src]
    return out

def local_run(a):
    pr=protocol();path=Path(a.model) if a.model else locate();digest=sha(path)
    if path.name.startswith('sha256-') and path.name[7:]!=digest:raise RuntimeError('Ollama blob digest mismatch')
    if a.command=='locate':print(path);print('GGUF SHA256:',digest);return
    # Compare across arms on this exact file, not across V2 runtimes.
    model=Local(path,a.gpu_layers,a.fresh)
    check_backend(model,pr['tasks'])
    if a.command=='preflight':return
    meta={'gguf_sha256':digest,'backend_version':model.lib.__version__,'evaluation_mode':'fresh' if a.fresh else 'stable-cache','adapter_revision':'v3-safe-1','gpu_layers_requested':a.gpu_layers,'protocol_sha256':sha(ROOT/'protocol.json'),'runner_sha256':sha(Path(__file__)),'token_ids':model.ids,'model_path':str(path.resolve()),'python':sys.version,'platform':sys.platform}
    f=ROOT/'v3_local_generations.jsonl';mf=ROOT/'v3_local_manifest.json';tasks={t['id']:t for t in pr['tasks']};rows=[]
    if mf.exists():
        if json.loads(mf.read_text())!=meta:raise RuntimeError('Run configuration changed. Use a new folder.')
    else:
        if f.exists():raise RuntimeError('Log without manifest')
        mf.write_text(json.dumps(meta,indent=2))
    if f.exists():
        for line in f.read_text().splitlines():rows.append(json.loads(line))
    # Check completed rows against frozen schedule, and verify successful certificates.
    for r,spec in zip(rows,pr['schedule']):
        if any(r[k]!=spec[k] for k in ('task','arm','seed')) or r['decision_budget']!=pr['budget'] or not 0<=r['decisions']<=pr['budget']:raise RuntimeError('Saved schedule mismatch')
        if r['success'] and not valid(tasks[r['task']],r['answer']):raise RuntimeError('Saved certificate invalid')
    if len(rows)>len(pr['schedule']):raise RuntimeError('Unexpected log length')
    for spec in pr['schedule'][len(rows):]:
        r=run_one(tasks[spec['task']],spec['arm'],model,spec['seed'],pr['budget'])
        with f.open('a',encoding='utf8') as h:h.write(json.dumps(r)+'\n');h.flush();os.fsync(h.fileno())
        rows.append(r);print(r['task'],r['arm'],'PASS' if r['success'] else 'UNKNOWN',r['decisions'],'decisions',flush=True)
    (ROOT/'v3_local_summary.json').write_text(json.dumps(summary(rows),indent=2))
    print(json.dumps(summary(rows),indent=2))

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('command',choices=['locate','preflight','run','selftest','solver']);ap.add_argument('--fresh',action='store_true',help='Rebuild the entire prefix for each logit query (slower).');ap.add_argument('--model');ap.add_argument('--gpu-layers',type=int,default=-1);a=ap.parse_args()
    if a.command=='selftest':from test_v3 import test;test()
    elif a.command=='solver':
        from test_v3 import all_solutions
        out=[]
        for t in protocol()['tasks']:
            start=time.perf_counter_ns();sols=all_solutions(t);wall=time.perf_counter_ns()-start
            row=run_one(t,'S',Toy('neutral'),22601+int(t['id'][1:]),protocol()['budget'])
            out.append({'task':t['id'],'exact_solutions':len(sols),'exact_wall_ns':wall,'exact_answer':sols[0] if sols else None,'uniform_guided':row})
        (ROOT/'v3_local_solver.json').write_text(json.dumps(out,indent=2));print(json.dumps([{k:v for k,v in x.items() if k!='uniform_guided'} for x in out],indent=2))
    else:local_run(a)
