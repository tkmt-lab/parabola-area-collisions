"""Check a complete witness directory using ordered interval splits and determinants."""
import argparse
from collections import Counter, defaultdict
from functools import lru_cache
import json
from math import comb
from pathlib import Path

# Six bits per entry. Every profile is the sum of at most 20 unit vectors.
BITS = 6
MASK = (1 << BITS) - 1
LIMIT = 21
# Choose an order other than that of the area table in the paper.
PAIRS = [(a, b) for a in range(1, LIMIT) for b in range(a, LIMIT + 1 - a)]
UNIT = {pair: 1 << (BITS * i) for i, pair in enumerate(PAIRS)}


def check(ok, what):
    if not ok:
        raise ValueError(what)


def determinant(i, j, k):
    return (j - i) * (k * k - i * i) - (k - i) * (j * j - i * i)


VALUES = [determinant(0, a, a + b) for a, b in PAIRS]
LEVELS = sorted(set(VALUES))
AREA_UNIT = [1 << (BITS * LEVELS.index(value)) for value in VALUES]


def decode(code, alphabet):
    letters = []
    while code:
        bit = (code & -code).bit_length() - 1
        position = bit // BITS
        shift = BITS * position
        quantity = (code >> shift) & MASK
        letters.extend([alphabet[position]] * quantity)
        code -= quantity << shift
    return letters


def inspect_code(code):
    """Read occupied entries only. Evaluate the product in (4) incrementally."""
    histogram = 0
    widths = [0] * (LIMIT + 1)
    multiplicity = 1
    while code:
        pos = ((code & -code).bit_length() - 1) // BITS
        shift = BITS * pos
        m = (code >> shift) & MASK
        code -= m << shift
        a, b = PAIRS[pos]
        widths[a + b] += m
        multiplicity *= comb(widths[a + b], m)
        if a != b:
            multiplicity <<= m
        histogram += m * AREA_UNIT[pos]
    return histogram, multiplicity


