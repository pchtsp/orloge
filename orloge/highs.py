import re
from collections.abc import Sequence
from dataclasses import dataclass

from .base import LogFile, MIPProgressRow
from .constants import (
    LpStatusInfeasible,
    LpStatusMemoryLimit,
    LpStatusNotSolved,
    LpStatusSolved,
    LpStatusTimeLimit,
    LpStatusUnbounded,
)


@dataclass
class HIGHSProgressRow(MIPProgressRow):
    Source: str | None = None
    Explored: float | None = None
    Gap: float | None = None
    Cuts: int | None = None
    Confl: int | None = None
    LpIters: int | None = None


# HiGHS abbreviates big counts in the progress table: 11516k, 1211m
_SUFFIX_MULTIPLIER = {"k": 1_000, "m": 1_000_000}
# values that mean "no number here" in the progress table
_NO_VALUE = {"inf", "-inf", "+inf", "Large"}

_PROGRESS_ROW = re.compile(
    r"^\s?(?P<src>[A-Za-z])?\s+"
    r"(?P<node>\d+[km]?)\s+(?P<queue>\d+[km]?)\s+(?P<leaves>\d+[km]?)\s+"
    r"(?P<expl>[\d.]+)%\s+"
    r"(?P<bound>\S+)\s+(?P<sol>\S+)\s+(?P<gap>\S+?)%?\s+"
    r"(?P<cuts>\d+[km]?)\s+(?P<inlp>\d+[km]?)\s+(?P<confl>\d+[km]?)\s+"
    r"(?P<iters>\d+[km]?)\s+(?P<time>[\d.]+)s\s*$"
)

# the "Leaves" and "InLp" columns have no equivalent in other solvers
_KEPT_GROUPS = [n for n in _PROGRESS_ROW.groupindex if n not in ("leaves", "inlp")]


def _clean_value(value: str | None) -> str:
    """
    Normalizes a raw progress cell so the shared casting in base.py
    reads it right: expands the k/m suffixes into plain digits and
    turns infinite / missing values into "" (which becomes None).
    """
    if value is None or value in _NO_VALUE:
        return ""
    suffix = value[-1]
    if suffix in _SUFFIX_MULTIPLIER and value[:-1].isdigit():
        return str(int(value[:-1]) * _SUFFIX_MULTIPLIER[suffix])
    return value


def _to_float(value: str | None) -> float | None:
    """Casts a summary value, with HiGHS' 'inf' / '-' meaning no value."""
    if value is None:
        return None
    try:
        result = float(value)
    except ValueError:
        return None
    if result in (float("inf"), float("-inf")):
        return None
    return result


