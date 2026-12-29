import random, itertools, numpy as np, sys
from multiprocessing import Pool
N=12; W=4; P_=48
def build(gapn,spk):
    gaps=[[(round(i*N/gapn[k])+(k*5)%N)%N for i in range(gapn[k])] for k in range(W)]
    spokes=set()
    for b in range(W):
        n=spk[b]
        for j in range(n): spokes.add((b,(round(j*N/n)+(b%2))%N))
    return gaps,spokes
def table(gaps,spokes,target):
    INF=99; d=np.full((N,)*W+(P_,),INF,dtype=np.int16)
    if target>=0: d[...,target]=0
    mL=np.zeros((W,N),bool); mR=np.zeros((W,N),bool)
    for (b,s) in spokes: mL[b,s]=True; mR[b,(s-1)%N]=True
    while True:
        best=d.copy()
        for k in range(W):
            for dd in (-2,-1,1,2):
                A=np.roll(d,-dd,axis=k); B=A.copy()
                A2=A.reshape((N,)*W+(W,N))
                l=np.roll(A2,1,axis=-1).copy(); l[...,mL]=INF
                r=np.roll(A2,-1,axis=-1).copy(); r[...,mR]=INF
                B=np.minimum(B,np.minimum(l,r).reshape(B.shape))
                for kk in range(W):
                    for t in range(N):
                        sl=[slice(None)]*W; sl[kk]=t; sl=tuple(sl)
                        for s in gaps[kk]:
                            g=(s+t)%N; p=kk*N+g
                            if kk==0:
                                if target==-1: B[sl+(p,)]=0
                            else:
                                q=(kk-1)*N+g
                                B[sl+(p,)]=np.minimum(B[sl+(p,)],A[sl+(q,)]); B[sl+(q,)]=np.minimum(B[sl+(q,)],A[sl+(p,)])
                best=np.minimum(best,np.where(B<INF,B+1,INF))
        if target>=0: best[...,target]=0
        if (best==d).all(): break
        d=best
    return bytes(np.minimum(d,250).astype(np.uint8).ravel())
def acts(n): return [v for v in itertools.product(range(-n,n+1),repeat=W) if sum(abs(x) for x in v)==n]
ACT={n:acts(n) for n in range(0,4)}
class Game:
    def __init__(s,gapn,spk):
        s.gaps,s.spokes=build(gapn,spk)
        s.T={t:table(s.gaps,s.spokes,t) for t in range(-1,P_)}
        s.gs=[[set((x+t)%N for x in s.gaps[k]) for t in range(N)] for k in range(W)]
    def D(s,tgt,ia,p):
        if p==tgt: return 0
        if p==-1: return 1+min(s.T[tgt][ia+c] for c in range(N))
        return s.T[tgt][ia+p]
    def nb(s,a,p):
        if p==-1: return list(s.gs[0][a[0]])
        b,x=divmod(p,N); out=[]
        if (b,x) not in s.spokes: out.append(b*N+(x-1)%N)
        if (b,(x+1)%N) not in s.spokes: out.append(b*N+(x+1)%N)
        if x in s.gs[b][a[b]]: out.append(-1 if b==0 else (b-1)*N+x)
        if b<W-1 and x in s.gs[b+1][a[b+1]]: out.append((b+1)*N+x)
        return out
    def reach(s,a,p,k,blocked):
        seen={p}; fr=[p]
        for _ in range(k):
            nx=[]
            for q in fr:
                if q==-1 and q!=p: continue
                for r in s.nb(a,q):
                    if r in seen or r in blocked: continue
                    seen.add(r); nx.append(r)
            fr=nx
        return seen
    def play(s,rule,mode,P,seed,cap=200):
        rnd=random.Random(seed); homes=[3*N+(i*N//P) for i in range(P)]
        a=[rnd.randrange(N) for _ in range(W)]
        pawns=list(homes); carry=[False]*P; bumps=0; t=0
        while t<cap*P:
            i=t%P; r1=rnd.choice((1,2,3)); r2=rnd.choice((1,2,3))
            if rule=='one': plans=[(r1,1)]
            elif rule=='two': plans=[(r1,r2)]
            else: plans=[(c,r1-c) for c in range(0,r1+1)]
            carrier=next((j for j in range(P) if carry[j]),None) if mode!='courier' else None
            blocked=set(h for j,h in enumerate(homes) if j!=i); best=None
            for clicks,steps in plans:
                for v in ACT[clicks]:
                    a2=[(a[k]+v[k])%N for k in range(W)]
                    ia=0
                    for x in a2: ia=ia*N+x
                    ia*=P_
                    for m in s.reach(a2,pawns[i],steps,blocked):
                        sc=rnd.random()*0.01; ev=None
                        if mode=='courier':
                            if carry[i]:
                                own=s.D(homes[i],ia,m)
                                if m==homes[i]: ev='win'
                            elif m==-1 and pawns[i]!=-1: own=5; ev='pick'
                            else: own=s.D(-1,ia,m)+6
                            opp=min((s.D(homes[j],ia,pawns[j]) if carry[j] else s.D(-1,ia,pawns[j])+6) for j in range(P) if j!=i)
                            sc+=-own+0.6*opp
                            if m==-1 and any(pawns[j]==-1 for j in range(P) if j!=i): sc+=3
                        else:
                            if carry[i]:
                                if m==homes[i]: ev='win'
                                thr=min(s.D(m,ia,pawns[j]) for j in range(P) if j!=i) if m>=0 else 1
                                sc+=-s.D(homes[i],ia,m)+0.4*min(thr,3)
                            elif carrier is not None:
                                cp=pawns[carrier]
                                if m==cp and m!=pawns[i]: ev='bump'; sc+=50
                                sc+=-s.D(cp,ia,m)+0.8*s.D(homes[carrier],ia,cp)
                            else:
                                if m==-1 and pawns[i]!=-1: ev='pick'; sc+=20
                                else: sc+=-s.D(-1,ia,m)+0.6*min(s.D(-1,ia,pawns[j]) for j in range(P) if j!=i)
                        if ev=='win': sc+=1000
                        if best is None or sc>best[0]: best=(sc,a2,m,ev)
            _,a,m,ev=best
            if ev=='win': return t+1,bumps,True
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
    gapn,spk,ng=cfg; g=Game(gapn,spk); out=[]
    for rule in ('one','two','split'):
        for mode in ('courier','thief'):
            r=[g.play(rule,mode,4,x) for x in range(ng)]
            out.append((rule,mode,float(np.median([x[0]/4 for x in r])),float(np.mean([x[1] for x in r])),100*(1-sum(x[2] for x in r)/len(r))))
    return gapn,spk,out
if __name__=='__main__':
    cfgs=[([1,2,2,3],[4,4,4,4],10),([1,1,2,2],[4,4,4,4],10)]
    with Pool(2) as p:
        for gapn,spk,out in p.imap(run,cfgs):
            print('gaps',gapn,'spokes',spk)
            for o in out: print('  %-6s %-8s turns/player %3.0f  bumps %4.1f  unfinished %2.0f%%'%o)
            sys.stdout.flush()
