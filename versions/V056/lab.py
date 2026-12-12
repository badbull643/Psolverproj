from language import *
from pathlib import Path
q=load('main.json');R=q['reps']
trees={'4':[[R[j],a,b] for (j,),_,a,b in q['cases']['canonical']['nodes']],
       '5':load('optimal_five.json'),'6':load('optimal_six.json')}
content=dict(R=R,T=trees)
Path('V56_Example_Lab.html').write_text(Path('template.html').read_text().replace('/*DATA*/',json.dumps(content,separators=(',',':'))))
