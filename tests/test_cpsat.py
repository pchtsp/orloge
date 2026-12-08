import os
import sys
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import orloge.constants as c
from tests.common import check_fileinfo

FILEINFO: dict[str, dict] = {
    "93_01.txt": {
        "version": "9.3.10497",
        "time": 3.5908,
        "nodes": 0,
        "status_code": c.LpStatusSolved,
        "sol_code": c.LpSolutionOptimal,
        "best_solution": 15,
        "best_bound": 15,
        "status": "OPTIMAL",
    },
    "910_01.txt": {
        "version": "9.10.4067",
        "time": 30.4515,
        "nodes": 0,
        "status_code": c.LpStatusSolved,
        "sol_code": c.LpSolutionIntegerFeasible,
        "best_solution": 1450,
        "best_bound": 1515,
        "status": "FEASIBLE",
    },
}


class CpsatDataTest(unittest.TestCase):
    def test_data(self):
        check_fileinfo(self, "CPSAT", FILEINFO)


if __name__ == "__main__":
    unittest.main()
