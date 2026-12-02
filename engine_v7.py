"""Engine v6 = v4 (depth-7, house PST+trade) + killer/history move ordering.
No iterative deepening (that caused greedy collapse). Fixed depth, fixed node budget: deterministic.
"""
import json, os, sys, urllib.request, urllib.error

FILES = "abcdefgh"

def post(path, body):
    env = os.environ.get("MAKEFUN_ENV_URL") or sys.exit("no env")
    req = urllib.request.Request(env + path, json.dumps(body).encode(),
                                 {"content-type": "application/json"})
    try:
        with urllib.request.urlopen(req) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        sys.exit(f"{path}: HTTP {e.code} {e.read().decode(errors='replace')}")

def sq(name):
    f = FILES.index(name[0]); r = int(name[1]) - 1
    return r * 4 + f // 2

def name(i):
    r, c = divmod(i, 4)
    return FILES[2 * c + r % 2] + str(r + 1)

def board_of(pos):
    return list(pos.split()[0])

def dests(i, king, side):
    r, c = divmod(i, 4); f = 2*c + r%2
    out = []
    for dr, df in ((-1,-1),(-1,1),(1,-1),(1,1)):
        if not king and ((side == "b" and dr < 0) or (side == "w" and dr > 0)):
            continue
        nr, nf = r+dr, f+df
        if 0 <= nr < 8 and 0 <= nf < 8:
            out.append((nr*4 + nf//2, dr, df))
    return out

def jumps(b, cur, path, taken, king, side):
    out = []
    for mid, dr, df in dests(cur, king, side):
        if b[mid] == "." or b[mid].lower() == side:
            continue
        r, c = divmod(cur, 4); f = 2*c + r%2
        lr, lf = r+2*dr, f+2*df
        if not (0 <= lr < 8 and 0 <= lf < 8):
            continue
        land = lr*4 + lf//2
        if b[land] != ".":
            continue
        crowned = (not king) and ((side == "b" and lr == 7) or (side == "w" and lr == 0))
        nb = b[:]; nb[path[0]] = "."; nb[mid] = "."
        more = [] if crowned else jumps(nb, land, path+(land,), taken+(mid,), king, side)
        out.extend(more or [(path+(land,), taken+(mid,))])
    return out

def moves(b, side):
    caps = []
    for i, p in enumerate(b):
        if p == "." or p.lower() != side:
            continue
        caps.extend(jumps(b, i, (i,), (), p.isupper(), side))
    if caps:
        return caps
    steps = []
    for i, p in enumerate(b):
        if p == "." or p.lower() != side:
            continue
        for mid, dr, df in dests(i, p.isupper(), side):
            if b[mid] == ".":
                steps.append(((i, mid), ()))
    return steps

def apply(b, mv):
    path, taken = mv
    nb = b[:]
    p = nb[path[0]]
    nb[path[0]] = "."
    for t in taken:
        nb[t] = "."
    r = path[-1] // 4
    if p == "b" and r == 7: p = "B"
    elif p == "w" and r == 0: p = "W"
    nb[path[-1]] = p
    return nb

def move_str(mv):
    return "".join(name(i) for i in mv[0])

ADV = [0,0,2,4,7,11,16,0]
MP = [0]*32; KP = [0]*32
for _s in range(32):
    _r = _s >> 2; _f = (_s & 3)*2 + (_r & 1)
    _m = ADV[_r]
    if 2 <= _r <= 5 and 2 <= _f <= 5: _m += 3
    if _f == 0 or _f == 7: _m -= 1
    if _r == 0: _m += 8 if (_f == 2 or _f == 6) else (4 if _f == 4 else 0)
    MP[_s] = _m
    KP[_s] = 3*(min(_f,7-_f) + min(_r,7-_r)) - 6

def evaluate(b):
    mat = 0; pos = 0; pc = 0
    for i, p in enumerate(b):
        if p == ".": continue
        pc += 1
        k = p.isupper()
        v = 175 if k else 100
        if p in "bB":
            mat += v; pos += KP[i] if k else MP[i]
        else:
            j = 31-i
            mat -= v; pos -= KP[j] if k else MP[j]
    return mat + pos + mat*(24-pc)//96

INF = 10**7
nodes = 0
LIMIT = 130000
TT = {}
KILL = {}
HIST = {}

def search(b, side, depth, alpha, beta, ply):
    global nodes
    nodes += 1
    if nodes > LIMIT:
        return evaluate(b) if side == "b" else -evaluate(b)
    key = ("".join(b), side)
    hit = TT.get(key)
    if hit and hit[0] >= depth:
        _, v, flag, _ = hit
        if flag == 0: return v
        if flag == 1 and v >= beta: return v
        if flag == 2 and v <= alpha: return v
    ms = moves(b, side)
    if not ms: return -INF + ply
    if depth <= 0:
        if not ms[0][1] or ply > 12:
            return evaluate(b) if side == "b" else -evaluate(b)
        depth = 1
    if nodes > LIMIT:
        return evaluate(b) if side == "b" else -evaluate(b)
    bm = hit[3] if hit else None
    km = KILL.get(ply)
    def sk(m):
        if m == bm: return 1 << 30
        if m == km: return 1 << 20
        return (len(m[1]) << 10) + HIST.get((side, m[0][0], m[0][-1]), 0)
    ms.sort(key=sk, reverse=True)
    best = -INF; bm = ms[0]; a0 = alpha
    for mv in ms:
        nb = apply(b, mv)
        sc = -search(nb, "w" if side == "b" else "b", depth-1, -beta, -alpha, ply+1)
        if sc > best:
            best, bm = sc, mv
        if best > alpha: alpha = best
        if alpha >= beta:
            if not mv[1]:
                KILL[ply] = mv
                hk = (side, mv[0][0], mv[0][-1])
                HIST[hk] = HIST.get(hk, 0) + depth*depth
            break
    flag = 0 if a0 < best < beta else (1 if best >= beta else 2)
    TT[key] = (depth, best, flag, bm)
    return best

def choose(pos, legal):
    global nodes, TT, KILL, HIST
    b = board_of(pos)
    side = pos.split()[1]
    allm = moves(b, side)
    bys = {move_str(m): m for m in allm}
    cands = [bys[s] for s in legal if s in bys]
    if len(cands) != len(legal):
        cands = [(tuple(sq(s[i:i+2]) for i in range(0,len(s),2)), ()) for s in legal]
        allm = []
    if len(cands) == 1: return legal[0]
    nodes = 0; TT = {}; KILL = {}; HIST = {}
    alpha = -INF; scores = []
    for mv in cands:
        nb = apply(b, mv)
        sc = -search(nb, "w" if side == "b" else "b", 7, -INF, -alpha, 1)
        scores.append((sc, mv))
        if sc > alpha: alpha = sc
    bestmv = max(scores, key=lambda x: x[0])[1]
    return move_str(bestmv)

def main():
    while True:
        g = post("/game", {})
        if g["status"] == "done": break
        while g["status"] == "your_move":
            mv = choose(g["position"], g["legal_moves"])
            g = post("/move", {"game": g["game"], "move": mv})
        print(f"game {g['game']} {g['outcome']} {g['reason']} lvl={g.get('opponent_name')}", file=sys.stderr)
    print(f"done {g.get('wins')}W {g.get('draws')}D {g.get('losses')}L", file=sys.stderr)

if __name__ == "__main__":
    main()
