"""Post-hoc control. Consume only the equations and notes in one original prompt."""
import re
def certificate(prompt):
 rows=[(tuple(map(int,re.findall(r'x([1-8])',expr))),int(b)) for expr,b in re.findall(r'^E[1-5]: (.+) = ([01])$',prompt,re.M)]
 x=re.findall(r'Candidate assignment in order x1 to x8: ([01]{8})',prompt)
 assert len(x)==1 and len(rows)==5 and all(A and len(set(A))==len(A) for A,b in rows)
 v=x[0];chosen=re.findall(r'^Add equations ([1-5,]+) modulo two\.$',prompt,re.M)
 assert len(chosen)==prompt.count('Add equations ')
 used=set();sums=[];adds=0
 for items in chosen:
  ind=list(map(int,items.split(',')));I=set();right=0
  for j in ind:
   A,b=rows[j-1];I.symmetric_difference_update(A);right^=b
  assert right==1 and I and I.isdisjoint(used)
  used.update(I);sums.append((ind,sorted(I)));adds+=len(ind)-1
 for A,b in rows:assert sum(int(v[j-1]) for j in A)%2==b
 return dict(vector=v,rows=rows,sums=sums,adds=adds,bound=len(sums),valid=len(sums)==v.count('1'))
def prose(name,prompt):
 obj=certificate(prompt);v=obj['vector'];n=obj['bound']
 assert obj['valid']
 def label(I):return ' + '.join('x'+str(j) for j in I)
 lines=['## '+name,'',f'The minimum is **{n}**. Take **{v}** in order from x1 to x8. All equations use arithmetic modulo two.','',
 '| Row | Original equation | Substitution |','|---|---|---|']
 for k,(I,b) in enumerate(obj['rows'],1):
  sub=' + '.join(v[j-1] for j in I)
  lines.append(f'| E{k} | {label(I)} = {b} | {sub} ≡ {b} |')
 lines.extend(['','The assignment satisfies every equation. Adding rows modulo two cancels variables that occur an even number of times.',''])
 for ind,I in obj['sums']:
  source=' + '.join('E'+str(j) for j in ind)
  lines.append(f'- {source} gives {label(I)} = 1.')
 if n==1:lines+=['','This odd sum rules out the all-zero vector. The given assignment has one 1, proving minimality.']
 else:lines+=['',f'Each odd sum requires a 1. The {n} variable sets are disjoint, so those ones must occupy different positions. The assignment has exactly {n} ones, attaining that bound.']
 return '\n'.join(lines)
