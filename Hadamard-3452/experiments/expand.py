from pathlib import Path
import json
p=Path(__file__).parent
d=json.loads((p/'seed3452.json').read_text())
n=863
Q={i for i in range(1,n) if pow(i,431,n)!=1}
def build(F):
    assert list(map(len,F))==[4,5,28] and all(set(f)<=Q and len(set(f))==len(f) for f in F)
    return [[1 if i not in Q or i in f else -1 for i in range(n)] for f in [[]]+F]
def check(F):
    return direct(build(F))
def direct(A):
    assert list(map(sum,A))==[1,9,11,57]
    c=[sum(x*a[(i+t)%n] for a in A for i,x in enumerate(a)) for t in range(n)]
    assert c[0]==3452 and c[1:]==c[:0:-1]
    return sum(x*x for x in c[1:432]),sum(x!=0 for x in c[1:]),max(map(abs,c[1:])),[x//4 for x in c[1:432]]
def scan(A,c):
    best=(0,)
    count=0
    for j,a in enumerate(A[1:]):
        v={}
        for i in range(n):
            u=[(a[(i+t)%n]+a[i-t])//2 for t in range(1,432)]
            pos=int(''.join('1' if z==1 else '0' for z in u),2)
            neg=int(''.join('1' if z==-1 else '0' for z in u),2)
            v[i]=(pos,neg,sum(z*z for z in u),2*sum(x*y for x,y in zip(c,u)))
        for x in range(n):
            if a[x]!=1: continue
            b,e,h,g=v[x]
            for y in range(n):
                if a[y]!=-1: continue
                r,s,k,l=v[y]
                t=min(abs(y-x),n-abs(y-x))
                dot=(b&r).bit_count()+(e&s).bit_count()-(b&s).bit_count()-(e&r).bit_count()
                change=h+k-2*dot+l-g+1-2*c[t-1]-(a[(y+t)%n]+a[y-t]-a[(x+t)%n]-a[x-t])
                count+=1
                if change<best[0]: best=(change,j,x,y)
    return count,best
assert check(d['initial_flip_indices'])[0]==304224
F=d['best_flip_indices']
A=build(F)
for i in range(20):
    E,m,b,c=direct(A)
    if not i: assert (E,m,b)==(60800,742,44)
    count,best=scan(A,c)
    print(i,E,m,b,count,best,flush=True)
    (p/'rescanned.json').write_text(json.dumps(dict(score=E,nonzero=m,peak=b,neighbors=count,best_change=16*best[0],rows=A)))
    if not best[0]:break
    z,j,x,y=best
    A[j+1][x],A[j+1][y]=-1,1
    assert direct(A)[0]==E+16*z


