"""Cheap-detour test: the fewest moves is not always the shortest travel time."""
from search import ALGOS, path_cost

# 0 = pharmacy, 1 = ward, 2 = side corridor
adj = [[(1, 10), (2, 1)], [(0, 10), (2, 1)], [(0, 1), (1, 1)]]
for name, f in ALGOS.items():
    p, _ = f(adj, 0, 1, 2)
    print(f"{name:6} path={p}  moves={len(p) - 1}  travel time={path_cost(adj, p)}")
