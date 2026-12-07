from collections import defaultdict

def index(rows):
    h = defaultdict(set)
    for a,b in rows: h[a].add(b)
    return h

def hash_join(left, right):
    h = index(right)
    return [p+(b,) for p in left for b in h.get(p[-1], ())]

def sequential(relations, stats=None):
    out = list(relations[0])
    for r in relations[1:]:
        out = hash_join(out,r)
        if stats is not None: stats.append(len(out))
    return out

def reduced_chain(relations):
    # Each row shares its last attribute with the next row's first.
    rs = [list(r) for r in relations]
    for i in range(len(rs)-2,-1,-1):
        keys = {r[0] for r in rs[i+1]}
        rs[i] = [r for r in rs[i] if r[-1] in keys]
    for i in range(1,len(rs)):
        keys = {r[-1] for r in rs[i-1]}
        rs[i] = [r for r in rs[i] if r[0] in keys]
    return sequential(rs)

SCHEMAS = [(0,1),(1,2),(0,2)] + [(i,i+1) for i in range(2,9)]

def generic_join(relations, schemas=SCHEMAS):
    n = max(max(s) for s in schemas)+1
    constraints = [[] for _ in range(n)]
    for (a,b),r in zip(schemas,relations,strict=True):
        assert a<b
        h = index(r)
        constraints[a].append((None,set(h)))
        constraints[b].append((a,h))
    out=[]
    def visit(p):
        if len(p)==n:
            out.append(p); return
        sets = [obj if a is None else obj.get(p[a],set()) for a,obj in constraints[len(p)]]
        smallest=min(sets,key=len)
        for v in smallest:
            if all(v in s for s in sets): visit(p+(v,))
    visit(())
    return out

def ghw(relations):
    # Triangle bag: integral cover R1,R2; enforce R3.
    r3=set(relations[2])
    triangle=[(a,b,c) for a,b,c in hash_join(relations[0],relations[1]) if (a,c) in r3]
    return reduced_chain([triangle,*relations[3:]])

def fhw(relations):
    # Triangle bag: fractional cover (1/2,1/2,1/2).
    triangle=generic_join(relations[:3],SCHEMAS[:3])
    return reduced_chain([triangle,*relations[3:]])
