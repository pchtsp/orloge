import os
import sys
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import orloge as ol
import orloge.constants as c
from tests.common import check_fileinfo, get_path

FILEINFO: dict[str, dict] = {
    "cplex1271-app1-2": {
        "version": "12.7.1.0",
        "nodes": 1415,
        "status_code": c.LpStatusSolved,
        "sol_code": c.LpSolutionOptimal,
        "best_solution": -41,
        "best_bound": -41,
    },
    "cplex1271-bab5": {
        "nodes": 101234,
        "status_code": c.LpStatusSolved,
        "sol_code": c.LpSolutionOptimal,
        "best_solution": -106411.84,
        "best_bound": -106411.84,
    },
    "cplex1271-dfn-gwin-UUM": {
        "nodes": 16132,
        "status_code": c.LpStatusSolved,
        "sol_code": c.LpSolutionOptimal,
        "best_solution": 38752,
        "best_bound": 38752,
    },
    "cplex1271-enlight14": {
        "nodes": 0,
        "status_code": c.LpStatusInfeasible,
        "best_solution": None,
        "best_bound": None,
    },
    "cplex1271-satellites1-25": {
        "nodes": 2942,
        "status_code": c.LpStatusSolved,
        "sol_code": c.LpSolutionOptimal,
        "best_solution": -5,
        "best_bound": -5,
    },
    "cplex1280-bab5": {
        "time": 1551.53,
        "nodes": 51737,
        "status_code": c.LpStatusSolved,
        "sol_code": c.LpSolutionOptimal,
        "best_solution": -1.0641184010e05,
        "best_bound": -1.0641184010e05,
    },
    "cplex1280-enlight13": {
        "time": 0.00,
        "nodes": 0,
        "status_code": c.LpStatusSolved,
        "sol_code": c.LpSolutionOptimal,
        "best_solution": 7.1000000000e01,
        "best_bound": 7.1000000000e01,
    },
    "cplex1280-enlight14": {
        "time": 0.00,
        "nodes": 0,
        "status_code": c.LpStatusInfeasible,
        "best_solution": None,
        "best_bound": None,
    },
    "cplex1280-mine-90-10": {
        "time": 924.71,
        "nodes": 388227,
        "status_code": c.LpStatusSolved,
        "sol_code": c.LpSolutionOptimal,
        "best_solution": -7.8430233763e08,
        "best_bound": -7.8430233763e08,
    },
    "cplex1280-rmine6": {
        "time": 1437.13,
        "nodes": 540816,
        "status_code": c.LpStatusSolved,
        "sol_code": c.LpSolutionOptimal,
        "best_solution": -4.5718614000e02,
        "best_bound": -4.5718614070e02,
    },
    "cplex1280-satellites1-25": {
        "time": 216.80,
        "nodes": 3896,
        "status_code": c.LpStatusSolved,
        "sol_code": c.LpSolutionOptimal,
        "matrix": {"constraints": 4658, "variables": 7759, "nonzeros": 50343},
        "matrix_post": {"constraints": 4214, "variables": 7088, "nonzeros": 45547},
        "cut_info": {
            "cuts": {
                "GUB cover": 2,
                "Clique": 7,
                "Cover": 5,
                "Implied bound": 21,
                "Flow": 5,
                "Mixed integer rounding": 19,
                "Zero-half": 18,
                "Gomory fractional": 2,
            },
            "time": 4.42,
            "best_bound": -20,
            "best_solution": 45,
        },
        "best_solution": -5.0000000000e00,
        "best_bound": -5.0000000000e00,
    },
    "cplex1280-tanglegram2": {
        "time": 0.98,
        "nodes": 3,
        "status_code": c.LpStatusSolved,
        "sol_code": c.LpSolutionOptimal,
        "best_solution": 4.4300000000e02,
        "best_bound": 4.4300000000e02,
    },
    "cplex1280-fmpFP1": {
        "time": 3605.16,
        "nodes": 28959,
        "status_code": c.LpStatusTimeLimit,
        "sol_code": c.LpSolutionIntegerFeasible,
        "matrix": {"constraints": 26699, "variables": 17492, "nonzeros": 248822},
        "matrix_post": {
            "constraints": 24199,
            "variables": 16436,
            "nonzeros": 200919,
        },
        "cut_info": {
            "cuts": {
                "GUB cover": 14,
                "Clique": 22,
                "Cover": 13,
                "Implied bound": 421,
                "Flow": 86,
                "Mixed integer rounding": 286,
                "Zero-half": 199,
                "Lift and project": 17,
                "Gomory fractional": 49,
            },
            "time": 64.88,
            "best_bound": 75033.0540,
            "best_solution": None,
        },
        "first_solution": {
            "Node": 4101,
            "NodesLeft": 2714,
            "BestInteger": 119124.1217,
            "BestBound": 75034.9046,
        },
        "best_solution": 7.8045498368e04,
        "best_bound": 7.5036256250e04,
    },
    "cplex1280-fmpFP3": {
        "time": 0.17,
        "nodes": 0,
        "status_code": c.LpStatusInfeasible,
        "sol_code": c.LpSolutionInfeasible,
        "matrix": None,
        "matrix_post": None,
        "cut_info": None,
    },
    "cplex1280-fmpFP4": {
        "time": 2.17,
        "nodes": 0,
        "status_code": c.LpStatusSolved,
        "sol_code": c.LpSolutionOptimal,
        "matrix": {"constraints": 6744, "variables": 4583, "nonzeros": 62949},
        "matrix_post": {"constraints": 6164, "variables": 4314, "nonzeros": 51540},
        "cut_info": {
            "cuts": {
                "Clique": 1,
                "Implied bound": 3,
                "Flow": 0,
                "Mixed integer rounding": 2,
                "Zero-half": 3,
                "Lift and project": 2,
                "Gomory fractional": 6,
            },
            "time": None,
            "best_bound": 1.8003715497e04,
            "best_solution": 1.8041793e04,
        },
        "best_bound": 1.8003715497e04,
        "best_solution": 1.8041793e04,
    },
    "cplex1280-fmp_double_log": {
        "time": 4.26,
        "nodes": 0,
        "status_code": c.LpStatusSolved,
        "sol_code": c.LpSolutionOptimal,
        "matrix": {"constraints": 3884, "variables": 8789, "nonzeros": 97473},
        "matrix_post": {"constraints": 3857, "variables": 8752, "nonzeros": 97138},
        "cut_info": {
            "cuts": {
                "GUB cover": 6,
                "Clique": 11,
                "Cover": 1,
                "Implied bound": 35,
                "Flow": 6,
                "Mixed integer rounding": 30,
                "Zero-half": 18,
                "Lift and project": 1,
                "Gomory fractional": 27,
            },
            "time": None,
            "best_bound": 4.821578942e05,
            "best_solution": 4.821609305e05,
        },
        "first_solution": {
            "Node": 0,
            "NodesLeft": 0,
            "BestInteger": 482160.9305,
            "BestBound": 482157.8942,
        },
        "best_solution": 4.821609305e05,
        "best_bound": 4.821578942e05,
    },
    "cplex1280-fmp-memoryerror": {
        "version": "V12.8.0.0",
        "time": 2011.81,
        "nodes": None,
        "status_code": c.LpStatusMemoryLimit,
        "sol_code": c.LpSolutionIntegerFeasible,
        "matrix": {"constraints": 9203, "variables": 11818, "nonzeros": 492539},
        "matrix_post": {
            "constraints": 9194,
            "variables": 11803,
            "nonzeros": 492011,
        },
        "cut_info": {
            "cuts": {
                "GUB cover": 26,
                "Clique": 13,
                "Cover": 473,
                "Implied bound": 41,
                "Flow": 14,
                "Mixed integer rounding": 60,
                "Zero-half": 39,
                "Lift and project": 68,
                "Gomory fractional": 41,
            },
            "time": 11.03,
            "best_bound": 704149.2079,
            "best_solution": 3798961.8736,
        },
        "first_solution": {
            "Node": 0,
            "NodesLeft": 0,
            "BestInteger": 4170639.0789,
            "BestBound": 704149.1604,
        },
        "best_solution": 740618.6805,
        "best_bound": None,
    },
    "cplex1280-fmp-cutoff": {
        "version": "V12.8.0.0",
        "time": 327.76,
        "nodes": 0,
        "status_code": c.LpStatusInfeasible,
        "sol_code": c.LpSolutionInfeasible,
        "matrix": {"constraints": 48938, "variables": 28780, "nonzeros": 3578287},
        "matrix_post": {
            "constraints": 48495,
            "variables": 28697,
            "nonzeros": 3555015,
        },
        "cut_info": {
            "cuts": {
                "GUB cover": 19,
                "Clique": 35,
                "Cover": 1,
                "Implied bound": 128,
                "Flow": 23,
                "Mixed integer rounding": 87,
                "Zero-half": 28,
                "Gomory fractional": 54,
            },
            "time": 327.59,
            "best_solution": None,
            "best_bound": None,
        },
        "best_solution": None,
        "best_bound": None,
    },
    "trivial_cplex_300": {
        "version": "20.1.0.0",
        "time": 300.03,
        "matrix": {"constraints": 613, "variables": 428, "nonzeros": 23460},
        "matrix_post": {"constraints": 613, "variables": 428, "nonzeros": 23535},
    },
}