class HIGHS(LogFile):
    name = "HIGHS"

    def __init__(self, path, **options):
        super().__init__(path, **options)
        self.solver_status_map = {
            "Optimal": LpStatusSolved,
            "Infeasible": LpStatusInfeasible,
            "Primal infeasible or unbounded": LpStatusInfeasible,
            "Unbounded": LpStatusUnbounded,
            "Time limit reached": LpStatusTimeLimit,
            "Memory limit reached": LpStatusMemoryLimit,
            "Iteration limit reached": LpStatusNotSolved,
            "Solution limit reached": LpStatusNotSolved,
            "Interrupted by user": LpStatusNotSolved,
            "Interrupted by HiGHS": LpStatusNotSolved,
            "Bound on objective reached": LpStatusNotSolved,
            "Target for objective reached": LpStatusNotSolved,
            "Unknown": LpStatusNotSolved,
        }
        self.version_regex = r"Running HiGHS (\d+\.\d+\.\d+)"
        self.progress_names = [
            "Source",
            "Node",
            "NodesLeft",
            "Explored",
            "BestBound",
            "BestInteger",
            "Gap",
            "Cuts",
            "Confl",
            "LpIters",
            "Time",
        ]
        self.progress_filter = (
            r"(^\s?[A-Za-z]?\s+\d+[km]?\s+\d+[km]?\s+\d+[km]?\s+[\d.]+%.*s\s*$)"
        )
        self.progress_row_cls = HIGHSProgressRow

    def _is_mip(self) -> bool:
        return self.apply_regex(r"^Solving report", flags=re.MULTILINE) is not None

    def _report_value(self, label: str) -> str | None:
        """Gets the first token after a label of the MIP 'Solving report'."""
        regex = rf"^\s+{label}\s+(\S.*?)\s*$"
        return self.apply_regex(regex, pos=0, flags=re.MULTILINE)

    def get_matrix(self):
        regex = (
            rf"^(?:MIP|LP|QP)\b.*? has {self.numberSearch} rows; "
            rf"{self.numberSearch} cols; {self.numberSearch} nonzeros"
        )
        return self.apply_regex(regex, content_type="int", flags=re.MULTILINE)

    def _presolve_reductions(self):
        regex = (
            r"Reductions: rows (\d+)\(([+-]\d+)\); columns (\d+)\(([+-]\d+)\); "
            r"nonzeros (\d+)\(([+-]\d+)\)"
        )
        return self.apply_regex(regex, content_type="int", flags=re.IGNORECASE)

    def get_matrix_post(self):
        result = self._presolve_reductions()
        if result is None:
            return None
        return [result[0], result[2], result[4]]

    def get_lp_presolve(self):
        time = self.apply_regex(
            rf"^\s+{self.numberSearch} \(Presolve\)",
            content_type="float",
            pos=0,
            flags=re.MULTILINE | re.IGNORECASE,
        )
        result = self._presolve_reductions()
        # HiGHS prints the change in size: (-88) means 88 were removed
        rows, cols = (-result[1], -result[3]) if result is not None else (None, None)
        return {"time": time, "rows": rows, "cols": cols}

    def get_stats(self):
        # status, objective, bound, gap_rel
        if self._is_mip():
            status = self._report_value("Status")
            objective = _to_float(self._report_value("Primal bound"))
            bound = _to_float(self._report_value("Dual bound"))
            gap = self._report_value("Gap")
            gap_rel = _to_float(gap.split("%")[0]) if gap is not None else None
            return status, objective, bound, gap_rel

        status = self.apply_regex(r"Model status\s*:\s*(.+?)\s*$", flags=re.MULTILINE)
        if status is None:
            return None, None, None, None
        objective = _to_float(
            self.apply_regex(rf"Objective value\s*:\s*{self.numberSearch}", pos=0)
        )
        if self.solver_status_map.get(status) != LpStatusSolved:
            return status, objective, None, None
        return status, objective, objective, 0

    def get_time(self):
        if self._is_mip():
            regex = rf"^\s+Timing\s+{self.numberSearch}"
        else:
            regex = rf"HiGHS run time\s*:\s*{self.numberSearch}"
        return self.apply_regex(regex, content_type="float", pos=0, flags=re.MULTILINE)

    def get_nodes(self):
        if not self._is_mip():
            return 0
        regex = rf"^\s+Nodes\s+{self.numberSearch}"
        return self.apply_regex(regex, content_type="int", pos=0, flags=re.MULTILINE)

    def get_cuts(self):
        # HiGHS does not report the applied cuts by type
        return {}

    def get_first_relax(self, progress: Sequence[MIPProgressRow]) -> float | None:
        # the very first rows carry a trivial bound computed before the
        # root LP is solved: we want the first bound after some LP iteration
        for row in progress:
            if (
                isinstance(row, HIGHSProgressRow)
                and row.LpIters
                and row.BestBound is not None
            ):
                return row.BestBound
        return None

    def process_line(self, line):
        find = _PROGRESS_ROW.search(line)
        if not find:
            return None
        return tuple(_clean_value(find.group(n)) for n in _KEPT_GROUPS)
