import random, itertools, sys
from collections import deque
N = 12
ROTS = [(k, d) for k in range(4) for d in (-2, -1, 1, 2)]


def make(C, D, seed=0):
    """4 rings, C equal chambers each, D of them have an inward door (mid-chamber)."""
    rnd = random.Random(seed)
    w = N // C
    rings = []
    for k in range(4):
        through = sorted(rnd.sample(range(C), D)) if C > 1 else [0]
        if C == 1:
            doors = sorted(rnd.sample(range(N), D))
        else:
            doors = [j * w + w // 2 for j in through]
        rings.append(dict(w=w, C=C, doors=doors))
    return rings


def cham(R, local):
    return (local % N) // R['w']


def moves(rings, a, ring, ch):
    """one step from (ring, ch). ring 0 = innermost, -1 = hub."""
    out = []
    R = rings[ring]
    for s in R['doors']:
        if cham(R, s) == ch:
            if ring == 0:
                out.append((-1, 0))
            else:
                g = (s + a[ring]) % N
                Ri = rings[ring - 1]
                out.append((ring - 1, cham(Ri, g - a[ring - 1])))
    if ring < 3:
        Ro = rings[ring + 1]
        for s in Ro['doors']:
            g = (s + a[ring + 1]) % N
            if cham(R, g - a[ring]) == ch:
                out.append((ring + 1, cham(Ro, s)))
    return out


def canon(a):
    return tuple((x - a[3]) % N for x in a)


def rot(a, k, d):
    b = list(a); b[k] = (b[k] + d) % N
    return canon(b)


def solo_table(rings):
    """dist[(a, ring, ch)] = min turns (rotate one ring, then optional single step) to hub."""
    C = rings[0]['C']
    states = [(a + (0,), r, c) for a in itertools.product(range(N), repeat=3) for r in range(4) for c in range(C)]
    # forward edges, then reverse BFS
    rev = {}
    goal = set()
    for st in states:
        a, r, c = st
        for k, d in ROTS:
            b = rot(a, k, d)
            nxt = [(r, c)] + moves(rings, b, r, c)
            for (r2, c2) in nxt:
                if r2 == -1:
                    goal.add(st)
                else:
                    rev.setdefault((b, r2, c2), []).append(st)
    dist = {s: 1 for s in goal}
    q = deque(goal)
    while q:
        s = q.popleft()
        for p in rev.get(s, ()):
            if p not in dist:
                dist[p] = dist[s] + 1
                q.append(p)
    return dist, states


def play(rings, dist, P=3, seed=0, maxturns=300):
    rnd = random.Random(seed)
    C = rings[0]['C']
    a = canon([rnd.randrange(N) for _ in range(4)])
    pawns = [(3, rnd.randrange(C)) for _ in range(P)]
    D = lambda a, p: dist.get((a, p[0], p[1]), 99)
    last = None
    setbacks = []; stalled = 0; turns = 0
    before_next = [None] * P
    while turns < maxturns:
        i = turns % P
        d0 = D(a, pawns[i])
        if before_next[i] is not None:
            setbacks.append(d0 - before_next[i])
        best = None
        for k, d in ROTS:
            if last == (k, -d):
                continue
            b = rot(a, k, d)
            for mv in [pawns[i]] + moves(rings, b, *pawns[i]):
                if mv[0] == -1:
                    return turns + 1, setbacks, stalled
                own = D(b, mv)
                opp = min(D(b, pawns[j]) for j in range(P) if j != i)
                score = -own + 0.6 * opp + rnd.random() * 0.01
                if best is None or score > best[0]:
                    best = (score, b, mv, (k, d), own)
        _, a, pawns[i], last, own = best
        if own >= d0:
            stalled += 1
        before_next[i] = own
        turns += 1
    return turns, setbacks, stalled


if __name__ == '__main__':
    print('C chambers, D through | solo mean/max turns, unreachable% | 3p: turns per player to win, mean setback between own turns, stalled turn %')
    for C, D in [(1, 3), (3, 1), (3, 2), (4, 1), (4, 2), (6, 1), (6, 2), (6, 3)]:
        res = []
        for seed in range(3):
            rings = make(C, D, seed)
            dist, states = solo_table(rings)
            start = [s for s in states if s[1] == 3]
            ds = [dist.get(s) for s in start]
            reach = [x for x in ds if x is not None]
            unre = 100 * (1 - len(reach) / len(ds))
            g = [play(rings, dist, 3, s) for s in range(60)]
            T = sum(x[0] for x in g) / len(g) / 3
            sb = [y for x in g for y in x[1]]
            st = 100 * sum(x[2] for x in g) / sum(x[0] for x in g)
            res.append((sum(reach) / max(1, len(reach)), max(reach) if reach else -1, unre, T, sum(sb) / max(1, len(sb)), st))
        m = [sum(r[i] for r in res) / len(res) for i in range(6)]
        print(f'C={C} D={D} | solo {m[0]:.1f}/{m[1]:.0f} unreach {m[2]:.0f}% | 3p turns/player {m[3]:.1f} setback {m[4]:+.2f} stalled {m[5]:.0f}%')
