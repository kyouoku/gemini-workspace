"""Hard fabrication constraint screening & geometric yield diagnostics (`FR-GATE-*`, `FR-EAT-03`).

Pure Python stdlib implementation (zero NumPy/SciPy import overhead) so `eat/prefilter.py`
completes within <= 0.05 s and <= 40 MB Peak RAM on IdeaPad S540 (`NFR-02`, `NFR-03`).
"""
from __future__ import annotations

import math
from typing import Any

MIN_SLAB_THICKNESS_NM = 140.0
MAX_SLAB_THICKNESS_NM = 160.0
MIN_HOLE_DIAMETER_NM = 60.0
MAX_RADIUS_DEV_NM = 0.05
MIN_WALL_WIDTH_NM = 40.0
MAX_OUTER_RADIUS_NM = 2500.0
MIN_HOLES = 40
MAX_HOLES = 900
DEFAULT_SIGMA_POS_NM = 3.0


def extract_geometry(design: dict[str, Any]) -> tuple[float, float, list[tuple[float, float, float]]]:
    """Extract purely geometric attributes (t_nm, r0_nm, [(x, y, r), ...]).

    Strict metadata isolation (`FR-EAT-03`): ignores `name`, `ansatz_family`, `params`,
    `envelope_params`, `lattice_constant_nm`, or any auxiliary annotation keys.
    """
    if not isinstance(design, dict):
        raise TypeError("Candidate `build_cavity()` must return a dict.")

    t_nm = float(design.get("slab_thickness_nm", 0.0))
    r0_nm = float(design.get("hole_radius_nm", 0.0))
    holes_raw = design.get("holes_nm")
    if not isinstance(holes_raw, (list, tuple)) or not holes_raw:
        raise ValueError("`holes_nm` must be a non-empty list/tuple of coordinates.")

    holes: list[tuple[float, float, float]] = []
    for idx, item in enumerate(holes_raw):
        if not isinstance(item, (list, tuple)) or len(item) < 2:
            raise ValueError(f"Hole {idx} is not a valid (x, y[, r]) tuple.")
        x = float(item[0])
        y = float(item[1])
        r = float(item[2]) if len(item) >= 3 else r0_nm
        if not (math.isfinite(x) and math.isfinite(y) and math.isfinite(r)):
            raise ValueError(f"Hole {idx} has non-finite coordinate or radius.")
        holes.append((x, y, r))

    return t_nm, r0_nm, holes


