import os
import sys
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import orloge as ol
import orloge.constants as c
from tests.common import check_fileinfo, get_path

FILEINFO: dict[str, dict] = {
    "highs1160-30n20b8": {
        "version": "1.16.0",
        "status": "Optimal",
        "time": 124.47,
        "nodes": 3579,
        "status_code": c.LpStatusSolved,
        "sol_code": c.LpSolutionOptimal,
        "best_solution": 302,
        "best_bound": 302,
        "matrix": {"constraints": 576, "variables": 18380, "nonzeros": 109706},
        "matrix_post": {"constraints": 488, "variables": 4733, "nonzeros": 42817},
        "presolve": {"time": 21.90, "rows": 88, "cols": 13647},
        "cut_info": {},
        "first_solution": {
            "Node": 0,
            "NodesLeft": 0,
            "BestInteger": 353.0,
            "BestBound": 129.350391,
        },
    },
    "highs1160-app1-2": {
        "time": 3905.53,
        "nodes": 512048,
        "status_code": c.LpStatusSolved,
        "sol_code": c.LpSolutionOptimal,
        "best_solution": -41,
        "best_bound": -41,
        "matrix": {"constraints": 53467, "variables": 26871, "nonzeros": 199175},
        "matrix_post": {
            "constraints": 35339,
            "variables": 11373,
            "nonzeros": 209188,
        },
    },
    "highs1160-bab6": {
        "status": "Time limit reached",
        "time": 7205.53,
        "nodes": 62163,
        "gap": 0.288,
        "status_code": c.LpStatusTimeLimit,
        "sol_code": c.LpSolutionIntegerFeasible,
        "best_solution": -284248.2307,
        "best_bound": -285067.17689,
    },
    "highs1160-neos859080": {
        "status": "Infeasible",
        "time": 0.36,
        "nodes": 0,
        "status_code": c.LpStatusInfeasible,
        "sol_code": c.LpSolutionInfeasible,
        "best_solution": None,
        "best_bound": None,
        "first_solution": None,
    },
    "highs1160-fhnw-binpack4-4": {
        "time": 7200.01,
        "nodes": 11516135,
        "gap": None,
        "status_code": c.LpStatusTimeLimit,
        "sol_code": c.LpSolutionNoSolutionFound,
        "best_solution": None,
        "best_bound": 0,
        "first_solution": None,
    },
    "highs1160-ex10-lp": {
        "version": "1.16.0",
        "time": 64.46,
        "nodes": 0,
        "status_code": c.LpStatusSolved,
        "sol_code": c.LpSolutionOptimal,
        "best_solution": 100,
        "best_bound": 100,
        "matrix": {"constraints": 69608, "variables": 17680, "nonzeros": 1162000},
        "progress": [],
    },
}


class HighsDataTest(unittest.TestCase):
    def test_data(self):
        check_fileinfo(self, "HIGHS", FILEINFO)

    def test_lp_objective_with_negative_exponent(self):
        log = "Model status        : Optimal\nObjective value     : -3.1250000000e-03\n"
        data = ol.get_info_solver(log, "HIGHS", content=True)
        self.assertEqual(data["best_solution"], -0.003125)
        self.assertEqual(data["best_bound"], -0.003125)


class HighsProgressTest(unittest.TestCase):
    @staticmethod
    def get_progress(basename):
        path = get_path(basename)
        return ol.get_info_solver(path, "HIGHS")["progress"]

    def test_abbreviated_counts(self):
        # HiGHS prints big counts as 11516k: they must not be read as 11516
        last = self.get_progress("highs1160-fhnw-binpack4-4")[-1]
        self.assertEqual(last.Node, 11516000)
        self.assertEqual(last.LpIters, 668378000)
        self.assertEqual(last.Time, 7200.0)

    def test_no_infinite_values(self):
        for basename in ["highs1160-fhnw-binpack4-4", "highs1160-neos859080"]:
            for row in self.get_progress(basename):
                self.assertIsNone(row.BestInteger)
                self.assertIsNone(row.Gap)

    def test_columns(self):
        progress = self.get_progress("highs1160-30n20b8")
        self.assertEqual([r.Source for r in progress if r.Source], ["L", "T"])
        heuristic = next(r for r in progress if r.Source == "L")
        self.assertEqual(heuristic.Gap, 63.36)
        self.assertEqual(heuristic.Explored, 0.0)
        self.assertEqual(heuristic.Cuts, 653)
        self.assertEqual(heuristic.Confl, 690)
        self.assertEqual(heuristic.LpIters, 12186)
        # columns with no equivalent in other solvers are not kept
        self.assertFalse(hasattr(heuristic, "Leaves"))
        self.assertFalse(hasattr(heuristic, "InLp"))

    def test_first_relaxed(self):
        # the first row holds a trivial bound computed before the root LP
        path = get_path("highs1160-30n20b8")
        data = ol.get_info_solver(path, "HIGHS")
        self.assertAlmostEqual(data["first_relaxed"], 122.9764669)


if __name__ == "__main__":
    unittest.main()
