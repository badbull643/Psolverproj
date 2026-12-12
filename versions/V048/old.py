import engine,json,time
for l in open('tasks.jsonl'):
 t=json.loads(l);f=bytes(map(int,t['f']))
 for mode in ['raw','dyn']:
  engine.idx.cache_clear()
  c,p,s,d=engine.solve(f,t['w'],mode)
  print(t['id'],mode,c,s['states'],s.get('found',0),d,flush=True)
