import os
import random
import subprocess
import sys
import time

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)
import main

EXAMPLES = "/tmp/aanx-mvc/examples"


def encode(graphs):
    parts = [str(len(graphs))]
    for n, edges in graphs:
        parts.append(f"{n} {len(edges)}")
        parts.extend(f"{u} {v}" for u, v in edges)
    return ("\n".join(parts) + "\n").encode()


def brute_force(adjacency):
    n = len(adjacency)
    independent = bytearray(1 << n)
    independent[0] = 1
    best = 0
    for mask in range(1, 1 << n):
        bit = mask & -mask
        v = bit.bit_length() - 1
        previous = mask ^ bit
        if independent[previous] and not (adjacency[v] & previous):
            independent[mask] = 1
            size = mask.bit_count()
            if size > best:
                best = size
    return n - best


def reference_cover(adjacency):
    n = len(adjacency)
    full = (1 << n) - 1
    complement = [full ^ row ^ (1 << v) for v, row in enumerate(adjacency)]

    def pieces(rows, vertices):
        result = []
        unseen = vertices
        while unseen:
            seed = unseen & -unseen
            unseen ^= seed
            piece = seed
            frontier = seed
            while frontier:
                bit = frontier & -frontier
                frontier ^= bit
                new = rows[bit.bit_length() - 1] & unseen
                unseen ^= new
                piece |= new
                frontier |= new
            result.append(piece)
        return result

    best = 0

    def color_sort(candidates):
        order = []
        bounds = []
        color = 0
        while candidates:
            color += 1
            available = candidates
            while available:
                bit = available & -available
                vertex = bit.bit_length() - 1
                order.append(vertex)
                bounds.append(color)
                candidates ^= bit
                available ^= bit
                available &= ~complement[vertex]
        return order, bounds

    def expand(size, candidates):
        nonlocal best
        order, bounds = color_sort(candidates)
        for index in range(len(order) - 1, -1, -1):
            if size + bounds[index] <= best:
                return
            bit = 1 << order[index]
            if candidates & bit:
                next_candidates = candidates & complement[order[index]]
                if next_candidates:
                    expand(size + 1, next_candidates)
                elif size + 1 > best:
                    best = size + 1
                candidates ^= bit

    for piece in pieces(complement, full):
        expand(0, piece)
    return n - best


def check_examples_and_io():
    for stem in ("ex1-brief", "ex2-edges", "p1-practice"):
        source = os.path.join(EXAMPLES, stem + ".in")
        expected = open(os.path.join(EXAMPLES, stem + ".out"), "rb").read()
        data = open(source, "rb").read()
        actual = main.solve(data).encode()
        assert actual == expected, stem + " direct"

        input_dir = os.path.join(ROOT, ".test-input")
        output_dir = os.path.join(ROOT, ".test-output")
        os.makedirs(input_dir, exist_ok=True)
        os.makedirs(output_dir, exist_ok=True)
        with open(os.path.join(input_dir, stem + ".in"), "wb") as stream:
            stream.write(data)
        env = os.environ.copy()
        env["MAKEFUN_INPUT_DIR"] = input_dir
        env["MAKEFUN_OUTPUT_DIR"] = output_dir
        subprocess.run(
            [sys.executable, "-P", "-s", os.path.join(ROOT, "main.py")],
            cwd=ROOT, env=env, check=True, stdout=subprocess.PIPE,
        )
        with open(os.path.join(output_dir, stem + ".out"), "rb") as stream:
            assert stream.read() == expected, stem + " env contract"
        os.remove(os.path.join(input_dir, stem + ".in"))
        os.remove(os.path.join(output_dir, stem + ".out"))

        env.pop("MAKEFUN_INPUT_DIR")
        env.pop("MAKEFUN_OUTPUT_DIR")
        fallback = subprocess.run(
            [sys.executable, "-P", "-s", os.path.join(ROOT, "main.py")],
            cwd=ROOT, env=env, input=data, stdout=subprocess.PIPE, check=True,
        )
        assert fallback.stdout == expected, stem + " stdin fallback"
    os.rmdir(os.path.join(ROOT, ".test-input"))
    os.rmdir(os.path.join(ROOT, ".test-output"))


