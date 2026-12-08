__all__ = ["CBC", "CPLEX", "CPSAT", "GUROBI", "HIGHS", "SCIP", "LogFile"]

from .base import LogFile
from .cbc import CBC
from .cplex import CPLEX
from .cpsat import CPSAT
from .gurobi import GUROBI
from .highs import HIGHS
from .scip import SCIP

__map = {
    "CPLEX": CPLEX,
    "GUROBI": GUROBI,
    "CBC": CBC,
    "CPSAT": CPSAT,
    "HIGHS": HIGHS,
    "SCIP": SCIP,
}


def get_info_solver(path, solver, **options):
    my_solver = get_solver(solver)
    if my_solver is None:
        raise ValueError(f"solver {solver} is not recognized")
    log = my_solver(path, **options)
    return log.get_log_info()


def get_solver(solver):
    my_solver = __map.get(solver)
    if my_solver is None:
        raise ValueError(f"solver {solver} is not recognized")
    return my_solver
