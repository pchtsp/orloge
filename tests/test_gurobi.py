import os
import sys
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import orloge as ol
import orloge.constants as c
from tests.common import check_fileinfo, get_path

FILEINFO: dict[str, dict] = {
    "gurobi912-issue7": {
        "time": 0.12,
        "nodes": 0,
        "status_code": c.LpStatusSolved,
        "sol_code": c.LpSolutionOptimal,
        "matrix": {"constraints": 3939, "variables": 2656, "nonzeros": 9894},
        "matrix_post": {"constraints": 2198, "variables": 1401, "nonzeros": 6851},
        "best_solution": 858381,
        "best_bound": 858381,
    },
    "gurobi700-app1-2": {
        "time": 46.67,
        "nodes": 526,
        "status_code": c.LpStatusSolved,
        "sol_code": c.LpSolutionOptimal,
        "matrix": {"constraints": 53467, "variables": 26871, "nonzeros": 199175},
        "matrix_post": {
            "constraints": 35616,
            "variables": 22010,
            "nonzeros": 149085,
        },
        "best_solution": -41,
        "best_bound": -41,
    },
    "gurobi700-bab5": {
        "time": 65.35,
        "nodes": 534,
        "status_code": c.LpStatusSolved,
        "sol_code": c.LpSolutionOptimal,
        "best_solution": -106411.84,
        "best_bound": -106411.84,
    },
    "gurobi700-dfn-gwin-UUM": {
        "time": 388.98,
        "nodes": 170061,
        "status_code": c.LpStatusSolved,
        "sol_code": c.LpSolutionOptimal,
        "best_solution": 38752,
        "best_bound": 38752,
    },
    "gurobi700-enlight14": {
        "time": 0.00,
        "nodes": 0,
        "status_code": c.LpStatusInfeasible,
        "best_solution": None,
        "best_bound": None,
    },
    "gurobi700-satellites1-25": {
        "time": 59.70,
        "nodes": 1170,
        "status_code": c.LpStatusSolved,
        "sol_code": c.LpSolutionOptimal,
        "best_solution": -5,
        "best_bound": -5,
    },
    "gurobi800-bab5": {
        "time": 25.52,
        "nodes": 1,
        "status_code": c.LpStatusSolved,
        "sol_code": c.LpSolutionOptimal,
        "best_solution": -1.064118401000e05,
        "best_bound": -1.064118401000e05,
    },
    "gurobi800-enlight13": {
        "time": 0.00,
        "nodes": 0,
        "status_code": c.LpStatusSolved,
        "sol_code": c.LpSolutionOptimal,
        "best_solution": 7.100000000000e01,
        "best_bound": 7.100000000000e01,
    },
    "gurobi800-enlight14": {
        "time": 0.00,
        "nodes": 0,
        "status_code": c.LpStatusInfeasible,
        "best_solution": None,
        "best_bound": None,
    },
    "gurobi800-mine-90-10": {
        "time": 769.45,
        "nodes": 1181932,
        "status_code": c.LpStatusSolved,
        "best_solution": -7.843023376332e08,
        "best_bound": -7.843023376332e08,
    },
    "gurobi800-satellites1-25": {
        "time": 40.86,
        "nodes": 380,
        "status_code": c.LpStatusSolved,
        "best_solution": -5.000000000000e00,
        "best_bound": -5.000000000000e00,
    },
    "gurobi800-tanglegram2": {
        "time": 0.57,
        "nodes": 1,
        "status_code": c.LpStatusSolved,
        "matrix": {"constraints": 8980, "variables": 4714, "nonzeros": 26940},
        "matrix_post": {"constraints": 7976, "variables": 4058, "nonzeros": 23928},
        "cut_info": {
            "cuts": {"Zero half": 5},
            "time": 0,
            "best_bound": 443,
            "best_solution": 443,
        },
        "best_solution": 4.430000000000e02,
        "best_bound": 4.430000000000e02,
    },
    "gurobi901-noCuts": {
        "time": 68.88,
        "nodes": 1,
        "status_code": c.LpStatusSolved,
        "matrix": {"constraints": 537927, "variables": 381096, "nonzeros": 1946442},
        "matrix_post": {
            "constraints": 74769,
            "variables": 10145,
            "nonzeros": 314632,
        },
        "cut_info": {},
        "best_solution": 36,
        "best_bound": 36,
    },
}


class GurobiDataTest(unittest.TestCase):
    def test_data(self):
        check_fileinfo(self, "GUROBI", FILEINFO)


class GurobiProgressTest(unittest.TestCase):
    def test_source(self):
        # "H": found by a heuristic, "*": found by branching, else no marker
        progress = ol.get_info_solver(get_path("gurobi800-bab5"), "GUROBI")["progress"]
        sources = {r.Source for r in progress}
        self.assertEqual(sources, {None, "H", "*"})
        heuristic = next(r for r in progress if r.Source == "H")
        self.assertEqual(heuristic.BestInteger, -106130.5441)
        self.assertEqual(heuristic.Time, 18.0)


if __name__ == "__main__":
    unittest.main()
