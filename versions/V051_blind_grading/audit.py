import zipfile,csv,io,hashlib,itertools,re,collections,sys
from pathlib import Path
p=Path(__file__).resolve().parent
data=p/'BLIND_V51.zip'
assert hashlib.sha256(data.read_bytes()).hexdigest()=='d8100298b66a8afbc377853cda35c95e253484dfa283886d6d62fd0a569e61eb'
Z=zipfile.ZipFile(data)
ids=[r['id'] for r in csv.DictReader(io.StringIO(Z.read('grades.csv').decode()))]
assert len(ids)==len(set(ids))==51 and len(Z.namelist())==53 and Z.testzip() is None
def case(n):
 key=ids[n-1]
 t,s=Z.read(key+'.txt').decode().split('\n\nRESPONSE\n')
 eq=[([int(x)-1 for x in re.findall(r'x([1-8])',row)],int(row[-1])) for row in t.splitlines()[1:]]
 assert len(eq)==5
 def fails(x):return [j+1 for j,(I,b) in enumerate(eq) if sum(int(x[i]) for i in I)%2!=b]
 sols=[v for v in map(''.join,itertools.product('01',repeat=8)) if not fails(v)]
 opt=min(x.count('1') for x in sols)
 best=[x for x in sols if x.count('1')==opt]
 return key,t,s,eq,fails,opt,best
def compact(s):
 s=re.sub(r'\\[()\[\]]|\\quad|\\,|\\;|\\left|\\right','',s)
 s=re.sub(r'x_\{?(\d)\}?',r'x\1',s)
 s=re.sub(r'(?:x[1-8]\s*=\s*[01]\s*,\s*){7}x8\s*=\s*[01]',lambda m: ''.join(re.findall(r'=\s*([01])',m[0])) if re.findall(r'x(\d)',m[0])==list('12345678') else m[0],s)
 s=re.sub(r'(?<=\d)\s*\+\s*x(?=\d)','+',s)
 s=re.sub(r'(?<=\d)\s*\+\s*(?=\d)','+',s)
 s=re.sub(r'\s*=\s*','=',s)
 s=s.replace(' (satisfied)',' OK').replace(' (not satisfied)',' BAD').replace(r'\neq','!=')
 return re.sub(r'\s+',' ',s)
if __name__=='__main__':
 for n in map(int,sys.argv[1:]):
  k,t,s,eq,fails,opt,best=case(n)
  print('\n',n, k[:5], ' '.join(''.join(str(i+1) for i in I)+'='+str(b) for I,b in eq),'OPT',opt,best)
  print(compact(s))
