import os
import sys
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import orloge.constants as c
from orloge.scip import SCIP, SCIPProgressRow, _expand_suffix
from tests.common import check_fileinfo, get_path

# scip4xx-6xx logs come from the IPET test data (github.com/GregorCH/ipet);
# scip921 logs were produced with SCIP 9.2.1 on small multi-knapsack models.
FILEINFO: dict[str, dict] = {
    "scip400-infeasible": {
        "version": "4.0.0",
        "nodes": 1,
        "time": 0.02,
        "status_code": c.LpStatusInfeasible,
        "sol_code": c.LpSolutionInfeasible,
        "best_solution": None,
        "best_bound": None,
    },
    "scip400-memorylimit": {
        "nodes": 1778883,
        "time": 6807.85,
        "status_code": c.LpStatusMemoryLimit,
        "sol_code": c.LpSolutionIntegerFeasible,
        "best_solution": 1.49321500000000e06,
        "best_bound": 1.49059347656250e06,
    },
    "scip400-optimal": {
        "nodes": 126,
        "time": 0.79,
        "status_code": c.LpStatusSolved,
        "sol_code": c.LpSolutionOptimal,
        "best_solution": 3.36e03,
        "best_bound": 3.36e03,
        "matrix": {"constraints": 96, "variables": 160, "nonzeros": None},
        "matrix_post": {"constraints": 95, "variables": 138, "nonzeros": None},
        "presolve": {"time": 0.03, "rows": 1, "cols": 22},
        "first_relaxed": 1910.0,
        "first_solution": {
            "Node": 3,
            "NodesLeft": 2,
            "BestInteger": 3920.0,
            "BestBound": 2185.0,
        },
    },
    "scip400-timelimit": {
        "nodes": 101678,
        "time": 600.00,
        "status_code": c.LpStatusTimeLimit,
        "sol_code": c.LpSolutionIntegerFeasible,
        "best_solution": 1.168e03,
        "best_bound": 1.13970859166290e03,
        "gap": 2.48,
    },
    "scip400-crashed": {
        "version": "4.0.0",
        "nodes": None,
        "time": None,
        "status": None,
        "status_code": None,
        "sol_code": None,
        "best_solution": None,
        "best_bound": None,
    },
    "scip500-bab5": {
        "version": "5.0.0",
        "time": 7200.00,
        "nodes": 120255,
        "status": "time limit reached",
        "status_code": c.LpStatusTimeLimit,
        "sol_code": c.LpSolutionIntegerFeasible,
        "best_solution": -1.06411840100000e05,
        "best_bound": -1.06736016607273e05,
        "matrix": {"constraints": 4964, "variables": 21600, "nonzeros": None},
        "matrix_post": {"constraints": 4730, "variables": 21432, "nonzeros": None},
        "presolve": {"time": 2.32, "rows": 234, "cols": 168},
        "rootTime": 3.78,
        "first_relaxed": -1.17132691475000e05,
        "cut_info": {
            "time": 17.3,
            "cuts": {
                "clique": 32,
                "flowcover": 15,
                "gomory": 2042,
                "impliedbounds": 54374,
                "strongcg": 20,
                "zerohalf": 14390,
            },
            "best_bound": -108071.2,
            "best_solution": None,
        },
    },
    "scip500-enlight13": {
        "time": 0.01,
        "nodes": 1,
        "status_code": c.LpStatusSolved,
        "sol_code": c.LpSolutionOptimal,
        "best_solution": 71,
        "best_bound": 71,
    },
    "scip500-enlight14": {
        "time": 0.01,
        "nodes": 1,
        "status_code": c.LpStatusInfeasible,
        "sol_code": c.LpSolutionInfeasible,
        "best_solution": None,
        "best_bound": None,
    },
    "scip500-mine-90-10": {
        "time": 45.86,
        "nodes": 1483,
        "status_code": c.LpStatusSolved,
        "sol_code": c.LpSolutionOptimal,
        "best_solution": -5.66395707870830e08,
        "best_bound": -5.66395707870830e08,
    },
    "scip500-satellites1-25": {
        "time": 454.56,
        "nodes": 424,
        "status_code": c.LpStatusSolved,
        "sol_code": c.LpSolutionOptimal,
        "best_solution": -5,
        "best_bound": -5,
    },
    "scip500-tanglegram2": {
        "time": 5.82,
        "nodes": 3,
        "status_code": c.LpStatusSolved,
        "sol_code": c.LpSolutionOptimal,
        "best_solution": 443,
        "best_bound": 443,
    },
    "scip501-in-memlim": {
        # presolving ran out of memory: no dual bound nor gap in the summary
        "version": "5.0.1",
        "time": 63.27,
        "nodes": 0,
        "status_code": c.LpStatusMemoryLimit,
        "sol_code": c.LpSolutionNoSolutionFound,
        "best_solution": None,
        "best_bound": None,
        "matrix_post": None,
        "progress": [],
    },
    "scip600-in-memlim": {
        "version": "6.0.0",
        "time": 70.67,
        "nodes": 1,
        "status_code": c.LpStatusMemoryLimit,
        "sol_code": c.LpSolutionNoSolutionFound,
        "best_solution": None,
        "best_bound": 13.0,
    },
    "scip921-mkp_small": {
        "version": "9.2.1",
        "time": 0.05,
        "nodes": 1,
        "status": "optimal solution found",
        "status_code": c.LpStatusSolved,
        "sol_code": c.LpSolutionOptimal,
        "best_solution": 1592,
        "best_bound": 1592,
        "matrix": {"constraints": 5, "variables": 40, "nonzeros": None},
        "matrix_post": {"constraints": 5, "variables": 40, "nonzeros": 200},
    },
    "scip921-mkp_hard": {
        # two runs (one restart): nodes is the total over both
        "version": "9.2.1",
        "time": 1.19,
        "nodes": 629,
        "status_code": c.LpStatusSolved,
        "sol_code": c.LpSolutionOptimal,
        "best_solution": 4768,
        "best_bound": 4768,
        "matrix_post": {"constraints": 29, "variables": 91, "nonzeros": 2389},
    },
    "scip921-mkp_big-timelimit": {
        # three runs: matrix_post describes the model presolved after the last restart
        "version": "9.2.1",
        "time": 15.00,
        "nodes": 2053,
        "status": "time limit reached",
        "status_code": c.LpStatusTimeLimit,
        "sol_code": c.LpSolutionIntegerFeasible,
        "best_solution": 15038,
        "best_bound": 1.50596946211586e04,
        "gap": 0.14,
        "matrix": {"constraints": 30, "variables": 400, "nonzeros": None},
        "matrix_post": {"constraints": 322, "variables": 247, "nonzeros": 33846},
        "presolve": {"time": 0.12, "rows": 0, "cols": 0},
        "first_relaxed": 1.50676339380882e04,
        "cut_info": {
            "time": 1.6,
            "cuts": {"aggregation": 159, "gomory": 239},
            "best_bound": 15059.8,
            "best_solution": 15038.0,
        },
    },
    "scip921-infeasible": {
        "time": 0.0,
        "nodes": 0,
        "status_code": c.LpStatusInfeasible,
        "sol_code": c.LpSolutionInfeasible,
        "best_solution": None,
        "best_bound": None,
    },
    "scip921-unbounded": {
        "time": 0.0,
        "nodes": 0,
        "status_code": c.LpStatusUnbounded,
        "sol_code": c.LpSolutionUnbounded,
        "best_solution": None,
        "best_bound": None,
    },
}


