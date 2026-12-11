from search import *
import subprocess
t=now();n,a,b=load('binary')['r32_32_0'];D=elim(a,b)
h=next(x for x,y in D if y);u=[x^h if y else x for x,y in D if x!=h]
assert len(u)==31 and len(a)==64
s=now();subprocess.run(['g++','-std=c++17','-O3','-march=native','gray.cpp','-o','gray'],check=True)
print('build',now()-s)
line=subprocess.check_output(['./gray'],input=' '.join(map(str,[h]+u)),text=True)
print(line);z=int(line.split()[0])
put('compiled',z);put('newplans',{w:compile_plan(a,b,mask(z,len(a)),True,w) for w in (1,3,len(a))})
print(now()-t)
