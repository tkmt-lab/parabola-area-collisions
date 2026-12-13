"""Exact examples, whole-census consistency and corrupt-witness controls."""
from copy import deepcopy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import replay
import reproduce


class CensusTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.original = json.loads(json.dumps({k: f() for k, f in reproduce.CHECKS.items()}))

    def setUp(self):
        self.data = deepcopy(self.original)
        self.example = self.data["threshold"]

    def reject(self, reason):
        with self.assertRaisesRegex(ValueError, reason):
            replay.verify(self.data)

    def test_census(self):
        rows, groups, total = replay.verify(self.data)
        self.assertEqual([r[0] for r in rows], list(range(2, 22)))
        self.assertTrue(all(a == b for _, _, a, b in rows[:-1]))
        self.assertEqual(rows[-1], (21, 6_564_120_420, 418_994, 418_944))
        self.assertEqual((groups, total), (50, 49_120_542_720))

    def test_types(self):
        self.assertEqual(len(set(reproduce.cells(21))), 110)
        for i, j in reproduce.cells(21):
            self.assertEqual(reproduce.area([(i, j)])[0],
                             replay.determinant(7, 7 + i, 7 + i + j))
        # The same area is possible locally, even at widths below the threshold.
        self.assertEqual(reproduce.area([(1, 5)]), reproduce.area([(2, 3)]))
        self.assertNotEqual(reproduce.balance([(1, 5)]), reproduce.balance([(2, 3)]))

    def test_small_multiplicities(self):
        self.assertEqual(reproduce.ways(((1, 1),) * 2 + ((2, 2),)), 1)
        self.assertEqual(reproduce.ways(((1, 1), (1, 2), (1, 3))), 4)
        for d in range(2, 11):
            _, catalan, nprofiles, _ = replay.census()[0][d - 2]
            self.assertEqual(len(reproduce.trees(d)), nprofiles)
            self.assertEqual(sum(map(reproduce.ways, reproduce.trees(d))), catalan)

    def test_bad_kernel(self):
        self.example["kernel"][0][0] += 1
        self.reject("kernel equality")

    def test_proper_sublattice(self):
        self.example["kernel"][1] = [2 * v for v in self.example["kernel"][1]]
        self.reject("pivot coordinates")

    def test_omitted_relation(self):
        self.example["repeated"].pop()
        self.reject("repeated areas")

    def test_equal_records(self):
        self.example["X"] = self.example["Y"]
        self.reject("explicit collision")

    def test_duplicate_face(self):
        self.example["X"][0] = self.example["X"][1]
        self.reject("duplicate face")

    def test_missing_boundary(self):
        self.example["X"][0] = [0, 2, 3]
        self.reject("boundary incidence")

    def test_wrong_vertex_count(self):
        self.example["vertices"] = 21
        self.reject("number of vertices")

    def test_inexact_integers(self):
        for value in (False, 0.0):
            self.example["X"][0][0] = value
            self.reject("integer")

    def test_incomplete_groups(self):
        self.data["profiles"]["groups"].pop()
        self.reject("profile census")

    def test_replaced_residual(self):
        residuals = self.data["profiles"]["residuals"]
        residuals[1] = residuals[0]
        self.reject("profile census")

    def test_local_count_even_if_grand_total_is_retained(self):
        self.data["count"]["records"][0][1] += 1
        self.reject("counts")

    def test_bad_dot(self):
        self.data["count"]["dot"] -= 1
        self.reject("counts")

    def test_excess_field(self):
        self.example["extra"] = 1
        self.reject("threshold fields")


class InputTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.out = Path(tmp.name) / "out"
        script = Path(__file__).with_name("reproduce.py")
        self.cmd = [sys.executable, *(["-O"] * sys.flags.optimize), "-B", str(script),
                    "all", "--output", str(self.out)]
        self.result = subprocess.run(self.cmd, capture_output=True, check=True)

    def test_fresh_output(self):
        self.assertEqual(self.result.stdout.decode().splitlines(),
                         ["PASS threshold 22", "PASS profiles 50", "PASS count 49120542720"])
        before = replay.read_witnesses(self.out)
        self.assertNotEqual(subprocess.run(self.cmd, capture_output=True).returncode, 0)
        self.assertEqual(replay.read_witnesses(self.out), before)
        self.assertEqual(replay.verify(before)[1:], (50, 49_120_542_720))

    def test_directory_membership(self):
        extra = self.out / "notes.txt"
        extra.write_bytes(b"")
        with self.assertRaisesRegex(ValueError, "witness files"):
            replay.read_witnesses(self.out)
        extra.unlink()
        (self.out / "count.json").unlink()
        with self.assertRaisesRegex(ValueError, "witness files"):
            replay.read_witnesses(self.out)

    def test_duplicate_keys(self):
        (self.out / "count.json").write_bytes(b'{"dot":0,"dot":0}')
        with self.assertRaisesRegex(ValueError, "duplicate JSON field"):
            replay.read_witnesses(self.out)

    def test_link_instead_of_file(self):
        path = self.out / "profiles.json"
        other = path.rename(self.out.parent / "other")
        try:
            path.symlink_to(other)
        except (NotImplementedError, OSError):
            self.skipTest("cannot create symbolic links")
        with self.assertRaisesRegex(ValueError, "regular witness"):
            replay.read_witnesses(self.out)


if __name__ == "__main__":
    unittest.main()