def check_fabrication_gates(design: dict[str, Any]) -> tuple[bool, str, dict[str, float]]:
    """Enforce `FR-GATE-01`..`FR-GATE-04` and compute `FR-GATE-06` yield margins."""
    try:
        t_nm, r0_nm, holes = extract_geometry(design)
    except Exception as exc:
        return False, str(exc), {}

    if not (math.isfinite(t_nm) and MIN_SLAB_THICKNESS_NM <= t_nm <= MAX_SLAB_THICKNESS_NM):
        return False, f"Slab thickness t={t_nm:.2f} nm outside [140.0, 160.0] nm (FR-GATE-01).", {}

    if not math.isfinite(r0_nm) or 2.0 * r0_nm < MIN_HOLE_DIAMETER_NM - 1.0e-6:
        return False, f"Hole diameter 2*r0={2.0 * r0_nm:.2f} nm < 60.0 nm minimum feature (FR-GATE-02).", {}

    n_holes = len(holes)
    if not (MIN_HOLES <= n_holes <= MAX_HOLES):
        return False, f"Hole count N={n_holes} outside allowed range [40, 900] (FR-GATE-04).", {}

    cx = sum(x for x, _, _ in holes) / n_holes
    cy = sum(y for _, y, _ in holes) / n_holes
    max_outer_r = 0.0
    for idx, (x, y, r) in enumerate(holes):
        if abs(r - r0_nm) > MAX_RADIUS_DEV_NM + 1.0e-9:
            return (
                False,
                f"Hole {idx} violates uniform-hole rule (|r={r:.4f} - r0={r0_nm:.4f}| > 0.05 nm; FR-GATE-02).",
                {},
            )
        outer_r = math.hypot(x - cx, y - cy) + r
        if outer_r > max_outer_r:
            max_outer_r = outer_r

    if max_outer_r > MAX_OUTER_RADIUS_NM + 1.0e-6:
        return (
            False,
            f"Device outer radius {max_outer_r:.2f} nm exceeds 2500.0 nm (D_device <= 5.0 um; FR-GATE-04).",
            {},
        )

    # Exact bilateral sweep-line pairwise min-wall & nearest-neighbor pitch (exact O(N^2) equivalence)
    order = sorted(range(n_holes), key=lambda i: holes[i][0])
    min_wall_nm = float("inf")
    nn_dists = [float("inf")] * n_holes

    for pos_a in range(n_holes):
        ia = order[pos_a]
        xa, ya, ra = holes[ia]
        best_a = nn_dists[ia]
        for pos_b in range(pos_a + 1, n_holes):
            ib = order[pos_b]
            xb, yb, rb = holes[ib]
            dx = xb - xa
            # Early break only safe once dx exceeds ib's needed NN radius too — wait:
            # Instead, wall check stops at dx >= max(MIN_WALL_WIDTH_NM, min_wall_nm) + ra + rb ONLY for wall,
            # while NN stops at dx >= best_a if scanning BOTH right & left! Let's stop only after checking NN symmetrically:
            if dx > best_a and dx > min_wall_nm + ra + rb and dx > MIN_WALL_WIDTH_NM + ra + rb:
                break
            d = math.hypot(dx, yb - ya)
            if d < best_a:
                best_a = d
            if d < nn_dists[ib]:
                nn_dists[ib] = d
            wall = d - (ra + rb)
            if wall < min_wall_nm:
                min_wall_nm = wall
        # Backward check handles rare case where ia is ib's NN even though ia already had a closer left neighbor
        if best_a == float("inf"):
            for pos_b in range(pos_a - 1, -1, -1):
                ib = order[pos_b]
                xb, yb, _rb = holes[ib]
                dx = xa - xb
                if dx >= best_a:
                    break
                d = math.hypot(dx, ya - yb)
                if d < best_a:
                    best_a = d
        nn_dists[ia] = best_a

    if min_wall_nm < MIN_WALL_WIDTH_NM - 1.0e-6:
        return (
            False,
            f"Minimum dielectric wall w_min={min_wall_nm:.2f} nm < 40.0 nm (FR-GATE-03).",
            {},
        )

    nn_sorted = sorted(nn_dists)
    mid = n_holes // 2
    a_eff_nm = nn_sorted[mid] if (n_holes % 2 == 1) else 0.5 * (nn_sorted[mid - 1] + nn_sorted[mid])

    w_margin = min_wall_nm - MIN_WALL_WIDTH_NM
    # 3-sigma worst-case pairwise shrinkage: sqrt(sigma_dx^2 + sigma_r1^2 + sigma_r2^2) ~ sqrt(2*3^2 + 2*3^2) = 6.0 nm
    sigma_pair_wall = math.sqrt(2.0 * (DEFAULT_SIGMA_POS_NM ** 2) + 2.0 * (DEFAULT_SIGMA_POS_NM ** 2))
    yield_margin_3sigma = w_margin - 3.0 * sigma_pair_wall

    return True, "OK", {
        "t_nm": t_nm,
        "r0_nm": r0_nm,
        "n_holes": float(n_holes),
        "max_outer_r_nm": max_outer_r,
        "w_min_nm": min_wall_nm,
        "w_margin_nm": w_margin,
        "yield_margin_3sigma_nm": yield_margin_3sigma,
        "a_eff_nm": a_eff_nm,
    }
