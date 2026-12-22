from pathlib import Path
import json,statistics,csv,itertools,collections,sys
p=Path(__file__).parent
n=863
Q={i*i%n for i in range(n)}
L=[1 if i in Q else -1 for i in range(n)]
N=set(range(n))-Q
U={f:[(L[(f+t)%n]+L[f-t])//2 for t in range(1,432)] for f in N}
def dots(x,y):return sum(a*b for a,b in zip(x,y))
for f in N:
 assert dots(U[f],U[f])==215
 for g in N:
    if f<g: assert dots(U[f],U[g])==(L[(f+g)%n]-1)//2
def verify(f,b):
 F=[list(map(int,x.split(','))) for x in f.split(';')]
 assert all(set(x)<=N and len(set(x))==len(x) for x in F)
 A=[L]+[[1 if i in x else L[i] for i in range(n)] for x in F]
 bits=[sum(1<<i for i,x in enumerate(a) if x==1) for a in A]
 c=[3452-2*sum((a^((a>>t)|((a%(1<<t))<<(n-t)))).bit_count() for a in bits) for t in range(1,n)]
 assert c==c[::-1] and sum(x*x for x in c)==2*b
 d=collections.Counter(min((x-y)%n,(y-x)%n) for f in F for x,y in itertools.combinations(f,2))
 B=sum(F,[]);m=len(B)
 u=[sum(U[x][i] for x in B) for i in range(431)]
 assert all(c[i]==4*(u[i]+d[i+1]-1) for i in range(431))
 assert dots(u,u)>=m*(216-m)
 assert sum(d.values())==431-m
 assert sum(v*v for v in d.values())<m*(216-m)+431-2*m
 return [b,sum(x!=0 for x in c),max(map(abs,c)),max(d.values()),sum(v*v for v in d.values())],A
for name in ['runs','refine']:
 data=[verify(r['flips'],int(r['best']))[0] for r in csv.DictReader((p/(name+'.csv')).open())]
 print(name,max(x[3] for x in data),max(x[4] for x in data))
out=[]
for i in range(48):
 h,f,*rest=(Path(sys.argv[1])/f'{i}.txt').read_text().splitlines()
 g,s,e,b=map(int,h.split())
 assert s==54000+i and e==[53024,53728,53920][i%3]
 v,A=verify(f,b)
 assert list(map(sum,A))==[1,9,11,57]
 out.append([s,e,*v,f])
 if s==54032:
    (p/'walk_balanced.json').write_text(json.dumps(A))
 if b==52576:
    (p/'walk_best.json').write_text(json.dumps(A))
    assert sum(sum(x*a[(j+t)%n] for a in A for j,x in enumerate(a))**2 for t in range(1,n))==2*b
with (p/'walk.csv').open('w',newline='') as f:
 w=csv.writer(f);w.writerow('seed initial best nonzero peak maxD D2 flips'.split());w.writerows(out)
print('top', [r[:-1] for r in sorted(out,key=lambda r:r[2])[:5]],'improved',sum(r[2]<r[1] for r in out), 'peak maxD',max(x[5] for x in out))
for m in (37,40,43,44,49):
 a=m*(216-m);q=a+431-2*m
 print(m,a,q,-(-q//(431-m)))
