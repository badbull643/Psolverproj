"""Names and answers stay in the harness. All tasks are zero-indexed."""
from math import comb,factorial
from cp84_worlds import HISTORY,TRANSFER,partitions,orbit,divisors

def weighted(n,w):
    v=[1]
    for i in range(1,n+1):
        v.append(sum(w(j)*v[i-j] for j in range(1,i+1)))
    return v[n]


TRAIN=[HISTORY[i] for i in (0,1,2,3,4,5,6,7,8,9,19,27,28,29)]
TRAIN.extend(TRANSFER[i] for i in (0,1,2,12,14))
TRAIN.extend([
 ('sets','five labels',lambda n:5**n),
 ('geometry','boundary length',lambda n:4*n),
 ('graphs','directed edges',lambda n:n*(n-1)),
 ('counting','odd double factorial',lambda n:factorial(2*n)//(2**n*factorial(n))),
 ('logic','parity with marker',lambda n:2**n+1)])
EXAM=[
 ('dynamics','shifted additive orbit',lambda n:orbit(1,1,4,7,n)),
 ('dynamics','coefficient five',lambda n:orbit(5,1,1,3,n)),
 ('dynamics','signed orbit',lambda n:orbit(2,-1,4,9,n)),
 ('logic','seven symbols',lambda n:7**n),
 ('logic','forbidden triples',TRANSFER[9][2]),
 ('graphs','three edge colors',lambda n:3*comb(n,2)),
 ('graphs','block edges',lambda n:weighted(n,lambda k:comb(k,2))),
 ('sets','eight choices',lambda n:8**n),
 ('sets','block subsets',lambda n:weighted(n,lambda k:2**k-1)),
 ('counting','permuted blocks',lambda n:weighted(n,factorial)),
 ('counting','Catalan',TRANSFER[11][2]),
 ('geometry','block squares',lambda n:weighted(n,lambda k:k*k)),
 ('geometry','fourth power',lambda n:(n+1)**4),
 ('number theory','cubed divisors',lambda n:sum(k**3 for k in divisors(n+1))),
 ('number theory','proper divisor sums',TRANSFER[15][2]),
 ('probability','binary walk returns',lambda n:comb(2*n,n)),
 ('probability','ternary paths',lambda n:3**n-1),
 ('linear algebra','tridiagonal determinant',lambda n:orbit(4,-1,1,4,n)),
 ('linear algebra','diagonal determinant',lambda n:6**n),
 ('combinatorics','distinct partitions',lambda n:distinct(n))]


def distinct(n):
    counts=[1]+[0]*n
    for j in range(1,n+1):
        for i in range(n,j-1,-1): counts[i]+=counts[i-j]
    return counts[n]


# Additional CP84 evaluation constructors, isolated from its learner.
def bell(n):
    v=[1]
    for i in range(n):
        v.append(sum(comb(i,k)*v[k] for k in range(i+1)))
    return v[n]


EXTRA=[
 ('geometry','square tiles',lambda n:weighted(n,lambda k:k*k)),
 ('sets','nonempty subsets per block',lambda n:weighted(n,lambda k:2**k-1)),
 ('graphs','edge per block',lambda n:weighted(n,lambda k:comb(k,2))),
 ('logic','ternary blocks',lambda n:weighted(n,lambda k:3**k)),
 ('counting','permuted blocks',lambda n:weighted(n,factorial)),
 ('number theory','divisor-decorated blocks',lambda n:weighted(n,lambda k:sum(k%j==0 for j in range(1,k+1)))),
 ('counting','distinct parts',distinct),
 ('counting','Bell numbers',bell),
 ('geometry','central binomial',lambda n:comb(2*n,n)),
 ('dynamics','quadratic iteration modulo 101',lambda n:iterate(n))]


def iterate(n):
    x=1
    for _ in range(n): x=(x*x+1)%101
    return x


