from core import *
q=load('sets.json')
bundle={k:q[k] for k in ['D','expr','group']}
bundle['tree']=load('sets_law.json')['tree']
Path('V57_Operation_Lab.html').write_text(Path('template.html').read_text().replace('/*DATA*/',json.dumps(bundle,separators=(',',':'))))
