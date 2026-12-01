"""Check the lazy switch reference against an exhaustively enumerable graph."""
import argparse
from collections import Counter
from itertools import combinations, product
from math import isclose
from pathlib import Path
import struct
import subprocess


def calculate(edges):
    a = {item for sharer, item in edges if sharer == 0}
    b = {item for sharer, item in edges if sharer == 1}
    return len(a), len(b), len(a & b)


def verify(binary):
    degrees = (2, 2, 2)
    item_degrees = (2, 2, 1, 1)
    states = set()
    for ranked in product(*(combinations(range(4), size) for size in degrees)):
        edges = frozenset((s, item) for s, row in enumerate(ranked) for item in row)
        if tuple(sum(item == p for _, item in edges) for p in range(4)) == item_degrees:
            states.add(edges)
    transitions = {}
    for state in states:
        moves = Counter({state: len(state)**2})
        for (a,p), (b,q) in product(state, repeat=2):
            if a != b and p != q and (a,q) not in state and (b,p) not in state:
                dest = (state - {(a,p),(b,q)}) | {(a,q),(b,p)}
                assert dest in states
            else:
                dest = state
            moves[dest] += 1
        transitions[state] = moves
        assert sum(moves.values()) == 2*len(state)**2
    for state, moves in transitions.items():
        for dest, n in moves.items():
            assert transitions[dest][state] == n
    component = {next(iter(states))}
    while (border := {d for s in component for d in transitions[s]} - component):
        component |= border
    assert component == states
    expected = Counter(map(calculate, states))
    graph = sorted(min(states, key=lambda state: sorted(state)))
    payload = struct.pack("<3Q", len(graph), 3, 4)
    payload += struct.pack("<6I", *(s for s,_ in graph))
    payload += struct.pack("<6I", *(p for _,p in graph))
    payload += struct.pack("<6I", *(0 if s == 2 else s+1 for s,_ in graph))
    for start in ("observed", "greedy"):
        p = subprocess.run([str(binary.resolve()), "25000", "1261", start],
                           input=payload, capture_output=True, check=True)
        lines = [list(map(int, ln.split())) for ln in p.stdout.splitlines()]
        assert len(lines) == 25001
        if start == "observed":
            assert tuple(lines[0][2:]) == calculate(graph)
        observed = Counter(tuple(r[2:]) for r in lines[1001:])
        assert set(observed) == set(expected)
        for key, count in expected.items():
            assert isclose(observed[key]/24000, count/len(states), abs_tol=.03)
    print(f"Verified symmetric transitions across {len(states)} states and both compiled starts")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("binary", type=Path)
    verify(p.parse_args().binary)
