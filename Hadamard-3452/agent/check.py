"""Goethals-Seidel necessary conditions and exact periodic checks."""
from itertools import combinations_with_replacement as tuples
from pathlib import Path
import json, sys, csv

def verify(rows,n):
    if len(rows)!=4 or any(len(x)!=n or any(type(a)!=int or abs(a)!=1 for a in x) for x in rows):
        raise ValueError('Expected four signed binary rows of specified length')
    return [sum(a*x[(i+s)%n] for x in rows for i,a in enumerate(x)) for s in range(n)]

if __name__=='__main__':
    assert verify([[1,1,1]]+[[1,1,-1]]*3,3)==[12,0,0]
    assert verify([[1]*3]*4,3)[1]!=0
    n=863
    if len(sys.argv)>1:
        c=verify(json.loads(Path(sys.argv[1]).read_text()),n)
        print('max absolute sidelobe',max(map(abs,c[1:])))
        sys.exit(int(any(c[1:])))
    rows=[t for t in tuples(range(1,59,2),4) if sum(x*x for x in t)==4*n]
    with Path(__file__).with_name('parameters.csv').open('w',newline='') as f:
        w=csv.writer(f)
        w.writerow('s1 s2 s3 s4 k1 k2 k3 k4 lambda min_flips'.split())
        for t in rows:
            k=[(n-x)//2 for x in t]
            w.writerow([*t,*k,sum(k)-n,(sum(t)-4)//2])
    print(len(rows),sum(t[0]==1 for t in rows),min((sum(t),t) for t in rows),min((sum(t[:2]),t) for t in rows))
    print([t for t in rows if t[0]==1])
