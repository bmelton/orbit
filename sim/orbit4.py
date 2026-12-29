import random, itertools, numpy as np, orbit2_lib as o
N=12; C=6
G=dict(C=C,w=2,off=[0,1,0,1],gaps=[[3],[8],[1,6],[4,10]])
dist,L=o.table(G)
print('this layout solo (choose 1-2 clicks): mean %.1f max %d'%(dist[...,18:].mean(),dist[...,18:].max()))
def acts(n):
    out=[]
    for v in itertools.product(range(-n,n+1),repeat=4):
        if sum(abs(x) for x in v)==n: out.append(v)
    return out
ACT={n:acts(n) for n in range(1,7)}
def mv(a,p):
    b=p//C; out=[p]
    for (x,y) in L[b][a[b]]:
        if x==p: out.append(y)
    if b<3:
        for (x,y) in L[b+1][a[b+1]]:
            if y==p: out.append(x)
    return out
def play(die,P,seed,maxturns=600):
    rnd=random.Random(seed)
    a=[rnd.randrange(N) for _ in range(4)]
    pawns=[18+2*i for i in range(P)] if P<=3 else [18+i for i in range(P)]
    before=[None]*P; sb=[]; walled=0; t=0
    while t<maxturns:
        i=t%P; d0=int(dist[tuple(a)+(pawns[i],)])
        if before[i] is not None: sb.append(d0-before[i])
        b=pawns[i]//C
        if not any(x==pawns[i] for x,y in L[b][a[b]]): walled+=1
        n=rnd.choice(die); best=None
        for v in ACT[n]:
            a2=[(a[k]+v[k])%N for k in range(4)]
            for m in mv(a2,pawns[i]):
                if m==-1: return t+1,sb,walled
                own=int(dist[tuple(a2)+(m,)])
                opp=min(int(dist[tuple(a2)+(pawns[j],)]) for j in range(P) if j!=i)
                sc=-own+0.6*opp+rnd.random()*0.01
                if best is None or sc>best[0]: best=(sc,a2,m,own)
        _,a,pawns[i],own=best; before[i]=own; t+=1
    return t,sb,walled
for name,die in [('choose 1 or 2 (fixed)',None),('d6 1-6',[1,2,3,4,5,6]),('d6 faces 1,1,2,2,3,3',[1,1,2,2,3,3]),('d6 faces 1,2,2,3,3,4',[1,2,2,3,3,4])]:
    for P in (3,4):
        if die is None:
            g=[o.play(G,dist,L,P,s) for s in range(120)]
        else:
            g=[play(die,P,s) for s in range(120)]
        tot=sum(x[0] for x in g)
        print(f'{name:24s} P={P} turns/player {tot/len(g)/P:.1f}  walled {100*sum(x[2] for x in g)/tot:.0f}%  setback {np.mean([y for x in g for y in x[1]]):+.2f}  no-winner {100*sum(x[0]>=400 for x in g)/len(g):.0f}%')