def check_differential():
    rng = random.Random(420173)
    cases = []
    for n in range(1, 21):
        if n <= 8 or n in (10, 12, 14, 16, 18, 20):
            densities = (0.0, 0.1, 0.3, 0.5, 0.8, 1.0)
            for p in densities:
                cases.append((n, [
                    (u, v) for u in range(n) for v in range(u + 1, n)
                    if rng.random() < p
                ]))
    for _ in range(45):
        n = rng.randint(2, 20)
        p = rng.choice((0.05, 0.2, 0.35, 0.5, 0.7, 0.9))
        edges = [
            (u, v) for u in range(n) for v in range(u + 1, n)
            if rng.random() < p
        ]
        if edges and rng.random() < 0.7:
            edges.extend((v, u) if rng.random() < 0.5 else (u, v)
                         for u, v in edges[:min(len(edges), 12)])
        cases.append((n, edges))
    cases.extend([
        (20, []),
        (20, [(u, v) for u in range(20) for v in range(u + 1, 20)]),
        (20, [(0, 1), (1, 0), (0, 1), (2, 3)]),
    ])

    for index, (n, edges) in enumerate(cases):
        adjacency = [0] * n
        for u, v in edges:
            adjacency[u] |= 1 << v
            adjacency[v] |= 1 << u
        expected = brute_force(adjacency)
        actual = main.minimum_vertex_cover(adjacency)
        assert actual == expected, (index, n, actual, expected, "clique")

    return len(cases)


