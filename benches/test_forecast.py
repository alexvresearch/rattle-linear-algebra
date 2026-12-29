"""Protocol, timing and acceptance checks. No compiler or benchmark results needed."""
import unittest
from unittest.mock import patch

import forecast as f


class ForecastTests(unittest.TestCase):
    def test_timing_boundaries(self):
        for width in f.WIDTHS:
            for mode, count in f.COUNTS.items():
                source = f.source(mode, width)
                setup, timed = source.split("let start = Instant::now();")
                timed, checks = timed.split("let ns = start.elapsed()")
                self.assertIn(f"demand(768, {width})", setup)
                self.assertNotIn("println!", timed)
                call = "forecast(&a, &b)" if mode == "fresh" else "factor.solve_matrix(&b)"
                self.assertEqual(setup.count(call), 1)
                self.assertEqual(timed.count(call), count)
                self.assertEqual(checks.count("same(&"), count)
                self.assertEqual(setup.count("Lu::new(&a)"), int(mode == "reuse"))

    def test_protocol(self):
        for lines in ([], ["fresh 24 1"], ["reuse 24 1"], ["reuse 12 16"]):
            with self.assertRaises(ValueError):
                f.decode("reuse", 24, lines)
        self.assertEqual(f.decode("reuse", 24, ["reuse 24 16", "1"]), ["1"])

    def test_balanced(self):
        from collections import Counter
        counts = Counter(f.order(i) for i in range(42))
        self.assertEqual(len(counts), 6)
        self.assertEqual(set(counts.values()), {7})

    def setUp(self):
        self.runs = [{key: [{"order": f.order(i),
                             "elapsed_ns": {"before": 100, "after": 90, "peer": 90}}
                            for i in range(42)] for key in f.CASES} for _ in range(2)]

    def test_one_width_blocks(self):
        self.assertTrue(f.screen(self.runs)["forecast_pass"])
        for sample in self.runs[0]["reuse-72"]:
            sample["elapsed_ns"]["after"] = 101
        self.assertFalse(f.screen(self.runs)["forecast_pass"])
        for sample in self.runs[1]["reuse-72"]:
            sample["elapsed_ns"]["after"] = 101
        self.assertIn("reuse-72", f.screen(self.runs)["regressions"])

    def test_ambiguous(self):
        for sample in self.runs[1]["reuse-12"][:22]:
            sample["elapsed_ns"]["after"] = 101
        self.assertIn("reuse-12", f.screen(self.runs)["hold"])
        self.assertFalse(f.screen(self.runs)["forecast_pass"])

    def test_peer_requires_both_runs(self):
        for sample in self.runs[1]["fresh-24"]:
            sample["elapsed_ns"]["peer"] = 89
        result = f.screen(self.runs)
        self.assertTrue(result["forecast_pass"])
        self.assertFalse(result["matches_peer"])

    def test_incomplete(self):
        for bad in (self.runs[:1], [self.runs[0], {}]):
            with self.assertRaises(ValueError):
                f.screen(bad)
        self.runs[1]["fresh-36"].pop()
        with self.assertRaises(ValueError):
            f.screen(self.runs)


    def test_invalid_samples(self):
        sample = self.runs[0]["fresh-24"][0]
        with patch.dict(sample, order=("after", "after", "peer")):
            with self.assertRaises(ValueError):
                f.screen(self.runs)
        for bad in (True, 0, -1, float("nan")):
            with patch.dict(sample["elapsed_ns"], after=bad):
                with self.assertRaises(ValueError):
                    f.screen(self.runs)

    def test_changed_executable(self):
        import json
        from pathlib import Path
        with f.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for key in f.CASES:
                (root / key).write_bytes(key.encode())
            manifest = {"revision": "0"*40, "compiler": "fixture", "flags": ["--unproved", "-O3"],
                        "binary_sha256": {k: f.digest(root / k) for k in f.CASES},
                        "source_sha256": f.sources()}
            (root / "manifest.json").write_text(json.dumps(manifest))
            self.assertEqual(f.verify(root), manifest)
            (root / "reuse-12").write_bytes(b"other")
            with self.assertRaises(ValueError):
                f.verify(root)


class NumericalTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import os
        for variable in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
            os.environ[variable] = "1"
        try:
            import workload
        except ModuleNotFoundError as exc:
            if exc.name not in ("numpy", "scipy"):
                raise
            raise unittest.SkipTest("Install NumPy and SciPy for numerical tests")
        cls.task = workload

    def test_original_forecast(self):
        task = self.task
        _, expected = task.peer()
        for mode in f.COUNTS:
            _, (_, _, actual) = f.peer(task, mode)
            task.check(actual.ravel(), expected)

    def test_every_solve_checked(self):
        task = self.task
        with patch.object(task, "N", 12), patch.object(task, "MONTHS", 12):
            original = task.lu_solve
            calls = []

            def corrupt(factor, b):
                calls.append(factor)
                x = original(factor, b)
                if len(calls) == 5:
                    x[0, 0] += 1
                return x

            with patch.object(task, "lu_solve", corrupt):
                with self.assertRaises(ValueError):
                    f.peer(task, "reuse")
            self.assertEqual(len(calls), 17)
            self.assertTrue(all(item is calls[0] for item in calls))

    def test_widths_and_invalid_outputs(self):
        task = self.task
        with patch.object(task, "N", 16), patch.object(task, "MONTHS", 24):
            for key, (mode, width) in f.CASES.items():
                task.MONTHS = width
                _, expected = f.peer(task, mode)
                lines = [f"{mode} {width} {f.COUNTS[mode]}"]
                lines.extend(format(x, ".15f") for x in expected[-1].ravel())
                paths = {"before": f.HERE, "after": f.HERE}
                with patch.object(f, "rattle", return_value=(1, lines)):
                    result = f.trial(task, paths, key, f.order(2))
                    self.assertEqual(result["check"]["values"], 16 * width)
                for bad in ("nan", "inf", "0", "bad"):
                    with patch.object(f, "rattle", return_value=(1, lines[:-1] + [bad])):
                        with self.assertRaises(ValueError):
                            f.trial(task, paths, key, f.order(1))
                with patch.object(f, "rattle", side_effect=[
                        (1, lines), (1, lines[:-1] + [lines[-1] + "0"])]):
                    with self.assertRaisesRegex(ValueError, "Printed"):
                        f.trial(task, paths, key, f.order(0))


if __name__ == "__main__":
    unittest.main()
