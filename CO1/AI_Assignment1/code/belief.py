"""Task 12: robot knows only that it is at one of k junctions (6x6 ward floor)."""
import csv, random
from collections import deque

SIZE, DOCK = 6, (0, 0)
WALLS = {(1, 1), (1, 4), (2, 2), (3, 4), (4, 1), (4, 2), (5, 4)}
MOVES = {"N": (-1, 0), "S": (1, 0), "W": (0, -1), "E": (0, 1)}
FREE = [(r, c) for r in range(SIZE) for c in range(SIZE) if (r, c) not in WALLS]


def move(cell, a):
    nxt = (cell[0] + MOVES[a][0], cell[1] + MOVES[a][1])
    return nxt if nxt in FREE else cell          # bumping a wall: stay


def percept(cell):
    """Local sensor: which sides are blocked, plus a docking-station beacon."""
    return tuple(move(cell, a) == cell for a in MOVES) + (cell == DOCK,)


def split(belief):
    groups = {}
    for cell in belief:
        groups.setdefault(percept(cell), set()).add(cell)
    return [frozenset(g) for g in groups.values()]


GOAL = frozenset([DOCK])


def sensorless(start):
    """BFS over belief states. Returns (beliefs generated, shortest plan)."""
    q, plan = deque([start]), {start: ""}
    while q:
        b = q.popleft()
        if b == GOAL:
            return len(plan), plan[b]
        for a in MOVES:
            nb = frozenset(move(c, a) for c in b)
            if nb not in plan:
                plan[nb] = plan[b] + a
                q.append(nb)
    return len(plan), None


def with_sensor(start):
    """AND-OR search: minimum worst-case number of moves of a conditional plan."""
    first = split(start)
    seen, q, succ = set(first), deque(first), {}
    while q:
        b = q.popleft()
        if b == GOAL:
            continue
        succ[b] = [split({move(c, a) for c in b}) for a in MOVES]
        for outcomes in succ[b]:
            for o in outcomes:
                if o not in seen:
                    seen.add(o)
                    q.append(o)
    value, changed = {GOAL: 0}, True
    while changed:                               # backward induction
        changed = False
        for b, actions in succ.items():
            for outcomes in actions:
                if all(o in value for o in outcomes):
                    v = 1 + max(value[o] for o in outcomes)
                    if v < value.get(b, 10**9):
                        value[b], changed = v, True
    return len(seen), max(value[b] for b in first)


rows = []
print(f"Junctions n={len(FREE)}, seed=42, 10 random trials per k (mean values)")
print(f"{'k':>2}{'no-sensor beliefs':>19}{'plan len':>10}{'sensor beliefs':>16}{'worst plan':>12}")
rng = random.Random(42)
for k in (2, 4, 8):
    tot = [0, 0, 0, 0]
    for _ in range(10):
        start = frozenset(rng.sample(FREE, k))
        g1, plan = sensorless(start)
        s = set(start)
        for a in plan:
            s = {move(c, a) for c in s}
        assert s == {DOCK}
        g2, worst = with_sensor(start)
        for i, x in enumerate((g1, len(plan), g2, worst)):
            tot[i] += x
    m = [x / 10 for x in tot]
    rows.append([k] + m)
    print(f"{k:>2}{m[0]:>19.1f}{m[1]:>10.1f}{m[2]:>16.1f}{m[3]:>12.1f}")
with open("../outputs/belief.csv", "w", newline="") as fh:
    csv.writer(fh).writerows([["k", "nosensor_beliefs", "nosensor_len", "sensor_beliefs", "sensor_len"]] + rows)
