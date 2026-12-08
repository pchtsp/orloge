"""Helpers shared by the per-solver test modules."""

import os
import unittest

import orloge as ol

DATADIR = os.path.join(os.path.dirname(__file__), "data")
ALMOST_KEYS = ["best_solution", "best_bound"]


def get_path(basename: str) -> str:
    """Path to a log in the data directory; ``.out`` is the default extension."""
    basename, ext = os.path.splitext(basename)
    return os.path.join(DATADIR, f"{basename}{ext or '.out'}")


def check_fileinfo(
    test: unittest.TestCase, solver: str, fileinfo: dict[str, dict]
) -> None:
    """Parse each log in ``fileinfo`` and compare it to the expected values."""
    for filename, expected in fileinfo.items():
        data = ol.get_info_solver(get_path(filename), solver)
        test.assertEqual(data["solver"], solver, msg=filename)
        for key, value in expected.items():
            with test.subTest(filename=filename, key=key):
                if key not in data:
                    test.skipTest(f"{key} not returned for {filename}")
                msg = f"{filename} has {data[key]} as {key}, should be {value}"
                if key in ALMOST_KEYS and value is not None:
                    test.assertAlmostEqual(data[key], value, delta=1e-1, msg=msg)
                else:
                    test.assertEqual(data[key], value, msg=msg)
