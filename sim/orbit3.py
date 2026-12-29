import random, numpy as np, orbit2_lib as o
N=12
for C,Ds in [(4,[1,2,1,2]),(4,[2,1,2,1]),(4,[1,1,2,2]),(6,[1,2,1,2]),(6,[2,1,2,1]),(6,[2,2,1,1]),(6,[1,1,2,2]),(6,[2,1,1,2])]:
    rows=[]
    for seed in range(4):
        rnd=random.Random(seed); w=N//C
        G=dict(C=C,w=w,off=[(b*max(1,w//2))%w for b in range(4)],gaps=[sorted(rnd.sample(range(N),d)) for d in Ds])
        dist,L=o.table(G); s=dist[...,3*C:]
        g=[o.play(G,dist,L,3,x) for x in range(80)]
        tot=sum(x[0] for x in g)
        rows.append((s.mean(),s.max(),tot/len(g)/3,100*sum(x[2] for x in g)/tot,np.mean([y for x in g for y in x[1]]),100*sum(x[0]>=400 for x in g)/len(g)))
    m=np.mean(rows,axis=0)
    print(f'C={C} gaps(inner->outer wall)={Ds} | solo {m[0]:.1f},{m[1]:.0f} | turns/player {m[2]:.1f} walled {m[3]:.0f}% setback {m[4]:+.2f} capped {m[5]:.0f}%')
