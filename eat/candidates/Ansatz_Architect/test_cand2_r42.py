#!/usr/bin/env python3
"""Candidate 2: Bichromatic Core with Optimized Bragg Radius r0 = 42.0 nm.
Increases mirror bandgap strength from 0.71 to ~0.93 while preserving w_min >= 70 nm.
"""
import sys
import math
from pathlib import Path

repo_eat = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(repo_eat))

from candidates.Ansatz_Architect.bench import test_design
from candidates.Ansatz_Architect.family3_bichromatic import build_bichromatic_cavity

if __name__ == "__main__":
    def cand():
        return build_bichromatic_cavity(
            a_nm=197.0,
            r0_nm=42.0,
            t_nm=150.0,
            A1_nm=50.0,
            sigma1_nm=300.0,
            p1=2.0,
            A2_nm=140.0,
            sigma2_nm=650.0,
            p2=3.5,
        )
    test_design(cand, "bichromatic_r42")
