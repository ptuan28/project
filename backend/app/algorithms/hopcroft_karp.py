"""T2: Hopcroft–Karp Maximum Cardinality Bipartite Matching.

Time complexity:  O(E * sqrt(V))
Space complexity: O(V + E)
"""

from __future__ import annotations

from collections import deque
from typing import Any

_INF = 10**12


def hopcroft_karp(
    left_nodes: list[int],
    right_nodes: list[int],
    adj: dict[int, list[int]],
) -> tuple[dict[int, int], dict[str, Any]]:
    """Find maximum cardinality matching in bipartite graph G = (L U R, E)."""
    pair_u: dict[int, int | None] = {u: None for u in left_nodes}
    pair_v: dict[int, int | None] = {v: None for v in right_nodes}
    dist: dict[int | None, int] = {}

    def bfs() -> bool:
        queue: deque[int] = deque()
        for u in left_nodes:
            if pair_u[u] is None:
                dist[u] = 0
                queue.append(u)
            else:
                dist[u] = _INF
        dist[None] = _INF
        while queue:
            u = queue.popleft()
            if dist[u] < dist[None]:
                for v in adj.get(u, ()):
                    if v not in pair_v:
                        continue
                    pu = pair_v[v]
                    if dist.get(pu, _INF) == _INF:
                        dist[pu] = dist[u] + 1
                        if pu is not None:
                            queue.append(pu)
        return dist[None] != _INF

    def dfs(u: int | None) -> bool:
        if u is None:
            return True
        for v in adj.get(u, ()):
            if v not in pair_v:
                continue
            pu = pair_v[v]
            if dist.get(pu, _INF) == dist[u] + 1:
                if dfs(pu):
                    pair_v[v] = u
                    pair_u[u] = v
                    return True
        dist[u] = _INF
        return False

    phases = 0
    matching_size = 0
    while bfs():
        phases += 1
        for u in left_nodes:
            if pair_u[u] is None and dfs(u):
                matching_size += 1

    matching = {u: v for u, v in pair_u.items() if v is not None}
    num_edges = sum(len(vs) for vs in adj.values())
    stats = {
        "matching_size": matching_size,
        "phases": phases,
        "num_left": len(left_nodes),
        "num_right": len(right_nodes),
        "num_edges": num_edges,
        "time_complexity": "O(E * sqrt(V))",
        "space_complexity": "O(V + E)",
    }
    return matching, stats


def hopcroft_karp_many_to_one(
    student_prefs: dict[int, list[int]],
    position_prefs: dict[int, list[int]],
    quotas: dict[int, int],
) -> tuple[dict[int, int], dict[str, Any]]:
    """Reduce many-to-one bipartite matching with quotas to 1-to-1 via slot cloning."""
    left_nodes = list(student_prefs.keys())
    right_nodes: list[int] = []
    slot_to_pos: dict[int, int] = {}
    pos_to_slots: dict[int, list[int]] = {}
    next_slot_id = 0
    for p, q in quotas.items():
        pos_to_slots[p] = []
        for _ in range(max(0, q)):
            right_nodes.append(next_slot_id)
            slot_to_pos[next_slot_id] = p
            pos_to_slots[p].append(next_slot_id)
            next_slot_id += 1

    # An edge (s, p) is admissible if s lists p and (p lists s OR position_prefs[p] is empty)
    pos_accepts = {p: set(slist) for p, slist in position_prefs.items()}
    adj: dict[int, list[int]] = {}
    for s, plist in student_prefs.items():
        slots: list[int] = []
        for p in plist:
            if p not in pos_to_slots:
                continue
            accepted = pos_accepts.get(p)
            if accepted is not None and len(accepted) > 0 and s not in accepted:
                continue
            slots.extend(pos_to_slots[p])
        adj[s] = slots

    raw_matching, stats = hopcroft_karp(left_nodes, right_nodes, adj)
    matching = {s: slot_to_pos[slot] for s, slot in raw_matching.items()}
    stats["expanded_slots"] = len(right_nodes)
    return matching, stats
