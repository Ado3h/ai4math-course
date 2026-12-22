"""Offline audit. Run from the repository root with Python 3.12."""
from pathlib import Path
import csv,json,subprocess,sys,statistics
if not __debug__: raise RuntimeError('Do not use -O')
root=Path(__file__).resolve().parent
for folder,file in [('agent','audit.py'),('agent','scratch/verify_swap_result.py'),('proof','arithmetic07.py')]:
    subprocess.run([sys.executable,'-X','utf8',file],cwd=root/folder,check=True)
n=863
base=sum(1<<i for i in {x*x%n for x in range(n)})
mask=(1<<n)-1
x=root/'experiments'
targets=[(1,9,11,57),(1,3,29,51),(1,11,27,51),(1,9,39,43),(1,15,25,51),(1,29,33,39)]
selected=[]
for name,count in [('runs',600),('refine',80),('walk',48)]:
    rows=list(csv.DictReader((x/(name+'.csv')).open()))
    assert len(rows)==count
    for r in rows:
        sets=[list(map(int,b.split(','))) for b in r['flips'].split(';')]
        assert all(len(z)==len(set(z)) and all(0<=i<n and not (base>>i&1) for i in z) for z in sets)
        a=[base]+[base|sum(1<<i for i in z) for z in sets]
        key=int(r.get('group',0))
        assert tuple(2*y.bit_count()-n for y in a)==targets[key]
        c=[3452-2*sum((v^(((v<<t)&mask)|(v>>(n-t)))).bit_count() for v in a) for t in range(1,n)]
        assert (sum(y*y for y in c),sum(y!=0 for y in c),max(map(abs,c)))==(2*int(r['best']),int(r['nonzero']),int(r['peak']))
        if not key:
            d=[0]*432
            for z in sets:
                for i,u in enumerate(z):
                    for v in z[:i]:d[min(abs(u-v),n-abs(u-v))]+=1
            selected.append(sum(y*y for y in d))
    if name=='runs':
        groups=[[int(r['best']) for r in rows if int(r['group'])==k] for k in range(6)]
        assert [statistics.median(g) for g in groups]==[59936,64032,69008,71136,71456,78944]
        assert [sum(v<60672 for v in g) for g in groups]==[53,10,0,0,0,0]
    print(name,count,min(int(r['best']) for r in rows))
assert len(selected)==228 and max(selected)==3998
print('728 records checked. 228 targeted records, maximum H = 3998.')
