import os
import sys
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import orloge.constants as c
from tests.common import check_fileinfo

FILEINFO: dict[str, dict] = {
    "cbc_0_objective": {
        "version": "2.9.0",
        "time": 0.1,
        "nodes": 0,
        "status_code": c.LpStatusSolved,
        "sol_code": c.LpSolutionOptimal,
        "best_solution": 0,
        "best_bound": 0,
    },
    "cbc298-app1-2": {
        "version": "2.9.8",
        "time": 7132.49,
        "nodes": 31867,
        "status_code": c.LpStatusTimeLimit,
        "sol_code": c.LpSolutionNoSolutionFound,
        "best_solution": None,
        "best_bound": -96.111,
    },
    "cbc298-ash608gpia-3col": {
        "time": 224.71,
        "nodes": 0,
        "status_code": c.LpStatusInfeasible,
        "sol_code": c.LpSolutionInfeasible,
        "matrix": {"constraints": 24748, "variables": 3651, "nonzeros": 74244},
        "matrix_post": {"constraints": 18352, "variables": 3651, "nonzeros": 58254},
        "best_solution": None,
        "best_bound": None,
    },
    "cbc298-bab5": {
        "time": 7194.79,
        "nodes": 162253,
        "status_code": c.LpStatusTimeLimit,
        "sol_code": c.LpSolutionIntegerFeasible,
        "best_solution": -104286.921,
        "best_bound": -111273.306,
    },
    "cbc298-dfn-gwin-UUM": {
        "time": 725.37,
        "nodes": 378472,
        "status_code": c.LpStatusSolved,
        "sol_code": c.LpSolutionOptimal,
        "best_solution": 38752,
        "best_bound": 38752,
    },
    "cbc298-enlight14": {
        "time": 7131.16,
        "nodes": 762406,
        "status_code": c.LpStatusTimeLimit,
        "sol_code": c.LpSolutionNoSolutionFound,
        "best_solution": None,
        "best_bound": 36.768,
    },
    "cbc298-satellites1-25": {
        "time": 4511.76,
        "nodes": 51033,
        "status_code": c.LpStatusSolved,
        "sol_code": c.LpSolutionOptimal,
        "best_solution": -5,
        "best_bound": -5,
    },
}


class CbcDataTest(unittest.TestCase):
    def test_data(self):
        check_fileinfo(self, "CBC", FILEINFO)


if __name__ == "__main__":
    unittest.main()
