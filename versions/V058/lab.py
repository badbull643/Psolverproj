from core import *
data=load('compress.json')
Path('V58_Contradiction_Lab.html').write_text(Path('template.html').read_text().replace('/*DATA*/',json.dumps(data,separators=(',',':'))))
