import random, itertools, numpy as np, orbit2_lib as o, sys
N=12; C=6; P4=[18,20,21,23]
G=dict(C=C,w=2,off=[0,1,0,1],gaps=[[3],[8],[1,6],[4,10]])
hub,L=o.table(G)
def table_to(target):
    INF=99; d=np.full((N,N,N,N,24),INF,dtype=np.int16); d[...,target]=0
    while True:
        best=d.copy()
        for k,dd in o.ROTS:
            A=np.roll(d,-dd,axis=k); B=A.copy()
            for kk in range(1,4):
                for t in range(N):
                    sl=[slice(None)]*4; sl[kk]=t; sl=tuple(sl)
                    for p,q in L[kk][t]:
                        B[sl+(p,)]=np.minimum(B[sl+(p,)],A[sl+(q,)]); B[sl+(q,)]=np.minimum(B[sl+(q,)],A[sl+(p,)])
            best=np.minimum(best,np.where(B<INF,B+1,INF))
        best[...,target]=0
        if (best==d).all(): break
        d=best
    return d
T={-1:bytes(hub.astype(np.uint8).ravel())}
for t in range(24): T[t]=bytes(table_to(t).astype(np.uint8).ravel())
def D(tgt,a,p):
    if p==tgt: return 0
    return T[tgt][(((a[0]*N+a[1])*N+a[2])*N+a[3])*24+p]
def acts(n):
    return [v for v in itertools.product(range(-n,n+1),repeat=4) if sum(abs(x) for x in v)==n]
ACT={n:acts(n) for n in (1,2,3)}
def mv(a,p):
    b=p//C; out=[p]
    for (x,y) in L[b][a[b]]:
        if x==p: out.append(y)
    if b<3:
        for (x,y) in L[b+1][a[b+1]]:
            if y==p: out.append(x)
    return out
def play(mode,P,seed,cap=250):
    rnd=random.Random(seed)
    homes=P4[:P] if P==4 else ([18,21] if P==2 else [18,20,22])
    a=[rnd.randrange(N) for _ in range(4)]
    pawns=list(homes); carry=[False]*P; relic_free=True; bumps=0; t=0
    while t<cap*P:
        i=t%P; n=rnd.choice([1,2,3]); best=None
        carrier=next((j for j in range(P) if carry[j]),None) if mode!='courier' else None
        for v in ACT[n]:
            a2=[(a[k]+v[k])%N for k in range(4)]
            for m in mv(a2,pawns[i]):
                if m>=0 and m in homes and m!=homes[i]: continue
                sc=rnd.random()*0.01; ev=None
                if mode=='courier':
                    if m==-1:
                        own=1+D(homes[i],a2,0)  # crude: after pickup need to get home; pawn returns to hub-adjacent
                        ev='pick'
                    else:
                        own=D(homes[i],a2,m) if carry[i] else D(-1,a2,m)+6
                        if carry[i] and m==homes[i]: ev='win'
                    opp=min((D(homes[j],a2,pawns[j]) if carry[j] else D(-1,a2,pawns[j])+6) for j in range(P) if j!=i)
                    sc+=-own+0.6*opp
                else:
                    if carry[i]:
                        if m==homes[i]: ev='win'
                        threat=min(D(m,a2,pawns[j]) for j in range(P) if j!=i) if m>=0 else 0
                        sc+=-D(homes[i],a2,m)+0.4*min(threat,3)
                    elif carrier is not None:
                        cp=pawns[carrier]
                        if m==cp: ev='bump'; sc+=50
                        sc+=-D(cp,a2,m)+0.8*D(homes[carrier],a2,cp)
                    else:
                        if m==-1: ev='pick'; sc+=20
                        else:
                            sc+=-D(-1,a2,m)+0.6*min(D(-1,a2,pawns[j]) for j in range(P) if j!=i)
                if ev=='win': sc+=1000
                if m==-1 and ev!='pick': continue
                if best is None or sc>best[0]: best=(sc,a2,m,ev)
        _,a,m,ev=best
        if ev=='win': return t+1,bumps,True
        if ev=='pick':
            carry[i]=True; relic_free=False
            # pawn stands at the hub: represent as hub position -1; it steps out through any gap in wall 0
            pawns[i]=-1
        elif ev=='bump':
            bumps+=1; pawns[i]=m; carry[carrier]=False; pawns[carrier]=homes[carrier]
            if mode=='steal': carry[i]=True
        else: pawns[i]=m
        t+=1
    return t,bumps,False
# hub handling: a pawn at -1 moves out through wall-0 gaps
_mv=mv
def mv(a,p):
    if p==-1:
        return [-1]+[x for (x,y) in L[0][a[0]] if y==-1]
    return _mv(a,p)
_D=D
def D(tgt,a,p):
    if p==-1:
        if tgt==-1: return 0
        return 1+min(_D(tgt,a,c) for c in range(6))
    return _D(tgt,a,p)
for mode in ('courier','reset','steal'):
    for P in (2,3,4):
        g=[play(mode,P,s) for s in range(60)]
        won=[x for x in g if x[2]]
        print(f'{mode:8s} P={P}: turns/player median {np.median([x[0]/P for x in g]):.0f}, mean {np.mean([x[0]/P for x in g]):.0f}; bumps/game {np.mean([x[1] for x in g]):.1f}; unfinished at 250 turns each {100*(1-len(won)/len(g)):.0f}%')
    sys.stdout.flush()
