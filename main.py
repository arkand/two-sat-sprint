#!/usr/bin/env python3
"""Fast 2-SAT solver for make.fun's 64-Instance 2-SAT Sprint.

Reads a batch from /input/<id>.in and writes /output/<id>.out
(the grader's mode; stdin is closed there). When /input holds no
.in file, reads stdin and prints to stdout, so the listing's
sample check `python3 main.py < sample.txt` also works.

Method: implication graph + iterative Kosaraju SCC.
Literal x (1-based variable) -> node 2*(x-1); literal -x -> 2*(x-1)+1.
Negation is node ^ 1. Clause (a OR b) adds edges (!a -> b) and
(!b -> a). UNSAT iff some variable and its negation share an SCC.
Stdlib only, Python 3.13.
"""
import os
import sys


def solve_one(n, graph, rgraph):
    v_count = n * 2
    visited = bytearray(v_count)
    order = []
    order_append = order.append
    # First pass: postorder, iterative DFS with an explicit
    # neighbour index per stack frame. (A marker stack that marks
    # a node visited at push time is wrong here: a node pushed
    # early but not yet explored can be skipped by a later node
    # that points at it, finishing that later node first.)
    for start in range(v_count):
        if visited[start]:
            continue
        visited[start] = 1
        stack_v = [start]
        stack_i = [0]
        while stack_v:
            v = stack_v[-1]
            i = stack_i[-1]
            neighbours = graph[v]
            if i < len(neighbours):
                stack_i[-1] = i + 1
                w = neighbours[i]
                if not visited[w]:
                    visited[w] = 1
                    stack_v.append(w)
                    stack_i.append(0)
            else:
                order_append(v)
                stack_v.pop()
                stack_i.pop()
    # Second pass: components on the reverse graph.
    comp = [-1] * v_count
    label = 0
    for v in reversed(order):
        if comp[v] != -1:
            continue
        comp[v] = label
        stack = [v]
        while stack:
            u = stack.pop()
            for w in rgraph[u]:
                if comp[w] == -1:
                    comp[w] = label
                    stack.append(w)
        label += 1
    for i in range(n):
        if comp[i * 2] == comp[i * 2 + 1]:
            return "UNSAT"
    return "SAT"


def solve_data(data):
    if not data:
        return []
    nums = list(map(int, data.split()))
    if not nums:
        return []
    t = nums[0]
    pos = 1
    out = []
    for _ in range(t):
        if pos + 1 >= len(nums):
            break
        n = nums[pos]
        m = nums[pos + 1]
        pos += 2
        v_count = n * 2
        graph = [[] for _ in range(v_count)]
        rgraph = [[] for _ in range(v_count)]
        for _ in range(m):
            a = nums[pos]
            b = nums[pos + 1]
            pos += 2
            if a == -b:
                continue  # tautology: always true
            # node for literal a / b
            na = 2 * (a - 1) if a > 0 else 2 * (-a - 1) + 1
            nb = 2 * (b - 1) if b > 0 else 2 * (-b - 1) + 1
            if a == b:
                # unit clause: !a -> a only
                graph[na ^ 1].append(na)
                rgraph[na].append(na ^ 1)
            else:
                graph[na ^ 1].append(nb)
                rgraph[nb].append(na ^ 1)
                graph[nb ^ 1].append(na)
                rgraph[na].append(nb ^ 1)
        out.append(solve_one(n, graph, rgraph))
    return out


def main():
    in_dir = "/input"
    if os.path.isdir(in_dir):
        try:
            names = sorted(f for f in os.listdir(in_dir) if f.endswith(".in"))
        except OSError:
            names = []
        if names:
            in_path = os.path.join(in_dir, names[0])
            stem = names[0][:-3]
            out_dir = "/output"
            os.makedirs(out_dir, exist_ok=True)
            with open(in_path, "rb") as fh:
                data = fh.read()
            result = solve_data(data)
            with open(os.path.join(out_dir, stem + ".out"), "wb") as fh:
                fh.write(("\n".join(result) + "\n").encode() if result else b"")
            return
    data = sys.stdin.buffer.read()
    result = solve_data(data)
    if result:
        sys.stdout.write("\n".join(result) + "\n")


if __name__ == "__main__":
    main()
