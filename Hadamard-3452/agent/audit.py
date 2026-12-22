"""Independent integer audit; Python 3.10+, no dependencies."""
from itertools import combinations_with_replacement as comb, product
from math import isqrt
from csv import reader
from pathlib import Path

def gram_ok(h):
    return all(sum(x*y for x,y in zip(a,b))==len(h)*(i==j)
               for i,a in enumerate(h) for j,b in enumerate(h))

def matrix(rows, standard=True):
    n=len(rows[0])
    # entries: signed 1-based sequence index, reverse columns, transpose before reversal
    layout=((1,2,3,4),(-2,1,-4,3),(-3,4,1,-2),(-4,-3,2,1))
    def entry(u,v,i,j):
        k=layout[u][v]
        if standard and u!=v:
            j=n-1-j
            if u and v: i,j=j,i
        return (1 if k>0 else -1)*rows[abs(k)-1][(j-i)%n]
    return [[entry(u,v,i,j) for v in range(4) for j in range(n)]
            for u in range(4) for i in range(n)]

p=863
def ac(a,t): return sum(x*a[(i+t)%len(a)] for i,x in enumerate(a))
a,b,c=(1,1,1),(1,1,-1),(1,-1,1)
rows=(a,b,b,c)
assert [sum(ac(x,t) for x in rows) for t in range(3)]==[12,0,0]
assert not gram_ok(matrix(rows,False)) and gram_ok(matrix(rows))
print('order 12: plain fails, standard GS passes')
pool=list(product((-1,1),repeat=3))
count=0
for r in product(pool,repeat=4):
    if sum(ac(x,1) for x in r)==0:
        assert gram_ok(matrix(r))
        count+=1
print('ordered n=3 passing:',count)
T=set()
for a,b,c in comb(range(1,59,2),3):
    m=4*p-a*a-b*b-c*c
    if m>=c*c and isqrt(m)**2==m: T.add((a,b,c,isqrt(m)))
with Path(__file__).with_name('parameters.csv').open() as f:
    data=list(reader(f))[1:]
assert len(data)==len(T)==42 and T=={tuple(map(int,r[:4])) for r in data}
U=[t for t in T if t[0]==1]
assert len(U)==6 and all(len(set(t))==4 for t in U)
assert min(sum(t) for t in T)==78
K=[k for k in range(p+1) if k*(k-1)%(p-1)==0]
D={abs(p-2*k) for k in K}
G={abs(a+431*b+431*c) for a,b,c in product((-1,1),repeat=3)}
assert D==G=={1,861,863}
assert all(sum(x in D for x in t)<=1 and len(set(t))>1 for t in T)
L=[1 if i==0 or pow(i,431,p)==1 else -1 for i in range(p)]
assert sum(L)==1 and all(ac(L,t)==-1 for t in range(1,p))
print('k:',K,'tuples:',len(T),'unit:',len(U),'distinct:',sum(len(set(t))==4 for t in T))
print('unit lower bounds:',[(t,(sum(t)-4)//2) for t in sorted(U)])
