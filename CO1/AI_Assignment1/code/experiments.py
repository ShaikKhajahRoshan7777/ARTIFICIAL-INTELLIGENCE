"""Tests and performance measurements (seed 42)."""
import csv, random, time
from search import ALGOS, build_graph, height, path_cost

SIZES = [1_000, 10_000, 100_000, 1_000_000]
RUNS, SEED = 5, 42


def valid(adj, p, s, g):
    return p[0] == s and p[-1] == g and all(any(v == b for v, _ in adj[a]) for a, b in zip(p, p[1:]))


rows = []
for n in SIZES:
    t = time.perf_counter()
    adj = build_graph(n, SEED)
    build = time.perf_counter() - t
    rng = random.Random(SEED)
    cases = {"best": 1, "average": rng.randrange(n // 2, n), "worst": n - 1,
             "unreachable": n, "start=goal": 0}
    print(f"\n=== N={n:,}  seed={SEED}  height={height(n)}  preprocessing={build:.3f}s ===")
    print(f"{'case':12}{'algo':6}{'generated':>10}{'expanded':>10}{'frontier':>9}{'depth':>6}{'cost':>5}{'optimal':>8}{'ms':>10}")
    for case, g in cases.items():
        ref = ALGOS["UCS"](adj, 0, g)[0]
        opt = None if ref is None else path_cost(adj, ref)
        for name, f in ALGOS.items():
            t = time.perf_counter()
            for _ in range(RUNS):
                p, st = f(adj, 0, g, height(n))
            ms = (time.perf_counter() - t) * 1000 / RUNS
            if g == n:
                assert p is None
                depth, cost, isopt = "-", "-", "-"
            else:
                assert valid(adj, p, 0, g)
                depth, cost = len(p) - 1, path_cost(adj, p)
                isopt = "yes" if cost == opt else "no"
            rows.append(dict(N=n, case=case, algo=name, goal=g, **st, depth=depth,
                             cost=cost, optimal=isopt, ms=round(ms, 3), build_s=round(build, 3)))
            print(f"{case:12}{name:6}{st['generated']:>10}{st['expanded']:>10}{st['frontier']:>9}{depth:>6}{cost:>5}{isopt:>8}{ms:>10.3f}")

with open("../outputs/results.csv", "w", newline="") as fh:
    w = csv.DictWriter(fh, rows[0].keys())
    w.writeheader()
    w.writerows(rows)
print("\nALL TESTS PASSED")