class CplexDataTest(unittest.TestCase):
    def test_data(self):
        check_fileinfo(self, "CPLEX", FILEINFO)


class CplexProgressTest(unittest.TestCase):
    def test_plus_between_node_counts(self):
        # The '+' separates node counts but is also valid in exponents.
        for name, node, left, best in [
            ("trivial_cplex_300", 37270, 31097, 1.6579),
            ("cplex1280-mine-90-10", 338350, 34345, -7.84302e08),
        ]:
            with self.subTest(name=name):
                progress = ol.get_info_solver(get_path(name), "CPLEX")["progress"]
                row = next(r for r in progress if r.Node == node)
                self.assertEqual(row.NodesLeft, left)
                self.assertEqual(row.BestInteger, best)

    def test_cuts_annotation(self):
        # "Cuts: 294" in the bound column is a cut count, not a bound
        progress = ol.get_info_solver(get_path("cplex1280-bab5"), "CPLEX")["progress"]
        row = next(r for r in progress if r.Cuts == 294)
        self.assertIsNone(row.BestBound)
        self.assertEqual(row.LpIters, 17625)
        self.assertIsNone(row.Source)

    def test_source(self):
        progress = ol.get_info_solver(get_path("cplex1280-bab5"), "CPLEX")["progress"]
        incumbent = next(r for r in progress if r.Source is not None)
        self.assertEqual(incumbent.Source, "*")
        self.assertIsNotNone(incumbent.BestInteger)


if __name__ == "__main__":
    unittest.main()
