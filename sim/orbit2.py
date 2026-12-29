# v2: fixed floor with fixed staggered spokes; the 4 circular WALLS rotate (gaps move). One step per turn.
import random, sys
import numpy as np
N=12
ROTS=[(k,d) for k in range(4) for d in (-2,-1,1,2)]
def make(C,D,seed):
    rnd=random.Random(seed); w=N//C
    off=[(b*max(1,w//2))%w for b in range(4)]
    gaps=[sorted(rnd.sample(range(N),D)) for _ in range(4)]
    return dict(C=C,w=w,off=off,gaps=gaps)
def ch(G,b,g): return ((g-G['off'][b])%N)//G['w']
def links(G,k,t):
    """connections through wall k at angle t: list of (pos_outer, pos_inner or -1)"""
    out=set()
    for s in G['gaps'][k]:
        g=(s+t)%N
        p=k*G['C']+ch(G,k,g)
        q=-1 if k==0 else (k-1)*G['C']+ch(G,k-1,g)
        out.add((p,q))
    return out
def table(G):
    C=G['C']; P=4*C; INF=99
    dist=np.full((N,N,N,N,P),INF,dtype=np.int16)
    L=[[links(G,k,t) for t in range(N)] for k in range(4)]
    while True:
        best=dist.copy()
        for k,d in ROTS:
            A=np.roll(dist,-d,axis=k); B=A.copy()
            for kk in range(4):
                for t in range(N):
                    sl=[slice(None)]*4; sl[kk]=t; sl=tuple(sl)
                    for p,q in L[kk][t]:
                        if q==-1: B[sl+(p,)]=0
                        else:
                            B[sl+(p,)]=np.minimum(B[sl+(p,)],A[sl+(q,)])
                            B[sl+(q,)]=np.minimum(B[sl+(q,)],A[sl+(p,)])
            best=np.minimum(best,np.where(B<INF,B+1,INF))
        if (best==dist).all(): break
        dist=best
    return dist,L
def play(G,dist,L,P=3,seed=0,maxturns=400):
    rnd=random.Random(seed); C=G['C']
    a=[rnd.randrange(N) for _ in range(4)]
    pawns=[3*C+rnd.randrange(C) for _ in range(P)]
    last=None; before=[None]*P; sb=[]; walled=0; turns=0
    def mv(a,p):
        b=p//C; out=[p]
        for (x,y) in L[b][a[b]]:
            if x==p: out.append(y)
        if b<3:
            for (x,y) in L[b+1][a[b+1]]:
                if y==p: out.append(x)
        return out
    while turns<maxturns:
        i=turns%P; d0=int(dist[tuple(a)+(pawns[i],)])
        if before[i] is not None: sb.append(d0-before[i])
        b=pawns[i]//C
        if not any(x==pawns[i] for x,y in L[b][a[b]]): walled+=1
        best=None
        for k,d in ROTS:
            if last==(k,-d): continue
            a2=list(a); a2[k]=(a2[k]+d)%N
            for m in mv(a2,pawns[i]):
                if m==-1: return turns+1,sb,walled
                own=int(dist[tuple(a2)+(m,)])
                opp=min(int(dist[tuple(a2)+(pawns[j],)]) for j in range(P) if j!=i)
                sc=-own+0.6*opp+rnd.random()*0.01
                if best is None or sc>best[0]: best=(sc,a2,m,(k,d),own)
        _,a,pawns[i],last,own=best; before[i]=own; turns+=1
    return turns,sb,walled
print('C chambers/band, D gaps/wall | solo mean,max | 3p: turns per player, walled-off at start of turn %, mean setback, capped games %')
for C,D in [(3,1),(3,2),(4,1),(4,2),(4,3),(6,1),(6,2),(6,3),(6,4)]:
    rows=[]
    for seed in range(2):
        G=make(C,D,seed); dist,L=table(G)
        s=dist[...,3*C:]; 
        g=[play(G,dist,L,3,x) for x in range(80)]
        tot=sum(x[0] for x in g)
        rows.append((s.mean(),s.max(),tot/len(g)/3,100*sum(x[2] for x in g)/tot,np.mean([y for x in g for y in x[1]]),100*sum(x[0]>=400 for x in g)/len(g)))
    m=np.mean(rows,axis=0)
    print(f'C={C} D={D} | solo {m[0]:.1f},{m[1]:.0f} | turns/player {m[2]:.1f} walled {m[3]:.0f}% setback {m[4]:+.2f} capped {m[5]:.0f}%')
