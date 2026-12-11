"""Optional Qwen diagnostic: two counterbalanced presentations per frozen decision.
No hidden viability labels or baseline scores are passed to the model.
"""
import argparse,hashlib,json,math,os,sys,time
from pathlib import Path
from engine import bits
ROOT=Path(__file__).resolve().parent

def sha(p):
    h=hashlib.sha256()
    with open(p,'rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
    return h.hexdigest()

def load():
    p=ROOT/'decision_protocol.json'
    if sha(p)!=(ROOT/'DECISIONS.sha256').read_text().split()[0]:raise RuntimeError('Decision protocol hash mismatch')
    return json.loads(p.read_text())

def locate():
    base=Path(os.environ.get('OLLAMA_MODELS',str(Path.home()/'.ollama'/'models')))
    m=json.loads((base/'manifests'/'registry.ollama.ai'/'library'/'qwen2.5'/'7b').read_text())
    layer=next(x for x in m['layers'] if x['mediaType']=='application/vnd.ollama.image.model')
    return base/'blobs'/layer['digest'].replace(':','-')

def prompt(d,order):
    def words(x):return '{'+','.join(str(i+1) for i in bits(x))+'}'
    a=['<|im_start|>system\nYou are selecting the next step in an exact mathematical search. Output one option digit only. A good option can be extended to a solution within the given budget.\n<|im_end|>\n<|im_start|>user\n']
    a.append('Each feature toggles the parity of a set of numbered equations. XOR the feature sets (symmetric difference). A subset of distinct available features must XOR exactly to the target set. No other features may be used.\n')
    a.append(f'Target equations currently odd: {words(d["residual"])}. At most {d["remaining"]} additional features may be selected, including the next choice.\nAvailable features:\n')
    for i in bits(d['available']):a.append(f'f{i+1}: {words(d["columns"][i])}\n')
    a.append('The engine has chosen a currently violated equation. At least one of these candidate features must be selected. Choose a candidate that can belong to a complete solution within the remaining budget. Options:\n')
    for j,i in enumerate(order):a.append(f'{j}: f{i+1} toggles {words(d["columns"][i])}\n')
    a.append('<|im_end|>\n<|im_start|>assistant\nChoice: ')
    return ''.join(a)

def evaluate(d,z):
    order=z['order'];logits=z['logits']
    if len(logits)!=len(order) or not all(math.isfinite(v) for v in logits):raise RuntimeError('Invalid logits')
    top=max(range(len(order)),key=lambda i:(logits[i],-order[i]));return order[top]

def summarize(rows,pr):
    table=[];groups={}
    for r in rows:groups.setdefault(r['id'],[]).append(r)
    for d in pr['records']:
        rr=groups.get(d['id'],[])
        if len(rr)!=2:continue
        picks=[evaluate(d,z) for z in rr];score={i:0. for i in d['orders'][0]};mass=[]
        for z in rr:
            m=max(z['logits']);w=[math.exp(x-m) for x in z['logits']];s=sum(w);mass.append(sum(v for i,v in zip(z['order'],w) if i in d['viable'])/s)
            for i,l in zip(z['order'],z['logits']):score[i]+=l-m-math.log(s)
        choice=max(score,key=lambda i:(score[i],-i))
        table.append(dict(id=d['id'],picks=picks,aggregated=choice,correct=choice in d['viable'],both_correct=all(i in d['viable'] for i in picks),consistent=picks[0]==picks[1],viable_probability=sum(mass)/2,gain_correct=d['gain'] in d['viable'],lookahead_correct=d['lookahead']['30000']['best'] in d['viable']))
    return dict(completed_presentations=len(rows),completed_decisions=len(table),aggregated_correct=sum(x['correct'] for x in table),both_correct=sum(x['both_correct'] for x in table),order_consistent=sum(x['consistent'] for x in table),gain_correct=sum(x['gain_correct'] for x in table),lookahead_correct=sum(x['lookahead_correct'] for x in table),mean_viable_probability=sum(x['viable_probability'] for x in table)/len(table) if table else None,model_eval_tokens=sum(x['eval_tokens'] for x in rows),model_wall_ns=sum(x['wall_ns'] for x in rows),decisions=table)

class Local:
    def __init__(self,path,gpu):
        import llama_cpp
        self.lib=llama_cpp
        if gpu!=0 and hasattr(llama_cpp,'llama_supports_gpu_offload') and not llama_cpp.llama_supports_gpu_offload():raise RuntimeError('GPU backend unavailable')
        self.llm=llama_cpp.Llama(model_path=str(path),n_gpu_layers=gpu,n_ctx=4096,n_batch=256,logits_all=False,verbose=False)
        self.ids=[]
        for i in range(8):
            b=str(i).encode();z=self.llm.tokenize(b,add_bos=False,special=False)
            if len(z)!=1 or self.llm.detokenize(z)!=b:raise RuntimeError('Digit is not one exact token')
            self.ids.append(z[0])
        if len(set(self.ids))!=8:raise RuntimeError('Duplicate token IDs')
    def score(self,p,n):
        start=time.perf_counter_ns();ids=self.llm.tokenize(p.encode(),add_bos=False,special=True)
        if len(ids)>=4096:raise RuntimeError('Prompt too long; no truncation')
        self.llm.reset();self.llm.eval(ids)
        ptr=self.lib.llama_get_logits_ith(self.llm.ctx,-1)
        if not ptr:raise RuntimeError('No logits')
        z=[float(ptr[i]) for i in self.ids[:n]]
        if not all(math.isfinite(x) for x in z):raise RuntimeError('Nonfinite logits')
        return z,len(ids),time.perf_counter_ns()-start

def schedule(pr):return [(d,o,order) for d in pr['records'] for o,order in enumerate(d['orders'])]

def check_rows(rows,pr):
    sch=schedule(pr)
    if len(rows)>len(sch):raise RuntimeError('Too many saved rows')
    for z,(d,o,order) in zip(rows,sch):
        p=prompt(d,order);digest=hashlib.sha256(p.encode()).hexdigest()
        if (z['id'],z['presentation'],z['order'],z['prompt_sha256'])!=(d['id'],o,order,digest):raise RuntimeError('Saved schedule/prompt mismatch')
        evaluate(d,z)

def selftest(pr):
    rows=[]
    for d,o,order in schedule(pr):
        p=prompt(d,order)
        # Test that changing grading labels does not change prompt.
        assert p==prompt(dict(d,viable=[],gain=None,lookahead={}),order)
        z=[float(i in d['viable']) for i in order]
        rows.append(dict(id=d['id'],presentation=o,order=order,prompt_sha256=hashlib.sha256(p.encode()).hexdigest(),logits=z,eval_tokens=0,wall_ns=0))
    check_rows(rows,pr);s=summarize(rows,pr);assert s['aggregated_correct']==len(pr['records']) and s['both_correct']==len(pr['records']);print('Synthetic ranking, counterbalancing, prompt-label separation and replay checks passed. No real model used.')

def main():
    ap=argparse.ArgumentParser();ap.add_argument('command',choices=['selftest','run','summary']);ap.add_argument('--model');ap.add_argument('--gpu-layers',type=int,default=-1);a=ap.parse_args();pr=load();f=ROOT/'v7_local_rankings.jsonl';mf=ROOT/'v7_local_manifest.json';out=ROOT/'v7_local_summary.json'
    if a.command=='selftest':selftest(pr);return
    rows=[json.loads(l) for l in f.read_text().splitlines()] if f.exists() else [];check_rows(rows,pr)
    if a.command=='summary':print(json.dumps(summarize(rows,pr),indent=2));return
    if len(rows)==len(schedule(pr)):
        out.write_text(json.dumps(summarize(rows,pr),indent=2));print('Frozen schedule already complete.');return
    path=Path(a.model) if a.model else locate();digest=sha(path)
    if digest!=pr['expected_gguf']:raise RuntimeError('Model fingerprint differs from V3–V5')
    model=Local(path,a.gpu_layers);meta=dict(gguf_sha256=digest,backend_version=model.lib.__version__,protocol_sha256=sha(ROOT/'decision_protocol.json'),runner_sha256=sha(Path(__file__)),engine_sha256=sha(ROOT/'engine.py'),gpu_layers=a.gpu_layers,token_ids=model.ids,evaluation_mode='reset-per-prompt',python=sys.version)
    if mf.exists():
        if json.loads(mf.read_text())!=meta:raise RuntimeError('Manifest mismatch; do not combine runs')
    else:
        if rows:raise RuntimeError('Log without manifest')
        mf.write_text(json.dumps(meta,indent=2))
    d,o,order=schedule(pr)[0];p=prompt(d,order);z,_,_=model.score(p,len(order));d2,o2,order2=schedule(pr)[-1];model.score(prompt(d2,order2),len(order2));q,_,_=model.score(p,len(order));err=max(abs(x-y) for x,y in zip(z,q));print('Preflight max raw logit difference:',err,flush=True)
    if err>0.05:raise RuntimeError('Reset/replay mismatch. Do not use results.')
    for d,o,order in schedule(pr)[len(rows):]:
        p=prompt(d,order);z,n,ns=model.score(p,len(order));r=dict(id=d['id'],presentation=o,order=order,prompt_sha256=hashlib.sha256(p.encode()).hexdigest(),logits=z,eval_tokens=n,wall_ns=ns)
        with f.open('a',encoding='utf8') as h:h.write(json.dumps(r)+'\n');h.flush();os.fsync(h.fileno())
        rows.append(r);out.write_text(json.dumps(summarize(rows,pr),indent=2));print(d['id'],o+1,'of 2',flush=True)
    print(json.dumps(summarize(rows,pr),indent=2))
if __name__=='__main__':main()
