import random, itertools, numpy as np, sys, json
from multiprocessing import Pool
N=12
def build(Cs,gapn):
    W=len(Cs); w=[N//c for c in Cs]; off=[(w[b]//2 if b%2 else 0) for b in range(W)]
    base=[sum(Cs[:b]) for b in range(W)]; P=sum(Cs)
    gaps=[[ (round(i*N/gapn[k])+ (k*5)%N)%N for i in range(gapn[k])] for k in range(W)]
    def ch(b,g): return ((g-off[b])%N)//w[b]
    # links[k][t] = set of (outer pos, inner pos or -1)
    L=[[set() for t in range(N)] for k in range(W)]
    for k in range(W):
        for t in range(N):
            for s in gaps[k]:
                g=(s+t)%N
                L[k][t].add((base[k]+ch(k,g), -1 if k==0 else base[k-1]+ch(k-1,g)))
    return dict(Cs=Cs,W=W,base=base,P=P,L=L,gaps=gaps,off=off,w=w)
def ROTS(W): return [(k,d) for k in range(W) for d in (-2,-1,1,2)]
def table(G,target):
    W,P,L=G['W'],G['P'],G['L']; INF=99
    d=np.full((N,)*W+(P,),INF,dtype=np.int16)
    if target>=0: d[...,target]=0
    while True:
        best=d.copy()
        for k,dd in ROTS(W):
            A=np.roll(d,-dd,axis=k); B=A.copy()
            for kk in range(W):
                for t in range(N):
                    sl=[slice(None)]*W; sl[kk]=t; sl=tuple(sl)
                    for p,q in L[kk][t]:
                        if q==-1:
                            if target==-1: B[sl+(p,)]=0
                        else:
                            B[sl+(p,)]=np.minimum(B[sl+(p,)],A[sl+(q,)]); B[sl+(q,)]=np.minimum(B[sl+(q,)],A[sl+(p,)])
            best=np.minimum(best,np.where(B<INF,B+1,INF))
        if target>=0: best[...,target]=0
        if (best==d).all(): break
        d=best
    return bytes(np.minimum(d,250).astype(np.uint8).ravel())
def acts(W,n): return [v for v in itertools.product(range(-n,n+1),repeat=W) if sum(abs(x) for x in v)==n]
class Game:
    def __init__(s,Cs,gapn):
        s.G=build(Cs,gapn); G=s.G; s.W=G['W']; s.P=G['P']; s.L=G['L']; s.base=G['base']
        s.T={t:table(G,t) for t in range(-1,s.P)}
        s.ACT={n:acts(s.W,n) for n in (1,2,3)}
        s.band=[b for b in range(s.W) for _ in range(Cs[b])]
        s.inner=list(range(Cs[0]))
    def idx(s,a):
        i=0
        for x in a: i=i*N+x
        return i*s.P
    def D(s,tgt,ia,p,a=None):
        if p==tgt: return 0
        if p==-1: return 1+min(s.T[tgt][ia+c] for c in s.inner)
        return s.T[tgt][ia+p]
    def mv(s,a,p):
        if p==-1: return [-1]+[x for (x,y) in s.L[0][a[0]] if y==-1]
        b=s.band[p]; out=[p]
        for (x,y) in s.L[b][a[b]]:
            if x==p: out.append(y)
        if b<s.W-1:
            for (x,y) in s.L[b+1][a[b+1]]:
                if y==p: out.append(x)
        return out
    def homes(s,P):
        Co=s.G['Cs'][-1]; b=s.base[-1]
        return [b+(i*Co//P) for i in range(P)]
    def play(s,mode,P,seed,cap=200):
        rnd=random.Random(seed); homes=s.homes(P); W=s.W
        a=[rnd.randrange(N) for _ in range(W)]
        pawns=list(homes); carry=[False]*P; bumps=0; t=0
        while t<cap*P:
            i=t%P; n=rnd.choice((1,2,3)); best=None
            carrier=next((j for j in range(P) if carry[j]),None) if mode!='courier' else None
            for v in s.ACT[n]:
                a2=[(a[k]+v[k])%N for k in range(W)]; ia=s.idx(a2)
                for m in s.mv(a2,pawns[i]):
                    if m>=0 and m in homes and m!=homes[i]: continue
                    sc=rnd.random()*0.01; ev=None
                    occ=[j for j in range(P) if j!=i and pawns[j]==m]
                    if mode=='courier':
                        if carry[i]:
                            own=s.D(homes[i],ia,m)
                            if m==homes[i]: ev='win'
                        elif m==-1 and pawns[i]!=-1: own=5; ev='pick'
                        else: own=s.D(-1,ia,m)+6
                        opp=min((s.D(homes[j],ia,pawns[j]) if carry[j] else s.D(-1,ia,pawns[j])+6) for j in range(P) if j!=i)
                        sc+=-own+0.6*opp
                        if m==-1 and occ: sc+=3
                    else:
                        if carry[i]:
                            if m==homes[i]: ev='win'
                            thr=min(s.D(m,ia,pawns[j]) for j in range(P) if j!=i) if m>=0 else 1
                            sc+=-s.D(homes[i],ia,m)+0.4*min(thr,3)
                        elif carrier is not None:
                            cp=pawns[carrier]
                            if m==cp: ev='bump'; sc+=50
                            tgt=cp if cp>=0 else -1
                            sc+=-s.D(tgt,ia,m)+0.8*s.D(homes[carrier],ia,cp)
                        else:
                            if m==-1 and pawns[i]!=-1: ev='pick'; sc+=20
                            else: sc+=-s.D(-1,ia,m)+0.6*min(s.D(-1,ia,pawns[j]) for j in range(P) if j!=i)
                    if ev=='win': sc+=1000
                    if best is None or sc>best[0]: best=(sc,a2,m,ev)
            _,a,m,ev=best
            if ev=='win': return t+1,bumps,True
            # center bump: entering an occupied center sends the occupant home without a ring
            if m==-1 and pawns[i]!=-1:
                for j in range(P):
                    if j!=i and pawns[j]==-1:
                        bumps+=1; pawns[j]=homes[j]
                        if carry[j]:
                            carry[j]=False
                            if mode=='thief': carry[i]=True
                if mode=='courier': carry[i]=True
                elif not any(carry): carry[i]=True
                pawns[i]=-1
            elif ev=='bump':
                bumps+=1; c=carrier; carry[c]=False; pawns[c]=homes[c]; pawns[i]=m
                if mode=='thief': carry[i]=True
            else: pawns[i]=m
            t+=1
        return t,bumps,False
def run(cfg):
    Cs,gapn,modes,Ps,ng=cfg
    g=Game(Cs,gapn); out={}
    for mode in modes:
        for P in Ps:
            r=[g.play(mode,P,s) for s in range(ng)]
            out[f'{mode}{P}']=(float(np.median([x[0]/P for x in r])),float(np.mean([x[1] for x in r])),100*(1-sum(x[2] for x in r)/len(r)))
    return Cs,gapn,out
if __name__=='__main__':
    stage=sys.argv[1]
    if stage=='1':
        cfgs=[]
        for Cs in ([6,6,6,12],[4,4,4,4],[4,4,6,12],[4,6,6,12],[4,6,12,12],[3,6,6,12],[4,4,4,12]):
            for gp in ([1,1,2,2],[1,2,2,3],[2,2,3,4],[1,2,3,4]):
                cfgs.append((Cs,gp,('courier','thief'),(4,),14))
        for Cs in ([4,6,12],[4,4,12]):
            for gp in ([1,2,3],[1,2,2],[2,2,3]):
                cfgs.append((Cs,gp,('courier','thief'),(4,),14))
    else:
        cfgs=json.loads(sys.argv[2])
        cfgs=[(c[0],c[1],('courier','thief','center'),(2,3,4),40) for c in cfgs]
    with Pool(2) as p:
        for Cs,gp,out in p.imap(run,cfgs):
            print(Cs,gp,' | '.join(f'{k}: {v[0]:.0f}t {v[1]:.1f}b {v[2]:.0f}%u' for k,v in out.items())); sys.stdout.flush()
