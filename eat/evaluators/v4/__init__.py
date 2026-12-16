"""First-Principles 2.5D Photonic Crystal Evaluator Package (`eat.evaluators.v4`, rev4 / v4.2)."""
from __future__ import annotations

import os

for _env_var in (
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
    "NUMEXPR_NUM_THREADS",
):
    os.environ.setdefault(_env_var, "2")

from .gates import check_fabrication_gates, extract_geometry, extract_outer_boundary
from .scoring import compute_v4_score


def __getattr__(name: str):
    if name in ("evaluate_cavity_v4", "load_calibration"):
        from . import evaluator_v4

        return getattr(evaluator_v4, name)
    if name in ("compute_hole_gradients_v4", "compute_local_adjoint_gradients"):
        from . import adjoint_25d

        return getattr(adjoint_25d, name)
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")


__all__ = [
    "check_fabrication_gates",
    "compute_hole_gradients_v4",
    "compute_local_adjoint_gradients",
    "compute_v4_score",
    "evaluate_cavity_v4",
    "extract_geometry",
    "extract_outer_boundary",
    "load_calibration",
]
