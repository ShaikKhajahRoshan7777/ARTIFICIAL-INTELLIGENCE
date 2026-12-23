"""CSA17 Assignment 1: hospital robot search (BFS, recursive IDDFS, UCS)."""
import heapq
import random
from collections import deque

B = 4  # corridors branching from each junction


def build_graph(n, seed=42, cross=0.01):
    """Adjacency list: 4-ary hospital tree + 1% cross corridors + 1 closed ward (id n)."""
    rng = random.Random(seed)
    adj = [[] for _ in range(n + 1)]          # node n is isolated (unreachable)

    def link(u, v):
        cost = rng.randint(1, 10)             # travel time of the corridor
        adj[u].append((v, cost))
        adj[v].append((u, cost))

    for v in range(1, n):
        link((v - 1) // B, v)
    for _ in range(int(n * cross)):
        u = rng.randrange(1, n - 1)
        link(u, u + 1)
    return adj


def height(n):
    """Depth of the deepest junction from the pharmacy (a safe depth limit)."""
    h, v = 0, n - 1
    while v:
        v, h = (v - 1) // B, h + 1
    return h


def _path(parent, goal):
    path = [goal]
    while parent[path[-1]] is not None:
        path.append(parent[path[-1]])
    return path[::-1]


def bfs(adj, s, g, limit=None):
    """Iterative breadth-first search (FIFO queue)."""
    st = dict(generated=1, expanded=0, frontier=1)
    if s == g:
        return [s], st
    parent, q = {s: None}, deque([s])
    while q:
        u = q.popleft()
        st["expanded"] += 1
        for v, _ in adj[u]:
            st["generated"] += 1
            if v not in parent:
                parent[v] = u
                if v == g:
                    return _path(parent, g), st
                q.append(v)
        st["frontier"] = max(st["frontier"], len(q))
    return None, st


def iddfs(adj, s, g, limit):
    """Iterative deepening using recursive depth-limited DFS."""
    st = dict(generated=0, expanded=0, frontier=1)
    path, on_path = [s], {s}

    def dls(u, remaining):
        if u == g:
            return True
        if remaining == 0:
            return False
        st["expanded"] += 1
        for v, _ in adj[u]:
            st["generated"] += 1
            if v not in on_path:              # cycle check on current path only
                path.append(v)
                on_path.add(v)
                st["frontier"] = max(st["frontier"], len(path))
                if dls(v, remaining - 1):
                    return True
                path.pop()
                on_path.discard(v)
        return False

    for depth in range(limit + 1):
        st["generated"] += 1
        if dls(s, depth):
            return path[:], st
    return None, st


def ucs(adj, s, g, limit=None):
    """Uniform-cost search (priority queue ordered by travel time)."""
    st = dict(generated=1, expanded=0, frontier=1)
    best, parent, pq = {s: 0}, {s: None}, [(0, s)]
    while pq:
        cost, u = heapq.heappop(pq)
        if cost > best[u]:
            continue                          # stale entry
        if u == g:
            return _path(parent, g), st
        st["expanded"] += 1
        for v, w in adj[u]:
            st["generated"] += 1
            if cost + w < best.get(v, float("inf")):
                best[v], parent[v] = cost + w, u
                heapq.heappush(pq, (cost + w, v))
        st["frontier"] = max(st["frontier"], len(pq))
    return None, st


def path_cost(adj, path):
    return sum(min(w for v, w in adj[a] if v == b) for a, b in zip(path, path[1:]))


ALGOS = {"BFS": bfs, "IDDFS": iddfs, "UCS": ucs}
