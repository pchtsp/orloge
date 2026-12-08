import re
from collections.abc import Sequence
from dataclasses import dataclass

from .base import LogFile, MIPProgressRow, _cast_progress_field
from .constants import (
    LpStatusInfeasible,
    LpStatusMemoryLimit,
    LpStatusNotSolved,
    LpStatusSolved,
    LpStatusTimeLimit,
    LpStatusUnbounded,
)

# SCIP prints +/-1e+20 as "infinity" (e.g. no solution or infeasible problem)
_SCIP_INFINITY = 1e20

_MULTIPLIERS = {"k": 1e3, "M": 1e6, "G": 1e9, "T": 1e12}
_TIME_UNITS = {"s": 1, "m": 60, "h": 3600, "d": 86400, "y": 31536000}

# progress table column name -> SCIPProgressRow field
_COLUMN_MAP = {
    "time": "Time",
    "node": "Node",
    "left": "NodesLeft",
    "LP iter": "LpIters",
    "LP it/n": "ItpNode",
    "mdpt": "Depth",
    "cuts": "Cuts",
    "confs": "Confl",
    "dualbound": "BestBound",
    "primalbound": "BestInteger",
    "gap": "Gap",
    "compl.": "Explored",
}

# placeholders SCIP prints when a column has no value
_EMPTY_CELLS = {"", "-", "--", "Inf", "unknown"}

_HEADER = re.compile(r"^ time \|")
_ROW = re.compile(r"^.\s*\d+(?:\.\d+)?[smhdy]\|")


@dataclass
class SCIPProgressRow(MIPProgressRow):
    Gap: float | None = None
    Depth: int | None = None
    LpIters: int | None = None
    ItpNode: int | None = None
    Cuts: int | None = None
    Confl: int | None = None
    Explored: float | None = None
    Source: str | None = None


def _expand_suffix(value: str, time: bool = False) -> str:
    """
    SCIP abbreviates wide numbers in its progress table ("8044k", "2666M")
    and prints times with a unit ("6.6s", "5132s", "1.5h").
    Returns the plain number as a string; anything else is returned untouched.
    """
    value = value.strip()
    units = _TIME_UNITS if time else _MULTIPLIERS
    match = re.fullmatch(r"([+-]?\d+(?:\.\d+)?)([a-zA-Z])", value)
    if match is None or match.group(2) not in units:
        return value
    number = float(match.group(1)) * units[match.group(2)]
    return repr(number) if time else str(int(number))


def _bound(value: str) -> float | None:
    number = float(value)
    return None if abs(number) >= _SCIP_INFINITY else number


