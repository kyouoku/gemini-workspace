#!/usr/bin/env python3
"""Fine-tuning of Anisotropic Bichromatic Core Ansatz.
Targets V_m ~ 2.6 - 3.2 while maximizing Q_ideal and mode selectivity Q0/Q1.
"""
import sys
import math
from pathlib import Path

repo_eat = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(repo_eat))

from candidates.Ansatz_Architect.bench import test_design
from candidates.Ansatz_Architect.family4_aniso_bichromatic import build_aniso_bichromatic_cavity

if __name__ == "__main__":
    def cand():
        return build_aniso_bichromatic_cavity(
            a_nm=197.0,
            r0_nm=38.7,
            t_nm=150.0,
            A1_nm=48.0,
            sigma1x_nm=330.0,
            sigma1y_nm=250.0,
            p1=2.0,
            A2_nm=145.0,
            sigma2_nm=650.0,
            p2=3.2,
        )
    test_design(cand, "tuned_aniso_bichromatic_v1")
