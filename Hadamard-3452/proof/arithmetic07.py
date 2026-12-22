from fractions import Fraction
from math import comb
from itertools import groupby
p=863
N=set(range(p))-{i*i%p for i in range(p)}
runs=[len(list(g)) for k,g in groupby(range(p),lambda i:i in N) if k]
assert len(runs)==216 and max(runs)==8
assert Fraction(2938,100)**2>p
b=357+216*37-Fraction(37**2,2)-Fraction(2938,200)*(37-Fraction(37**2,p))
assert 7144<b<7146
def P(k,j): return comb(k,2)-comb(max(0,k-j),2)
def score(f): return sum((f(j)-f(j-1))**2 for j in range(1,432))
assert score(lambda j:P(4,j)+P(5,j))==84
assert score(lambda j:P(4,j)+P(5,j)+min(18*j,P(28,j)))==7020
for q in range(4,10):
 print('q, covers, c, threshold:',q,comb(216,q),28-q,7146-32*(28-q)-84)