class SCIP(LogFile):
    name = "SCIP"

    def __init__(self, path, **options):
        super().__init__(path, **options)
        self.solver_status_map = {
            "optimal solution found": LpStatusSolved,
            "infeasible": LpStatusInfeasible,
            "infeasible or unbounded": LpStatusInfeasible,
            "unbounded": LpStatusUnbounded,
            "time limit reached": LpStatusTimeLimit,
            "memory limit reached": LpStatusMemoryLimit,
            "gap limit reached": LpStatusNotSolved,
            "node limit reached": LpStatusNotSolved,
            "total node limit reached": LpStatusNotSolved,
            "stall node limit reached": LpStatusNotSolved,
            "solution limit reached": LpStatusNotSolved,
            "best solution limit reached": LpStatusNotSolved,
            "restart limit reached": LpStatusNotSolved,
            "user interrupt": LpStatusNotSolved,
        }
        self.version_regex = r"SCIP version (\S+)"

    def get_stats(self):
        # summary printed after solving; some lines may be missing
        # (e.g. no "Dual Bound" nor "Gap" when presolving hits the memory limit)
        status = self.apply_regex(
            r"^SCIP Status\s*:.*\[(.+)\]", pos=0, flags=re.MULTILINE
        )
        if status is None:
            return None, None, None, None
        objective = bound = gap_rel = None
        primal = self.apply_regex(
            rf"^Primal Bound\s*:\s*({self.number}) \((\d+) solutions?\)",
            flags=re.MULTILINE,
        )
        if primal is not None and int(primal[1]) > 0:
            objective = _bound(primal[0])
        dual = self.apply_regex(
            rf"^Dual Bound\s*:\s*({self.number})", pos=0, flags=re.MULTILINE
        )
        if dual is not None:
            bound = _bound(dual)
        gap = self.apply_regex(r"^Gap\s*:\s*(\S+)", pos=0, flags=re.MULTILINE)
        if gap is not None and gap != "infinite":
            gap_rel = float(gap)
        return status, objective, bound, gap_rel

    def get_time(self):
        regex = rf"Solving Time \(sec\)\s*:\s*{self.numberSearch}"
        return self.apply_regex(regex, content_type="float", pos=0)

    def get_nodes(self):
        # after restarts SCIP reports the last run's nodes and the total
        regex = r"Solving Nodes\s*: (\d+)(?: \(total of (\d+) nodes)?"
        result = self.apply_regex(regex)
        if result is None:
            return None
        last_run, total = result
        return int(total) if total else int(last_run)

    def get_matrix(self):
        regex = rf"original problem has {self.numberSearch} variables .* and {self.numberSearch} constraints"
        result = self.apply_regex(regex, content_type="int")
        if result is None:
            return None
        variables, constraints = result
        return constraints, variables, None

    def get_matrix_post(self):
        # the model is presolved again after each restart:
        # we take the last one, which is the one the statistics describe
        regex = rf"presolved problem has {self.numberSearch} variables .* and {self.numberSearch} constraints"
        result = self.apply_regex(regex, content_type="int", num=-1)
        if result is None:
            return None
        variables, constraints = result
        regex = rf"Presolved Problem\s*:[\s\S]*?Nonzeros\s*:\s*{self.numberSearch} constraint"
        nonzeros = self.apply_regex(regex, content_type="int", pos=0)
        return constraints, variables, nonzeros

    def get_lp_presolve(self):
        # first presolving round: relative to the original problem
        regex = rf"Presolving Time: {self.numberSearch}"
        time = self.apply_regex(regex, content_type="float", pos=0)
        regex = rf"presolving \(.*\):\n {self.numberSearch} deleted vars, {self.numberSearch} deleted constraints"
        result = self.apply_regex(regex, content_type="int")
        if time is None and result is None:
            return None
        if result is None:
            result = None, None
        return {"time": time, "rows": result[1], "cols": result[0]}

    def get_root_time(self):
        regex = rf"First LP Time\s*:\s*{self.numberSearch}"
        return self.apply_regex(regex, content_type="float", pos=0)

    def get_first_relax(self, progress):
        # the first dual bound in the progress table is often a trivial bound
        # printed by a heuristic before the root LP is solved
        regex = rf"First LP value\s*:\s*{self.numberSearch}"
        value = self.apply_regex(regex, pos=0)
        if value is not None:
            return _bound(value)
        return super().get_first_relax(progress)

    def get_cuts(self):
        lines = self.content.splitlines()
        start = next(
            (i for i, line in enumerate(lines) if line.startswith("Separators ")),
            None,
        )
        if start is None:
            return {}
        header = lines[start].split(":", 1)[1].split()
        if "Applied" not in header:
            return {}
        position = header.index("Applied")
        cuts = {}
        for line in lines[start + 1 :]:
            if not line.startswith("  "):
                break
            name, _, values = line.partition(":")
            name = name.strip()
            # skip the cut pool and the per-sub-separator rows ("> cmir")
            if name == "cut pool" or name.startswith(">"):
                continue
            values = values.split()
            if len(values) <= position:
                continue
            try:
                applied = int(values[position])
            except ValueError:
                continue
            if applied > 0:
                cuts[name] = applied
        return cuts

    def get_cuts_time(self):
        progress = self.get_progress()
        if not progress:
            return None
        branching = [
            row
            for row in progress
            if row.Node == 1 and row.NodesLeft is not None and row.NodesLeft >= 2
        ]
        if branching:
            return branching[0].Time
        return progress[-1].Time

    @staticmethod
    def get_results_after_cuts(progress: Sequence[MIPProgressRow]):
        # SCIP numbers the root node as 1
        matches = [row for row in progress if row.Node == 1]
        if not matches:
            return None, None
        last = matches[-1]
        return last.BestBound, last.BestInteger

    def parse_progress_line(
        self, line: str, header: Sequence[str]
    ) -> SCIPProgressRow | None:
        """
        Parses one row of the progress table, using the column names of the
        last header printed (they change between SCIP versions and settings).
        The first character of the row (Source) is the heuristic that found a
        new incumbent (or a blank).
        """
        source = line[0].strip() or None
        cells = line[1:].split("|")
        kwargs = {}
        for name, cell in zip(header, cells):
            field = _COLUMN_MAP.get(name)
            if field is None:
                continue
            value = _expand_suffix(cell, time=field == "Time")
            if field == "Explored":
                value = value.rstrip("%")
            if value in _EMPTY_CELLS:
                value = None
            kwargs[field] = _cast_progress_field(field, value)
        try:
            return SCIPProgressRow(Source=source, **kwargs)
        except TypeError:
            return None

    def get_progress(self) -> Sequence[SCIPProgressRow]:
        header: list[str] = []
        rows = []
        for line in self.content.splitlines():
            if _HEADER.match(line):
                header = [name.strip() for name in line.split("|")]
                continue
            if not header or not _ROW.match(line):
                continue
            row = self.parse_progress_line(line, header)
            if row is not None:
                rows.append(row)
        return rows