@lru_cache(maxsize=1)
def census():
    """Only the top-level recurrence is used to generate trees, with both orders."""
    by_width = {1: {0: 1}}
    rows = []
    for width in range(2, LIMIT + 1):
        counts = defaultdict(int)
        for i in range(1, width):
            j = width - i
            extra = UNIT[min(i, j), max(i, j)]
            for left, nl in by_width[i].items():
                offset = left + extra
                for right, nr in by_width[j].items():
                    counts[offset + right] += nl * nr
        trees = sum(counts.values())
        check(trees == comb(2 * width - 2, width - 1) // width, "Catalan total")
        # Keep only one profile per area unless a different profile appears.
        seen = {}
        pairs = {}
        for code, actual in counts.items():
            key, predicted = inspect_code(code)
            check(actual == predicted, "multiplicity")
            if key in seen:
                check(width == LIMIT, "earlier collision")
                check(key not in pairs, "a third profile")
                u, v = seen[key], code
                pairs[key] = [(u, counts[u]), (v, actual)]
            else:
                seen[key] = code
        rows.append((width, trees, len(counts), len(seen)))
        by_width[width] = counts
    check(rows[-1] == (21, 6_564_120_420, 418_994, 418_944), "last row")
    check(len(pairs) == 50, "number of ambiguous area multisets")
    return rows, pairs


def rank_mod(matrix, prime):
    rows = [list(row) for row in matrix]
    r = 0
    for column in range(len(rows[0])):
        pivot = next((i for i in range(r, len(rows)) if rows[i][column] % prime), None)
        if pivot is None:
            continue
        rows[pivot], rows[r] = rows[r], rows[pivot]
        inverse = pow(rows[r][column], -1, prime)
        for i in range(r + 1, len(rows)):
            scale = rows[i][column] * inverse
            rows[i] = [(x - scale * y) % prime for x, y in zip(rows[i], rows[r])]
        r += 1
    return r


def check_kernel(table, vectors):
    groups = defaultdict(list)
    for (a, b), value in zip(PAIRS, VALUES):
        groups[value].append([a, b])
    expected = [[n, sorted(group, key=sum)] for n, group in sorted(groups.items())
                if len(group) > 1]
    check(table == expected and len(table) == 9, "repeated areas")

    def w(pair, d):
        return int(sum(pair) == d) - pair.count(d)

    matrix = [[w(pair, d) - w(group[0], d)
               for _, group in table for pair in group[1:]]
              for d in range(1, LIMIT + 1)]
    check(len(matrix[0]) == 10 and rank_mod(matrix, 101) == 8, "rank lower bound")
    check(isinstance(vectors, list) and len(vectors) == 2, "basis size")
    for vector, axes in zip(vectors, [(1, 0), (0, 1)]):
        check(isinstance(vector, list) and len(vector) == 10, "kernel dimension")
        check((vector[7], vector[9]) == axes, "pivot coordinates")
        check(all(sum(a * b for a, b in zip(row, vector)) == 0 for row in matrix),
              "kernel equality")


def geometry(faces):
    check(isinstance(faces, list) and len(faces) == LIMIT - 1, "face count")
    edges = Counter()
    types = Counter()
    areas = []
    unique = set()
    for face in faces:
        check(isinstance(face, list) and len(face) == 3, "triangle")
        check(tuple(face) not in unique, "duplicate face")
        unique.add(tuple(face))
        i, j, k = face
        check(0 <= i < j < k <= LIMIT, "triangle order")
        edges.update(((i, j), (j, k), (i, k)))
        types[tuple(sorted((j - i, k - j)))] += 1
        areas.append(determinant(i, j, k))
    boundary = {(i, i + 1) for i in range(LIMIT)} | {(0, LIMIT)}
    check(all(edges[e] == 1 for e in boundary), "boundary incidence")
    diagonals = set(edges) - boundary
    check(len(diagonals) == LIMIT - 2 and all(edges[e] == 2 for e in diagonals),
          "diagonal incidence")
    check(not any(i < j < k < m for i, k in diagonals for j, m in diagonals),
          "crossing")
    return types, sorted(areas)


def json_form(value):
    return json.loads(json.dumps(value))


def unique_fields(pairs):
    result = dict(pairs)
    check(len(result) == len(pairs), "duplicate JSON field")
    return result


def numbers_only(data):
    if type(data) is list:
        for item in data:
            numbers_only(item)
    elif type(data) is dict:
        for item in data.values():
            numbers_only(item)
    else:
        check(type(data) is int, "expected an integer")


def read_witnesses(folder):
    names = {"threshold", "profiles", "count"}
    check(folder.is_dir() and not folder.is_symlink(), "witness directory")
    check({p.name for p in folder.iterdir()} == {n + ".json" for n in names},
          "witness files")
    result = {}
    for name in sorted(names):
        path = folder / (name + ".json")
        check(path.is_file() and not path.is_symlink(), "regular witness")
        result[name] = json.loads(path.read_text(encoding="utf-8"),
                                  object_pairs_hook=unique_fields)
    return result


def check_example(example):
    check(isinstance(example, dict) and
          set(example) == {"vertices", "repeated", "kernel", "X", "Y"}, "threshold fields")
    check(example["vertices"] == LIMIT + 1, "number of vertices")
    check_kernel(example["repeated"], example["kernel"])
    x, ax = geometry(example["X"])
    y, ay = geometry(example["Y"])
    check(ax == ay and x != y, "explicit collision")
    return sorted((x - y).elements()), sorted((y - x).elements())


def verify(witnesses):
    numbers_only(witnesses)
    check(set(witnesses) == {"threshold", "profiles", "count"}, "claims")
    plus, minus = check_example(witnesses["threshold"])
    rows, pairs = census()
    groups, records = [], []
    routes = [((2, 12), (1, 1)), ((1, 13), (1, 12))]
    classes = defaultdict(dict)
    for key, pair in pairs.items():
        data = [(decode(code, PAIRS), n) for code, n in pair]
        (xs, nx), (ys, ny) = sorted(data, key=lambda t: (5, 16) not in t[0])
        check((5, 16) in xs and (1, 20) in ys, "two different root splits")
        hist = decode(key, LEVELS)
        groups.append((hist, xs, ys))
        records.append((hist, nx, ny))
        x, y = Counter(xs), Counter(ys)
        check(sorted((x - y).elements()) == plus and sorted((y - x).elements()) == minus,
              "common signed difference")
        shared = x & y
        route = 0 if (2, 12) in shared else 1
        step = Counter(routes[route])
        check(step <= shared, "common route")
        residual = tuple(sorted((shared - step).elements()))
        check(len(residual) == 13 and route not in classes[residual], "residual and route")
        factor = 32 if route == 0 else 64
        check(nx % factor == ny % factor == 0, "divisibility of multiplicities")
        classes[residual][route] = (nx // factor, ny // factor)
    check(len(classes) == 25, "number of residuals")
    factors = Counter()
    for record in classes.values():
        check(set(record) == {0, 1} and record[0] == record[1], "matched routes")
        factors[record[0]] += 1
    expected = dict(positive=plus, negative=minus, residuals=sorted(classes),
                    routes=routes, groups=sorted(groups))
    check(witnesses["profiles"] == json_form(expected), "profile census")
    dot = sum(n * m * times for (n, m), times in factors.items())
    total = sum(n * m for _, n, m in records)
    check(total == 49_120_542_720 == dot * (32**2 + 64**2), "number of unordered pairs")
    counts = dict(factors=sorted((a, b, times) for (a, b), times in factors.items()),
                  dot=dot, records=sorted(records), total=total)
    check(witnesses["count"] == json_form(counts), "counts")
    return rows, len(groups), total


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    args = parser.parse_args()
    rows, groups, total = verify(read_witnesses(args.directory))
    print("width  triangulations  type_records  area_records")
    for d, n, x, y in rows:
        print(f"{d:5d}  {n:14d}  {x:12d}  {y:12d}")
    print("PASS threshold", LIMIT + 1)
    print("PASS profiles", groups)
    print("PASS count", total)


if __name__ == "__main__":
    main()
