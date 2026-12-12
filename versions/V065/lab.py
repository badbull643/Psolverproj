from pathlib import Path
import csv,json
p=Path(__file__).resolve().parent
def rows(name):
    with (p/(name+'.csv')).open() as f:return list(csv.DictReader(f))
def render():
    data={a['seed']:dict(t=a['trial'],family=a['family'],route=a['route'],form=a['plain_form'],arms={}) for a in rows('pathways')}
    for a in rows('costs'):
        data[a['seed']]['arms'][a['arm']]=[int(a['work']),a['answer'],*[int(a[k]) for k in ('signed','quadratic','checking')]]
    for a in rows('witness_bills'):data[a['seed']]['root']=int(a['root'])
    return (p/'view.tpl').read_text().replace('__DATA__',json.dumps(data,separators=(',',':')))
if __name__=='__main__':(p/'V65_Trial_Explorer.html').write_text(render())