def random_regular(rng, n, degree):
    edges = {
        (min(v, (v + offset) % n), max(v, (v + offset) % n))
        for v in range(n) for offset in range(1, degree // 2 + 1)
    }
    if degree % 2:
        edges.update((v, v + n // 2) for v in range(n // 2))
    edges = list(edges)
    edge_set = set(edges)
    accepted = 0
    while accepted < 400:
        i, j = rng.sample(range(len(edges)), 2)
        a, b = edges[i]
        c, d = edges[j]
        if rng.randrange(2):
            c, d = d, c
        x = (min(a, d), max(a, d))
        y = (min(c, b), max(c, b))
        if len({a, b, c, d}) < 4 or x in edge_set or y in edge_set:
            continue
        edge_set.remove(edges[i])
        edge_set.remove(edges[j])
        edge_set.update((x, y))
        edges[i], edges[j] = x, y
        accepted += 1
    permutation = list(range(n))
    rng.shuffle(permutation)
    return n, [(permutation[u], permutation[v]) for u, v in edges]


def make_batches():
    rng = random.Random(20261215)
    batches = {}
    for d in (3, 5, 7, 9, 13):
        batches[f"regular d={d}"] = [random_regular(rng, 40, d) for _ in range(64)]
    for p in (0.15, 0.3, 0.5, 0.8):
        batches[f"G(40,{p})"] = [
            (40, [(u, v) for u in range(40) for v in range(u + 1, 40)
                  if rng.random() < p])
            for _ in range(64)
        ]
    batches["bipartite"] = [
        (40, [(u, v) for u in range(20) for v in range(20, 40)
              if rng.random() < 0.5])
        for _ in range(64)
    ]
    batches["trees"] = [
        (40, [(v, rng.randrange(v)) for v in range(1, 40)])
        for _ in range(64)
    ]
    batches["planted cover"] = []
    for _ in range(64):
        cover = set(rng.sample(range(40), 20))
        edges = [(u, v) for u in range(40) for v in range(u + 1, 40)
                 if (u in cover or v in cover) and rng.random() < 0.5]
        batches["planted cover"].append((40, edges))
    batches["cliques/cycles"] = []
    for _ in range(64):
        edges = []
        start = 0
        for size in (5, 5, 6, 6, 9, 9):
            vertices = list(range(start, start + size))
            if size % 2:
                edges.extend((vertices[i], vertices[(i + 1) % size])
                             for i in range(size))
            else:
                edges.extend((u, v) for i, u in enumerate(vertices)
                             for v in vertices[i + 1:])
            start += size
        batches["cliques/cycles"].append((40, edges))
    batches["circulant"] = [
        (40, sorted({(min(v, (v + offset) % 40), max(v, (v + offset) % 40))
                     for v in range(40) for offset in (1, 2, 5, 9)}))
        for _ in range(64)
    ]
    return batches


def benchmark():
    batches = make_batches()
    timings = {}
    print("family                 best of 5 ms / 64")
    print("---------------------- ---------------")
    for name, graphs in batches.items():
        data = encode(graphs)
        times = []
        for _ in range(5):
            start = time.process_time()
            main.solve(data)
            times.append((time.process_time() - start) * 1000)
        timings[name] = min(times)
        print(f"{name:22s} {timings[name]:13.2f}", flush=True)

    print("\nParse-only: practice %.3f ms; dense batch %.3f ms" % (
        min(parse_times(open(os.path.join(EXAMPLES, "p1-practice.in"), "rb").read()) for _ in range(5)),
        min(parse_times(encode(batches["G(40,0.8)"])) for _ in range(5)),
    ), flush=True)

    print("\nVertex-order trials (best of 5 ms / 64)")
    for name in ("regular d=3", "regular d=5", "regular d=7",
                 "G(40,0.15)"):
        graphs = batches[name]
        data = encode(graphs)
        for mode in ("ascending", "descending", "smallest-last",
                     "smallest-last-reverse", "row", "fixed"):
            samples = []
            for _ in range(5):
                start = time.process_time()
                main.solve(data, ordered_solver(mode))
                samples.append((time.process_time() - start) * 1000)
            print(f"{name:22s} {mode:22s} {min(samples):.2f}", flush=True)


    for name in ("regular d=3", "bipartite", "planted cover", "G(40,0.15)"):
        n, edges = batches[name][0]
        graph = [0] * n
        for u, v in edges:
            graph[u] |= 1 << v
            graph[v] |= 1 << u
        answer = int(main.solve(encode(batches[name][:1])).strip())
        assert answer == reference_cover(graph), name + " independent N=40 check"


def parse_times(data):
    samples = []
    for _ in range(5):
        start = time.process_time()
        main.solve(data, lambda adjacency: 0)
        samples.append((time.process_time() - start) * 1000)
    return min(samples)


def ordered_solver(mode):
    def solve_ordered(adjacency):
        n = len(adjacency)
        if mode in ("ascending", "descending"):
            order = sorted(
                range(n), key=lambda v: adjacency[v].bit_count(),
                reverse=(mode == "descending"),
            )
        elif mode.startswith("smallest-last"):
            active = (1 << n) - 1
            removal = []
            while active:
                scan = active
                chosen = -1
                minimum = n + 1
                while scan:
                    bit = scan & -scan
                    scan ^= bit
                    vertex = bit.bit_length() - 1
                    degree = (adjacency[vertex] & active).bit_count()
                    if degree < minimum:
                        chosen = vertex
                        minimum = degree
                removal.append(chosen)
                active &= ~(1 << chosen)
            order = removal[::-1] if mode.endswith("reverse") else removal
        elif mode == "row":
            order = sorted(range(n), key=adjacency.__getitem__)
        else:
            order = sorted(range(n), key=lambda v: (v * 17 + 13) % n)
        position = [0] * n
        for new, old in enumerate(order):
            position[old] = new
        reordered = [0] * n
        for new, old in enumerate(order):
            neighbors = adjacency[old]
            row = 0
            while neighbors:
                bit = neighbors & -neighbors
                neighbors ^= bit
                row |= 1 << position[bit.bit_length() - 1]
            reordered[new] = row
        return main.minimum_vertex_cover(reordered)
    return solve_ordered


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--bench":
        benchmark()
    else:
        check_examples_and_io()
        count = check_differential()
        print(f"examples: 3/3; brute-force differential: {count} graphs, 0 mismatches")
