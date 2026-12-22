from collections import defaultdict,Counter
from itertools import combinations
p=863
N={i for i in range(1,p) if pow(i,431,p)==p-1}
dp={(0,0,0):1}
for i in range(p):
    cur=defaultdict(int)
    for (k,r,b),v in dp.items():
        cur[k,r,0]+=v
        if i in N and k<28 and r+1-b<=5:
            cur[k+1,r+1-b,1]+=v
    dp=cur
counts=[sum(dp.get((28,r,b),0) for b in (0,1)) for r in range(1,6)]
print('counts',counts)
assert counts==[0,0,0,45,1518701]
for F,target in [(list(range(262,269))+list(range(374,381))+list(range(401,408))+list(range(752,759)),3074),(list(range(262,269))+list(range(374,381))+list(range(747,751))+list(range(752,759))+list(range(860,863)),4062)]:
    assert len(F)==28 and set(F)<=N
    d=Counter(min(y-x,p-y+x) for x,y in combinations(F,2))
    assert sum(x*x for x in d.values())==target
    print('witness',d[1],target)
def upper(c):
    s=0; u=0
    for i in range(1,29):
        t=min(c*i,28*i-i*(i+1)//2)
        u+=(t-s+max(4-i,0)+max(5-i,0))**2
        s=t
    return u
for c in range(17,25):print('cap',c,'upper',upper(c))
for r in (37,39,41):
    from fractions import Fraction as F
    b=216*r-F(37**2,2)-F(2938,200)*(r-F(37**2,863))+357
    print('mass squared',r,'bound',float(b),'even ceiling',2*(-(-b//2)))
from pathlib import Path
import csv
summary=[]
root=Path(__file__).resolve().parent
for file in ('runs','refine','walk'):
    tally=Counter()
    for row in csv.DictReader((root/(file+'.csv')).open()):
        sets=[list(map(int,x.split(','))) for x in row['flips'].split(';')]
        if list(map(len,sets))!=[4,5,28]:continue
        assert all(len(f)==len(set(f)) and set(f)<=N for f in sets)
        d=Counter()
        for f in sets:
            a=Counter(min(abs(y-x),p-abs(y-x)) for x,y in combinations(f,2))
            d.update(a)
        c=max(a.values());r=sum(v*v for v in Counter(sum(sets,[])).values())
        h=sum(v*v for v in d.values())
        assert h<=upper(c)
        tally[c]+=1
        summary.append((file,row['seed'],row['best'],c,r,h))
    print(file,sorted(tally.items()))
print('total',len(summary),'max H',max(t[-1] for t in summary))
with (root/'screen06.csv').open('w',newline='') as out:
    w=csv.writer(out);w.writerow(['batch','seed','E','maxD28','mass2','H']);w.writerows(summary)
