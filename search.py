"""Algoritma pencarian jalur (ditulis sendiri): BFS dan A*."""
import heapq
import time
from collections import deque
from dataclasses import dataclass


@dataclass
class Result:
    found: bool
    path: list
    steps: int
    cost: int
    expanded: int
    time_ms: float


def _finish(world, parent, goal, expanded, t0):
    ms = (time.perf_counter() - t0) * 1000
    if goal not in parent:
        return Result(False, [], 0, 0, expanded, ms)
    path, p = [], goal
    while p is not None:
        path.append(p)
        p = parent[p]
    path.reverse()
    cost = sum(world.cost(q) for q in path[1:])
    return Result(True, path, len(path) - 1, cost, expanded, ms)


def bfs(world, start, goal):
    """Langkah paling sedikit, tetapi mengabaikan biaya medan."""
    t0 = time.perf_counter()
    parent = {start: None}
    queue = deque([start])
    expanded = 0
    while queue:
        u = queue.popleft()
        expanded += 1
        if u == goal:
            break
        for v in world.neighbors(u):
            if v not in parent:
                parent[v] = u
                queue.append(v)
    return _finish(world, parent, goal, expanded, t0)


def astar(world, start, goal):
    """Biaya total minimum. h = Manhattan x biaya langkah terkecil (admissible & konsisten)."""
    t0 = time.perf_counter()

    def h(p):
        return world.min_cost * (abs(p[0] - goal[0]) + abs(p[1] - goal[1]))

    g_best = {start: 0}
    parent = {start: None}
    heap = [(h(start), 0, start)]
    closed = set()
    expanded = 0
    while heap:
        _, g, u = heapq.heappop(heap)
        if u in closed:
            continue
        closed.add(u)
        expanded += 1
        if u == goal:
            break
        for v in world.neighbors(u):
            ng = g + world.cost(v)
            if ng < g_best.get(v, float("inf")):
                g_best[v] = ng
                parent[v] = u
                heapq.heappush(heap, (ng + h(v), ng, v))
    return _finish(world, parent, goal, expanded, t0)


ALGOS = {"astar": astar, "bfs": bfs}
