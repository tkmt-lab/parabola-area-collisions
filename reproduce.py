"""Build exact witnesses for the three claims. Python 3.10+, standard library."""
import argparse
from collections import Counter, defaultdict
from fractions import Fraction
from functools import lru_cache
from itertools import product
import json
from math import factorial, prod
from pathlib import Path

WIDTH = 21
PLUS = ((5, 16), (1, 15), (1, 14), (5, 7), (2, 3))
MINUS = ((1, 20), (6, 14), (2, 10), (3, 7), (1, 5))
ROUTES = (((2, 12), (1, 1)), ((1, 13), (1, 12)))


def require(ok, message):
    if not ok:
        raise ValueError(message)


def cells(width):
    for d in range(2, width + 1):
        for i in range(1, d // 2 + 1):
            yield i, d - i


def area(profile):
    return tuple(sorted(i * j * (i + j) for i, j in profile))


def balance(profile):
    counts = Counter()
    for i, j in profile:
        counts[i + j] += 1
        counts[i] -= 1
        counts[j] -= 1
    return {w: n for w, n in counts.items() if n}


def relation_table():
    groups = defaultdict(list)
    for point in cells(WIDTH):
        groups[area([point])[0]].append(point)
    return [(a, group) for a, group in sorted(groups.items()) if len(group) > 1]


def equations(table):
    # Columns are B(other type) minus B(first type) in Table 1.
    columns = []
    for _, group in table:
        for extra in group[1:]:
            columns.append(Counter(balance([extra])))
            columns[-1].subtract(balance(group[:1]))
    return [[col[w] for col in columns] for w in range(1, WIDTH + 1)]


def solve(rows):
    # Keep u_8 and u_10 free. Reduction over Q plus integral coefficients
    # and these two actual coordinates gives the full integer kernel.
    pivot = [0, 1, 2, 3, 4, 5, 6, 8]
    basis = [[Fraction(v) for v in row] for row in rows]
    for k, col in enumerate(pivot):
        position = next((i for i in range(k, len(rows)) if basis[i][col]), None)
        require(position is not None, "dependent pivot columns")
        basis[k], basis[position] = basis[position], basis[k]
        basis[k] = [v / basis[k][col] for v in basis[k]]
        for i, row in enumerate(basis):
            if i != k and row[col]:
                basis[i] = [v - row[col] * x for v, x in zip(row, basis[k])]
    require(not any(any(row) for row in basis[len(pivot):]), "extra pivot")
    result = []
    for free in (7, 9):
        v = [0] * 10
        v[free] = 1
        for i, p in enumerate(pivot):
            x = -basis[i][free]
            require(x.denominator == 1, "integer parametrization")
            v[p] = int(x)
        result.append(v)
    return result


def expand(table, vector):
    offset = 0
    changes = {}
    for _, group in table:
        tail = vector[offset:offset + len(group) - 1]
        offset += len(tail)
        for pair, n in zip(group, [-sum(tail), *tail]):
            if n:
                changes[pair] = n
    require(offset == len(vector), "unused coordinate")
    return changes


def faces(tree):
    """An integer is a box of Figure 1, expanded by splitting 1 off the left."""
    triangles = []

    def split(box, left):
        if box == 1:
            return left + 1
        first, second = (1, box - 1) if isinstance(box, int) else box
        middle = split(first, left)
        right = split(second, middle)
        triangles.append((left, middle, right))
        return right

    require(split(tree, 0) == WIDTH, "wrong root interval")
    return sorted(triangles)


def threshold():
    table = relation_table()
    require(len(list(cells(WIDTH))) == 110 and len(table) == 9, "area groups")
    basis = solve(equations(table))
    require(basis == [[0, -1, 0, 1, 0, 0, -1, 1, 0, 0],
                      [-1, 1, -1, 1, 0, -1, 0, 0, 0, 1]], "kernel")
    t, v = [expand(table, row) for row in basis]
    # v=0 and t>0 would force disjoint subtrees wider than the root.
    high, low = (4, 14), (1, 15)
    require(t[high] == t[low] == 1 and max(high) < sum(low) < sum(high)
            and sum(high + low) > WIDTH, "nesting bound")
    # v=1 forces the root (5,16), forbidding either width-18 type.
    root = (5, 16)
    require(v[root] == 1 and root not in t and sum(root) == WIDTH, "root")
    for pair, sign in [((4, 14), 1), ((3, 15), -1)]:
        require(t[pair] == sign and pair not in v and max(root) < sum(pair) < WIDTH,
                "forced subtree")
    delta = Counter(PLUS)
    delta.subtract(MINUS)
    require(dict(delta) == v and area(PLUS) == area(MINUS), "signed difference")

    x = faces(((2, 3), (1, (1, (2, (5, 7))))))
    y = faces((1, ((1, 5), (2, (2, (3, 7))))))
    difference = Counter()

    def profile(triangles):
        return [tuple(sorted((j - i, k - j))) for i, j, k in triangles]

    difference.update(profile(x))
    difference.subtract(profile(y))
    require(difference == delta and area(profile(x)) == area(profile(y)), "example")
    return dict(vertices=WIDTH + 1, repeated=table, kernel=basis, X=x, Y=y)


@lru_cache(None)
def trees(d):
    if d == 1:
        return {()}
    return {tuple(sorted(x + y + ((a, d - a),)))
            for a in range(1, d // 2 + 1)
            for x, y in product(trees(a), trees(d - a))}


def forests():
    widths = (2, 3, 5, 7)
    sizes = [len(trees(w)) for w in range(1, 8)]
    require(sizes == [1, 1, 1, 2, 3, 6, 11], "small trees")
    sums = {()}
    for w in widths:
        sums = {tuple(sorted(x + y)) for x, y in product(sums, trees(w))}
    require(len(sums) == 25 and prod(len(trees(w)) for w in widths) == 33,
            "forest sums")
    for r in sums:
        require(balance(r) == {1: -17, 2: 1, 3: 1, 5: 1, 7: 1}, "residual roots")
    return sorted(sums)


def conflicts():
    rows = []
    for r in forests():
        for route in ROUTES:
            x = tuple(sorted(PLUS + route + r))
            y = tuple(sorted(MINUS + route + r))
            require(balance(x) == balance(y) == {1: -21, 21: 1}, "tree balance")
            require(x != y and area(x) == area(y), "histogram")
            rows.append((area(x), x, y))
    require(len({a for a, _, _ in rows}) == len(rows) == 50, "ambiguous records")
    return sorted(rows)


def profiles():
    return dict(positive=sorted(PLUS), negative=sorted(MINUS),
                residuals=forests(), routes=ROUTES, groups=conflicts())


def ways(profile):
    parents = Counter(a + b for a, b in profile)
    orientations = 2 ** sum(a < b for a, b in profile)
    numerator = prod(factorial(n) for n in parents.values())
    denominator = prod(factorial(n) for n in Counter(profile).values())
    quotient, remainder = divmod(numerator, denominator)
    require(remainder == 0, "nonintegral multinomial")
    return orientations * quotient


def count():
    factors = Counter()
    for r in forests():
        a = ways(r + ((2, 3),))
        b = ways(r + ((1, 5),))
        factors[a, b] += 1
        for route, scale in zip(ROUTES, (32, 64)):
            require(ways(r + route + PLUS) == scale * a and
                    ways(r + route + MINUS) == scale * b, "forced widths")
    dot = sum(a * b * h for (a, b), h in factors.items())
    records = [(hist, ways(x), ways(y)) for hist, x, y in conflicts()]
    total = sum(nx * ny for _, nx, ny in records)
    require(dot == 9_593_856 and (32**2 + 64**2) * dot == total == 49_120_542_720,
            "collision count")
    return dict(factors=sorted((a, b, h) for (a, b), h in factors.items()),
                dot=dot, records=records, total=total)


CHECKS = {"threshold": threshold, "profiles": profiles, "count": count}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("claim", choices=[*CHECKS, "all"], nargs="?", default="all")
    parser.add_argument("--output", type=Path, help="write JSON files in a new directory")
    args = parser.parse_args()
    selected = CHECKS if args.claim == "all" else {args.claim: CHECKS[args.claim]}
    results = {name: make() for name, make in selected.items()}
    if args.output:
        args.output.mkdir(parents=True, exist_ok=False)
    for name, data in results.items():
        if args.output:
            output = args.output / (name + ".json")
            output.write_bytes((json.dumps(data, sort_keys=True, separators=(",", ":")) + "\n").encode())
        value = (data["vertices"] if name == "threshold" else
                 len(data["groups"]) if name == "profiles" else data["total"])
        print(f"PASS {name} {value}")


if __name__ == "__main__":
    main()
