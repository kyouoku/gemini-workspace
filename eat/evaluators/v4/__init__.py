"""First-Principles 2.5D Photonic Crystal Evaluator Package (`eat.evaluators.v4`)."""
from __future__ import annotations

import os

for _env_var in (
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
    "NUMEXPR_NUM_THREADS",
):
    os.environ.setdefault(_env_var, "2")

from .gates import check_fabrication_gates, extract_geometry
from .scoring import compute_v4_score


def __getattr__(name: str):
    if name in ("evaluate_cavity_v4", "load_calibration"):
        from . import evaluator_v4

        return getattr(evaluator_v4, name)
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")


__all__ = [
    "check_fabrication_gates",
    "compute_v4_score",
    "evaluate_cavity_v4",
    "extract_geometry",
    "load_calibration",
]
