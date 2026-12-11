"""V5: compositional monomial generation, exact incremental invariant synthesis."""
import argparse,hashlib,json,math,os,random,sys,time
from pathlib import Path
from engine import Engine,allowed,priors,structural,dictionary,poly,term,verify,endpoint,val,ObstructionPrior
ROOT=Path(__file__).resolve().parent

def sha(p):
    h=hashlib.sha256()
    with Path(p).open('rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
    return h.hexdigest()

def protocol():
    p=ROOT/'protocol.json'
    if sha(p)!=(ROOT/'PROTOCOL.sha256').read_text().split()[0]:raise RuntimeError('Protocol digest mismatch')
    return json.loads(p.read_text())

def locate():
    base=Path(os.environ.get('OLLAMA_MODELS',str(Path.home()/'.ollama'/'models')))
    m=json.loads((base/'manifests'/'registry.ollama.ai'/'library'/'qwen2.5'/'7b').read_text())
    layer=next(x for x in m['layers'] if x['mediaType']=='application/vnd.ollama.image.model')
    return base/'blobs'/layer['digest'].replace(':','-')

def prompt(t,blind):
    a=['<|im_start|>system\nYou are discovering Boolean polynomial invariants. Propose monomials for an exact algebra engine. Use only alphabetically ordered variable letters followed by a period. For example ac. is a product of a and c. A sum of monomials can be conserved even if none individually is conserved. The engine automatically finds XOR combinations of the features you propose, checks all rules, and stops if a conserved combination separates the two states. Try to infer the useful terms from the rules. Do not repeat features.\n<|im_end|>\n<|im_start|>user\n']
    a.append('Variables: '+', '.join(chr(97+i) for i in range(t['n']))+'. All are bits. + is XOR, juxtaposition is AND. All assignments within each rule happen simultaneously; unlisted variables are unchanged. Rules may be applied in any order.\n')
    for j,r in enumerate(t['rules'],1):a.append(f'Rule {j}: '+ '; '.join(chr(97+int(i))+' := '+poly(p) for i,p in sorted(r.items(),key=lambda kv:int(kv[0])))+'\n')
    for k in ('start','target'):
        a.append(k.capitalize()+' ones: '+(', '.join(chr(97+i) for i in range(t['n']) if t[k]>>i&1) or '(none)')+'; other bits zero.\n')
    a.append(f'Propose distinct nonconstant monomials with at most {t["degree"]} letters, in increasing alphabetical order. Up to 16 proposals. Need a conserved XOR that differs on start and target. There may be no such invariant. ')
    a.append('No feedback until the end.' if blind else 'After each proposal the engine will report exact residual terms and any new conserved relation. Residual (rule, monomial) terms must cancel in pairs across an XOR of features.')
    a.append('\n<|im_end|>\n<|im_start|>assistant\nFeature: ')
    return ''.join(a)

def receipt(e):
    if e['kind']=='duplicate':return '\nResult: duplicate feature, no new knowledge.\nFeature: '
    if e['kind'] in ('lemma','separator'):
        return '\nResult: conserved '+poly(e['relation'])+('; separates endpoints.' if e['kind']=='separator' else '; same endpoint values.')+'\nFeature: '
    r=', '.join(f'R{j+1}:{term(m)}' for j,m in e['residual_sample']) or 'none'
    return f'\nResult: {e["residual_size"]} nonzero rule-term residuals ({r}); rank {e["rank"]}, no new conserved relation.\nFeature: '

def pick(scores,choices,rng):
    if len(choices)==1:return choices[0]
    m=max(scores[i] for i in choices);w=[math.exp(scores[i]-m) for i in choices];x=rng.random()*sum(w)
    for i,v in zip(choices,w):
        x-=v
        if x<0:return i
    return choices[-1]

class Local:
    alphabet='abcdefghijklmnopqrstuvwx.'
    def __init__(self,path,gpu,fresh):
        import llama_cpp
        self.lib=llama_cpp;self.fresh=fresh
        if gpu!=0 and hasattr(llama_cpp,'llama_supports_gpu_offload') and not llama_cpp.llama_supports_gpu_offload():raise RuntimeError('GPU backend unavailable')
        self.llm=llama_cpp.Llama(model_path=str(path),n_gpu_layers=gpu,n_ctx=4096,n_batch=256,logits_all=False,verbose=False)
        self.ids=[]
        for ch in self.alphabet:
            b=ch.encode();ids=self.llm.tokenize(b,add_bos=False,special=False)
            if len(ids)!=1 or self.llm.detokenize(ids)!=b:raise RuntimeError('Character not a single exact token: '+ch)
            self.ids.append(ids[0])
        if len(set(self.ids))!=len(self.ids):raise RuntimeError('Non-distinct token IDs')
    def start(self,t,blind):
        self.n=t['n'];self.chunks=[self.llm.tokenize(prompt(t,blind).encode(),add_bos=False,special=True)];self.done=0;self.forward=0;self.prefill=0;self.llm.reset()
    def append(self,a,text=''):
        self.chunks.append([self.ids[24 if a==self.n else a]]+(self.llm.tokenize(text.encode(),add_bos=False,special=False) if text else []))
    def score(self):
        if sum(map(len,self.chunks))>=4096:raise RuntimeError('Context limit: no truncation')
        if self.fresh:self.llm.reset();self.done=0
        while self.done<len(self.chunks):
            ids=self.chunks[self.done];self.llm.eval(ids);self.forward+=len(ids);self.prefill+=len(ids) if self.done==0 else 0;self.done+=1
        ptr=self.lib.llama_get_logits_ith(self.llm.ctx,-1)
        if not ptr:raise RuntimeError('Missing logits')
        z=[float(ptr[i]) for i in self.ids[:self.n]+[self.ids[-1]]]
        if not all(math.isfinite(v) for v in z):raise RuntimeError('Nonfinite logits')
        return z

class Toy:
    def __init__(self,mode):self.mode=mode
    def start(self,t,blind):self.n=t['n'];self.forward=self.prefill=0;self.prev=[];self.cur=[]
    def append(self,a,text=''):
        if a==self.n:self.prev=self.cur;self.cur=[]
        else:self.cur.append(a)
    def score(self):
        self.forward+=1;z=[0.]*(self.n+1)
        if self.mode=='repeat':
            nexta=self.prev[len(self.cur)] if len(self.cur)<len(self.prev) else self.n
            if not self.prev:nexta=0 if not self.cur else self.n
            z[nexta]=4.
        return z

def run_one(t,arm,seed,pr,backend=None):
    rng=random.Random(seed);st=Engine(t);trace=[];proposals=[];queries=forced=0;engine_ns=model_ns=0;start=time.perf_counter_ns();n=t['n'];budget=pr['budget'];w=pr['heuristic_weight'];bonus=structural(t) if arm in ('D','H','S') else {};mask=arm in ('C','D','E','H','R','U','S');dynamic=ObstructionPrior(t,st.F) if arm in ('E','R') else None
    if backend:backend.start(t,arm=='A')
    if arm=='S':
        # Same 16 submitted-feature cap; structural priority uses public rule syntax only.
        candidates=sorted(dictionary(t),key=lambda m:(-bonus.get(m,0),m.bit_count(),m))
        for m in candidates[:budget]:
            if st.certificate:break
            tick=time.perf_counter_ns();st.add(m);engine_ns+=time.perf_counter_ns()-tick;proposals.append(m)
    else:
        for _ in range(budget):
            if st.certificate:break
            p=0
            while True:
                tick=time.perf_counter_ns();seen=st.seen if mask else set();choices=allowed(t,p,seen)
                if not choices:raise RuntimeError('Grammar unexpectedly empty')
                h=priors(t,p,seen,dynamic.bonus() if dynamic else bonus,choices) if arm in ('D','E','H','R') else {};engine_ns+=time.perf_counter_ns()-tick
                raw=None;z=None
                if len(choices)==1:
                    a=choices[0];forced+=1
                else:
                    if backend:
                        tick=time.perf_counter_ns();raw=backend.score();model_ns+=time.perf_counter_ns()-tick;queries+=1
                    z=list(raw) if raw is not None else [0.]*(n+1)
                    for i,v in h.items():z[i]+=w*math.log(v)
                    a=pick(z,choices,rng)
                trace.append(dict(prefix=p,action=a,allowed=choices,raw=raw,prior=h,scores=z))
                if a==n:
                    tick=time.perf_counter_ns();e=st.add(p)
                    if dynamic and not st.certificate:dynamic.observe(e)
                    engine_ns+=time.perf_counter_ns()-tick;proposals.append(p)
                    if backend:backend.append(a,'\nFeature: ' if arm=='A' else receipt(e))
                    break
                p|=1<<a
                if backend:backend.append(a)
    if st.certificate and not verify(t,st.certificate):raise RuntimeError('Final proof rejected')
    return dict(task=t['id'],arm=arm,seed=seed,budget=budget,proposals=proposals,trace=trace,events=st.events,certificate=st.certificate,status='separated' if st.certificate else 'unknown',duplicates=len(proposals)-len(st.seen),model_queries=queries,forced=forced,backend_eval_tokens=backend.forward if backend else 0,prompt_eval_tokens=backend.prefill if backend else 0,engine_ns=engine_ns,model_ns=model_ns,wall_ns=time.perf_counter_ns()-start,**st.work(),**(dynamic.work() if dynamic else dict(reverse_rows=0,reverse_candidates=0,reverse_product_pairs=0)))

def summarize(rows):
    out={}
    for r in rows:
        d=out.setdefault(r['arm'],dict(runs=0,separated=0,unknown=0,proposals=0,duplicates=0,model_queries=0,forced=0,columns=0,residual_terms=0,eliminations=0,xor_term_work=0,reverse_rows=0,reverse_candidates=0,reverse_product_pairs=0,lemmas=0,backend_eval_tokens=0,prompt_eval_tokens=0,engine_ns=0,model_ns=0,wall_ns=0))
        d['runs']+=1;d[r['status']]+=1;d['proposals']+=len(r['proposals'])
        for k in ('duplicates','model_queries','forced','columns','residual_terms','eliminations','xor_term_work','reverse_rows','reverse_candidates','reverse_product_pairs','lemmas','backend_eval_tokens','prompt_eval_tokens','engine_ns','model_ns','wall_ns'):d[k]+=r[k]
    return out

def full_search(t,pr,order='degree'):
    start=time.perf_counter_ns();st=Engine(t);pool=structural(t)
    seq=dictionary(t)
    if order=='structural':seq=iter(sorted(seq,key=lambda m:(-pool.get(m,0),m.bit_count(),m)))
    status='no-separator-in-dictionary'
    for m in seq:
        if st.columns>=pr['full_column_cap'] or st.xor_term_work>=pr['full_work_cap']:
            status='resource-cap';break
        st.add(m,detail=False)
        if st.certificate:status='separated';break
    return dict(task=t['id'],order=order,status=status,certificate=st.certificate,wall_ns=time.perf_counter_ns()-start,**st.work())

def solver(pr):
    rows=[];refs=[]
    for t in pr['tasks']:
        print('Symbolic baselines:',t['id'],flush=True)
        refs.extend(full_search(t,pr,o) for o in ('degree','structural'))
        rows.append(run_one(t,'S',51000,pr))
        for a in ('U','H','R'):
            for seed in pr['planner_seeds']:rows.append(run_one(t,a,seed,pr))
    return dict(full=refs,planner_summary=summarize(rows),planner_runs=[{k:v for k,v in r.items() if k!='trace'} for r in rows])

def backend_check(model,pr):
    mode=model.fresh;worst=0.;maxctx=0
    try:
        for t in (pr['tasks'][0],pr['tasks'][-1]):
            for blind in (True,False):
                model.fresh=mode;model.start(t,blind);st=Engine(t)
                for a,text in [(None,''),(0,''),(1,''),(t['n'],'\nFeature: ' if blind else receipt(st.add(3))),(2,'')]:
                    if a is not None:model.append(a,text)
                    model.fresh=mode;z=model.score();model.fresh=True;q=model.score();model.fresh=mode
                    worst=max(worst,max(abs(x-y) for x,y in zip(z,q)));maxctx=max(maxctx,sum(map(len,model.chunks)))
        print(f'Preflight max logit difference {worst:.6f}; limit 0.05; max tested context {maxctx}; tokens {model.ids}',flush=True)
        if worst>0.05:raise RuntimeError('Logits inconsistent; use --fresh in a new run directory' if not mode else 'Fresh logits inconsistent')
    finally:model.fresh=mode
    return worst

def normalize(x):return json.loads(json.dumps(x))

def validate_saved(rows,pr):
    if len(rows)>len(pr['schedule']):raise RuntimeError('Extra records')
    ts={t['id']:t for t in pr['tasks']}
    for r,s in zip(rows,pr['schedule']):
        if any(r[k]!=s[k] for k in ('task','arm','seed')) or r['budget']!=pr['budget']:raise RuntimeError('Schedule mismatch')
        class Recorded:
            def start(self,t,blind):self.forward=self.prefill=0;self.z=iter(x['raw'] for x in r['trace'] if x['raw'] is not None)
            def score(self):return next(self.z)
            def append(self,a,text=''):pass
        q=normalize(run_one(ts[r['task']],r['arm'],r['seed'],pr,Recorded()))
        for k in ('proposals','trace','events','certificate','status','duplicates','model_queries','forced','columns','residual_terms','eliminations','xor_term_work','rank','lemmas','reverse_rows','reverse_candidates','reverse_product_pairs'):
            if q[k]!=r[k]:raise RuntimeError('Trace mismatch '+r['task']+' '+r['arm']+' '+k)

def local_run(a,pr):
    path=Path(a.model) if a.model else locate();digest=sha(path)
    if digest!=pr['expected_gguf']:raise RuntimeError('Model fingerprint differs from frozen V3/V4 model')
    model=Local(path,a.gpu_layers,a.fresh);worst=backend_check(model,pr)
    if a.command=='preflight':return
    (ROOT/'v5_local_preflight.json').write_text(json.dumps({'max_abs_logit_difference':worst,'limit':0.05,'mode':'fresh' if a.fresh else 'stable-cache'},indent=2))
    meta=dict(protocol_version=pr['version'],gguf_sha256=digest,backend_version=model.lib.__version__,evaluation_mode='fresh' if a.fresh else 'stable-cache',gpu_layers_requested=a.gpu_layers,protocol_sha256=sha(ROOT/'protocol.json'),runner_sha256=sha(ROOT/'v5.py'),engine_sha256=sha(ROOT/'engine.py'),token_ids=dict(zip(model.alphabet,model.ids)),python=sys.version,platform=sys.platform,n_ctx=4096)
    mf=ROOT/'v5_local_manifest.json';f=ROOT/'v5_local_generations.jsonl'
    if mf.exists():
        if json.loads(mf.read_text())!=meta:raise RuntimeError('Changed run configuration; use a new extracted folder')
    else:
        if f.exists():raise RuntimeError('Log without manifest')
        mf.write_text(json.dumps(meta,indent=2))
    rows=[json.loads(l) for l in f.read_text().splitlines()] if f.exists() else [];validate_saved(rows,pr);tasks={t['id']:t for t in pr['tasks']}
    for s in pr['schedule'][len(rows):]:
        r=run_one(tasks[s['task']],s['arm'],s['seed'],pr,model)
        with f.open('a',encoding='utf8') as h:h.write(json.dumps(r)+'\n');h.flush();os.fsync(h.fileno())
        rows.append(normalize(r));(ROOT/'v5_local_summary.json').write_text(json.dumps(summarize(rows),indent=2));print(r['task'],r['arm'],r['status'],len(r['proposals']),'features',r['model_queries'],'queries',flush=True)
    (ROOT/'v5_local_summary.json').write_text(json.dumps(summarize(rows),indent=2));print(json.dumps(summarize(rows),indent=2))

def main():
    p=argparse.ArgumentParser();p.add_argument('command',choices=['selftest','solver','preflight','run','offline']);p.add_argument('--model');p.add_argument('--gpu-layers',type=int,default=-1);p.add_argument('--fresh',action='store_true');a=p.parse_args();pr=protocol()
    if a.command=='selftest':from test_v5 import test;test()
    elif a.command=='solver':
        r=solver(pr);(ROOT/'v5_local_solver.json').write_text(json.dumps(r,separators=(',',':')));print(json.dumps({k:r[k] for k in ('full','planner_summary')},indent=2))
    elif a.command=='offline':
        out={};rows=[]
        for mode in ('neutral','repeat'):
            q=[run_one(t,a,seed,pr,Toy(mode)) for t in pr['tasks'] for seed in range(10) for a in ('A','B','C','D','E')];out[mode]=summarize(q);rows.extend(dict(mode=mode,**{k:v for k,v in r.items() if k not in ('trace','events')}) for r in q)
        (ROOT/'offline_simulations.jsonl').write_text(''.join(json.dumps(r)+'\n' for r in rows));(ROOT/'offline_simulations_summary.json').write_text(json.dumps(out,indent=2));print(json.dumps(out,indent=2))
    else:local_run(a,pr)
if __name__=='__main__':main()
