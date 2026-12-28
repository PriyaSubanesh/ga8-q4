# instance: FG-BB9C0503B8    solver: z3 (pip install z3-solver)
import json

JOBS  = ["J1","J2","J3","J4","J5","J6","J7","J8","J9","J10","J11","J12",
         "J13","J14","J15","J16","J17","J18"]
LINES = ["M1","M2","M3","M4","M5","M6"]          # list position = priority tier
ROWS = [  # cost on M1..M6
 [11,2,7,11,9,9],[3,11,11,9,10,13],[11,13,11,13,1,13],[7,10,12,9,10,1],
 [7,1,10,12,12,10],[10,10,2,7,12,10],[11,7,11,11,7,1],[7,8,13,1,12,11],
 [2,10,10,7,7,8],[12,12,12,8,12,1],[12,8,12,12,2,11],[7,9,10,3,9,12],
 [9,12,7,7,11,1],[2,8,10,8,13,1],[7,7,1,9,13,11],[13,1,12,13,11,7],
 [9,12,1,9,10,7],[12,8,13,3,12,9]]
COST = {j: dict(zip(LINES, r)) for j, r in zip(JOBS, ROWS)}

ALLOWED = {                                      # Section B
 "J1":["M2","M4"], "J2":["M1","M5"], "J3":["M1","M5","M6"],
 "J4":["M2","M6"],                               # F bars M6, G waives the bar
 "J5":["M1","M2","M4","M6"], "J6":["M3","M4","M5"],
 "J7":["M2","M4","M5","M6"], "J8":["M1","M2","M4","M6"],
 "J9":["M1","M2","M4"], "J10":["M4","M6"], "J11":["M1","M3","M4","M5"],
 "J12":["M2","M4","M6"], "J13":["M2","M6"], "J14":["M1","M3","M6"],
 "J15":["M3","M4"], "J16":["M2","M4","M5","M6"], "J17":["M1","M3"],
 "J18":["M1","M2","M4","M6"]}
APART = [("J13","J2"),("J13","J16"),("J11","J2"),("J15","J9"),("J5","J6")]  # C
HIGHER = [("J15","J12"),("J6","J8"),("J2","J6"),("J1","J15")]               # D
CAP = 4                                          # Section A
M1_EXACT = 3                                     # Section E2
# Section E (use at least four lines) is guidance only: not encoded.

def solve():
    from z3 import Bool, Optimize, If, Sum, Not, And, sat, is_true
    x = {(j, m): Bool(f"{j}_{m}") for j in JOBS for m in LINES}
    b = lambda j, m: If(x[j, m], 1, 0)
    s = Optimize()
    for j in JOBS:
        s.add(Sum([b(j, m) for m in LINES]) == 1)
        for m in LINES:
            if m not in ALLOWED[j]:
                s.add(Not(x[j, m]))
    for m in LINES:
        s.add(Sum([b(j, m) for j in JOBS]) <= CAP)
    s.add(Sum([b(j, "M1") for j in JOBS]) == M1_EXACT)
    for p, q in APART:
        for m in LINES:
            s.add(Not(And(x[p, m], x[q, m])))
    for p, q in HIGHER:                          # tier(p) < tier(q)
        tier = lambda j: Sum([(i + 1) * b(j, m) for i, m in enumerate(LINES)])
        s.add(tier(p) < tier(q))
    s.minimize(Sum([COST[j][m] * b(j, m) for j in JOBS for m in LINES]))
    assert s.check() == sat
    model = s.model()
    return {j: m for j in JOBS for m in LINES if is_true(model.eval(x[j, m]))}

def check(a):
    bad = []
    if set(a) != set(JOBS): return ["jobs missing or extra"]
    bad += [f"{j} not cleared" for j in JOBS if a[j] not in ALLOWED[j]]
    used = list(a.values())
    bad += [f"{m} over capacity" for m in LINES if used.count(m) > CAP]
    if used.count("M1") != M1_EXACT: bad.append("M1 count")
    bad += [f"{p},{q} together" for p, q in APART if a[p] == a[q]]
    bad += [f"{p} not above {q}" for p, q in HIGHER
            if LINES.index(a[p]) >= LINES.index(a[q])]
    return bad

if __name__ == "__main__":
    a = solve()
    assert not check(a), check(a)
    print(json.dumps({"assignment": a,
                      "objective": sum(COST[j][a[j]] for j in JOBS),
                      "model_url": "PASTE-RAW-URL"}, indent=1))
