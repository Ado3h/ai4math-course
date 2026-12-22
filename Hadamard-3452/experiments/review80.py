from pathlib import Path
import statistics as st,csv,json,sys
p=Path(__file__).resolve().parent
n=863
mask=(1<<n)-1
L=sum(1<<i for i in {j*j%n for j in range(n)})
T=[(1,9,11,57),(1,3,29,51),(1,11,27,51),(1,9,39,43),(1,15,25,51),(1,29,33,39)]
R=[]
for id in range(80):
 h,f,tr=(Path(sys.argv[1])/f'{id}.txt').read_text().splitlines()
 g,s,e,b=map(int,h.split())
 F=[list(map(int,x.split(','))) for x in f.split(';')]
 assert g==0 and s==23000+id
 A=[L]+[L|sum(1<<i for i in x) for x in F]
 assert all(len(set(x))==len(x) and all(0<=i<n and not (L>>i&1) for i in x) for x in F)
 assert tuple(2*a.bit_count()-n for a in A)==T[g]
 c=[3452-2*sum((a^(((a<<t)&mask)|(a>>(n-t)))).bit_count() for a in A) for t in range(1,n)]
 assert c==c[::-1] and sum(v*v for v in c)==2*b
 R.append((g,s,e,b,sum(v!=0 for v in c),max(map(abs,c)),f,tr))
with (p/'refine.csv').open('w',newline='') as out:
 w=csv.writer(out);w.writerow('group seed initial best nonzero peak flips progress'.split());w.writerows(R)
for g in range(1):
 a=[r[3] for r in R if r[0]==g]
 print(T[g],min(a),st.median(a),sum(v<60672 for v in a))
r=min(R,key=lambda r:r[3]);print(r[:6])
rows=[[1 if i in x or L>>i&1 else -1 for i in range(n)] for x in [[]]+[list(map(int,y.split(','))) for y in r[6].split(';')]]
c=[sum(x*a[(i+t)%n] for a in rows for i,x in enumerate(a)) for t in range(n)]
assert c[0]==3452 and sum(v*v for v in c[1:432])==r[3]
(p/'refined_rows.json').write_text(json.dumps(rows))