class SCIPDataTest(unittest.TestCase):
    def test_data(self):
        check_fileinfo(self, "SCIP", FILEINFO)

    def test_progress_spans_restarts(self):
        progress = SCIP(get_path("scip921-mkp_big-timelimit")).get_progress()
        self.assertTrue(all(isinstance(row, SCIPProgressRow) for row in progress))
        # the root node is printed again at the start of each of the 3 runs
        restarts = [
            i
            for i in range(1, len(progress))
            if progress[i].Node == 1 and (progress[i - 1].Node or 0) > 1
        ]
        self.assertGreaterEqual(len(restarts), 1)
        last = progress[-1]
        self.assertEqual(last.Node, 1000)
        self.assertEqual(last.NodesLeft, 895)
        self.assertEqual(last.BestInteger, 15038.0)


class SCIPParsingTest(unittest.TestCase):
    def test_expand_suffix(self):
        self.assertEqual(_expand_suffix("8044k"), "8044000")
        self.assertEqual(_expand_suffix(" 2666M"), "2666000000")
        self.assertEqual(_expand_suffix("120"), "120")
        self.assertEqual(_expand_suffix("-"), "-")
        self.assertEqual(float(_expand_suffix("5132s", time=True)), 5132)
        self.assertEqual(float(_expand_suffix("6.6s", time=True)), 6.6)
        self.assertEqual(float(_expand_suffix("1.5h", time=True)), 5400)
        self.assertEqual(float(_expand_suffix("2.0m", time=True)), 120)

    def test_progress_line_v5(self):
        log = SCIP("", content=True)
        header = (
            " time | node  | left  |LP iter|LP it/n| mem |mdpt |frac |vars |cons |cols"
            " |rows |cuts |confs|strbr|  dualbound   | primalbound  |  gap"
        )
        names = [name.strip() for name in header.split("|")]
        line = (
            "F14.8s|     1 |     0 | 12835 |     - |  39M|   0 |   0 |2728 |1443 |2728"
            " |2266 | 844 |   0 |   0 | 1.094157e+03 | 3.166000e+03 | 189.36%"
        )
        row = log.parse_progress_line(line, names)
        self.assertEqual(
            row,
            SCIPProgressRow(
                Node=1,
                NodesLeft=0,
                BestInteger=3166.0,
                BestBound=1094.157,
                Time=14.8,
                Gap=189.36,
                Depth=0,
                LpIters=12835,
                Cuts=844,
                Confl=0,
                Source="F",
            ),
        )
        line = (
            " 5132s| 70000 |  3477 |  8044k| 114.2 |2666M|  87 |  16 |  21k|5584 |  21k"
            " |5014 |  52k|  15k|  26k|-1.069576e+05 |      --      |    Inf "
        )
        row = log.parse_progress_line(line, names)
        assert row is not None
        self.assertEqual(row.Time, 5132)
        self.assertEqual(row.Node, 70000)
        self.assertEqual(row.LpIters, 8044000)
        self.assertEqual(row.ItpNode, 114)
        self.assertEqual(row.Cuts, 52000)
        self.assertEqual(row.Confl, 15000)
        self.assertIsNone(row.BestInteger)
        self.assertIsNone(row.Gap)
        self.assertIsNone(row.Source)

    def test_progress_line_v9(self):
        log = SCIP("", content=True)
        header = (
            " time | node  | left  |LP iter|LP it/n|mem/heur|mdpt |vars |cons |rows"
            " |cuts |sepa|confs|strbr|  dualbound   | primalbound  |  gap   | compl. "
        )
        names = [name.strip() for name in header.split("|")]
        line = (
            "p 0.1s|     1 |     0 |     0 |     - |   locks|   0 | 400 |  30 |  30"
            " |   0 |  0 |   0 |   0 | 2.100800e+04 | 1.010500e+04 | 107.90%| unknown"
        )
        row = log.parse_progress_line(line, names)
        assert row is not None
        self.assertEqual(row.Source, "p")
        self.assertEqual(row.Time, 0.1)
        self.assertEqual(row.BestBound, 21008.0)
        self.assertEqual(row.BestInteger, 10105.0)
        self.assertEqual(row.Gap, 107.9)
        self.assertIsNone(row.Explored)
        line = (
            "  12s|  1000 |   200 | 50000 |  48.0 |   12M  |  15 | 400 |  30 |  35"
            " |  40 |  2 |  77 |   0 | 2.100000e+04 | 1.010500e+04 | 107.82%| 12.34%"
        )
        row = log.parse_progress_line(line, names)
        assert row is not None
        self.assertEqual(row.Explored, 12.34)
        self.assertEqual(row.ItpNode, 48)
        self.assertEqual(row.Cuts, 40)
        self.assertEqual(row.Confl, 77)

    def test_cuts_v9_skips_subseparators(self):
        # fmt: off
        content = (
            "Separators         :   ExecTime  SetupTime      Calls  RootCalls    Cutoffs    DomReds  FoundCuts ViaPoolAdd  DirectAdd    Applied ViaPoolApp  DirectApp      Conss\n"
            "  cut pool         :       1.05          -        958         65          -          -      21677      27222          -          -          -          -          -\n"
            "  aggregation      :       3.37       0.00        428         34          0          0       4759       5612          0        182        182          0          0\n"
            "  > cmir           :          -          -          -          -          -          -          -       5533          0        178        178          0          -\n"
            "  clique           :       0.00       0.00         13         13          0          0          0          0          0          0          0          0          0\n"
            "Cutselectors       :   ExecTime  SetupTime      Calls\n"
        )
        # fmt: on
        self.assertEqual(SCIP(content, content=True).get_cuts(), {"aggregation": 182})

    def test_no_separators(self):
        self.assertEqual(SCIP("nothing here", content=True).get_cuts(), {})


if __name__ == "__main__":
    unittest.main()
