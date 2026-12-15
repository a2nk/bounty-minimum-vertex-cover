import os
import sys


def minimum_vertex_cover(adjacency):
    n = len(adjacency)
    if not n:
        return 0

    edge_count = sum(row.bit_count() for row in adjacency) >> 1
    if n >= 24 and edge_count > n and edge_count * 10 < n * (n - 1):
        degrees = [row.bit_count() for row in adjacency]
        if max(degrees) - min(degrees) >= 2:
            order = sorted(range(n), key=degrees.__getitem__)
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
            adjacency = reordered

    bit_length = int.bit_length

    def components(rows, vertices):
        pieces = []
        unseen = vertices
        while unseen:
            seed = unseen & -unseen
            unseen ^= seed
            piece = seed
            frontier = seed
            while frontier:
                bit = frontier & -frontier
                frontier ^= bit
                new = rows[bit_length(bit) - 1] & unseen
                unseen ^= new
                piece |= new
                frontier |= new
            pieces.append(piece)
        return pieces

    def tree_cover(vertices):
        root_bit = vertices & -vertices
        root = bit_length(root_bit) - 1
        parent = [-2] * n
        take = [0] * n
        skip = [0] * n
        parent[root] = -1
        order = [root]
        for v in order:
            children = adjacency[v] & vertices
            while children:
                bit = children & -children
                children ^= bit
                child = bit_length(bit) - 1
                if child != parent[v]:
                    parent[child] = v
                    order.append(child)
        for v in reversed(order):
            children = adjacency[v] & vertices
            take[v] = 1
            while children:
                bit = children & -children
                children ^= bit
                child = bit_length(bit) - 1
                if parent[child] == v:
                    take[v] += min(take[child], skip[child])
                    skip[v] += take[child]
        return min(take[root], skip[root])

    def maximum_clique(rows, vertices):
        best = 0
        order = []
        bounds = []

        def color_sort(candidates):
            adjacent = rows
            vertex_index = bit_length
            remaining = candidates
            color = 0
            while remaining:
                color += 1
                available = remaining
                while available:
                    bit = available & -available
                    vertex = vertex_index(bit) - 1
                    order.append(vertex)
                    bounds.append(color)
                    remaining ^= bit
                    available ^= bit
                    available &= ~adjacent[vertex]
        def expand(size, candidates):
            nonlocal best
            start = len(order)
            color_sort(candidates)
            index = len(order) - 1
            while index >= start:
                if size + bounds[index] <= best:
                    break
                vertex = order[index]
                bit = 1 << vertex
                if candidates & bit:
                    next_candidates = candidates & rows[vertex]
                    if next_candidates:
                        expand(size + 1, next_candidates)
                    elif size + 1 > best:
                        best = size + 1
                    candidates ^= bit
                index -= 1
            del order[start:]
            del bounds[start:]

        for piece in components(rows, vertices):
            expand(0, piece)
        return best

    def solve_component(vertices):
        size = vertices.bit_count()
        if size <= 1:
            return 0
        edge_count = 0
        isolated = 0
        leaf_neighbor = 0
        scan = vertices
        while scan:
            bit = scan & -scan
            scan ^= bit
            neighbors = adjacency[bit_length(bit) - 1] & vertices
            degree = neighbors.bit_count()
            edge_count += degree
            if degree == 0:
                isolated |= bit
            elif degree == 1 and not leaf_neighbor:
                leaf_neighbor = neighbors
        edge_count >>= 1
        if edge_count == size - 1:
            return tree_cover(vertices)

        active = vertices
        forced = 0
        while active:
            if active != vertices:
                isolated = 0
                leaf_neighbor = 0
                scan = active
                while scan:
                    bit = scan & -scan
                    scan ^= bit
                    neighbors = adjacency[bit_length(bit) - 1] & active
                    degree = neighbors.bit_count()
                    if degree == 0:
                        isolated |= bit
                    elif degree == 1:
                        leaf_neighbor = neighbors
                        break
            if leaf_neighbor:
                active &= ~leaf_neighbor
                forced += 1
            elif isolated:
                active &= ~isolated
            else:
                break

        if not active:
            return forced

        if active != vertices:
            pieces = components(adjacency, active)
            if len(pieces) > 1:
                return forced + sum(solve_component(piece) for piece in pieces)

        size = active.bit_count()
        complement = [0] * n
        scan = active
        while scan:
            bit = scan & -scan
            scan ^= bit
            vertex = bit_length(bit) - 1
            complement[vertex] = active & ~adjacency[vertex] & ~bit
        return forced + size - maximum_clique(complement, active)

    return sum(solve_component(piece) for piece in components(adjacency, (1 << n) - 1))


def solve(data, solver=minimum_vertex_cover):
    answers = []
    if len(data) > 100_000:
        values = iter(map(int, data.split()))
        try:
            count = next(values)
        except StopIteration:
            return ""
        for _ in range(count):
            n = next(values)
            m = next(values)
            adjacency = [0] * n
            for _ in range(m):
                u = next(values)
                v = next(values)
                adjacency[u] |= 1 << v
                adjacency[v] |= 1 << u
            answers.append(str(solver(adjacency)))
    else:
        values = list(map(int, data.split()))
        if not values:
            return ""
        count = values[0]
        at = 1
        for _ in range(count):
            n = values[at]
            m = values[at + 1]
            at += 2
            adjacency = [0] * n
            for _ in range(m):
                u = values[at]
                v = values[at + 1]
                at += 2
                adjacency[u] |= 1 << v
                adjacency[v] |= 1 << u
            answers.append(str(solver(adjacency)))
    return "\n".join(answers) + "\n"


def main():
    input_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    input_path = None
    try:
        files = [name for name in os.listdir(input_dir) if name.endswith(".in")]
        if files:
            input_path = os.path.join(input_dir, files[0])
    except OSError:
        pass

    if input_path is None:
        sys.stdout.write(solve(sys.stdin.buffer.read()))
        return

    with open(input_path, "rb") as source:
        result = solve(source.read())
    os.makedirs(output_dir, exist_ok=True)
    output_path = os.path.join(output_dir, os.path.splitext(os.path.basename(input_path))[0] + ".out")
    with open(output_path, "w", encoding="ascii", newline="\n") as destination:
        destination.write(result)


if __name__ == "__main__":
    main()
