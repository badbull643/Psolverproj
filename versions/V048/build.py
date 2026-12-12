from pathlib import Path
p=Path('page.html').read_text()
for key in ('core','input'):p=p.replace('/*'+key.upper()+'*/',Path(key+'.js').read_text())
Path('Shape_Decision_Lab_V48.html').write_text(p)
