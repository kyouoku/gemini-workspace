"""Hard fabrication constraint screening & geometric yield diagnostics (`FR-GATE-*`, `FR-EAT-03`, rev4).

Pure Python stdlib implementation (zero NumPy/SciPy import overhead) so `eat/prefilter.py`
completes within <= 0.05 s and <= 40 MB Peak RAM on IdeaPad S540 (`NFR-02`, `NFR-03`).

rev4 Process Firewall Upgrades:
- Strict uniform circular holes (|r_i - r0| <= 0.05 nm, 2*r0 >= 60.0 nm)
- Minimum wall width w_min >= 40.0 nm (pairwise holes AND hole-to-finite-boundary clearance)
- Etch aspect-ratio cap: t / (2*r0) <= 2.80
- Multi-topology outer_boundary schema ("infinite_slab" [default], "disk", "nanobeam")
- Regime-aware slab thickness bounds (Regime A: [140, 180] nm; Regime B: [140, 200] nm)
- Optional geometric L3 core detector (EAT_BAN_L3_CORE=1) for Clean-Slate exploration
"""
from __future__ import annotations

import math
import os
from typing import Any

MIN_SLAB_THICKNESS_NM = 140.0
MAX_SLAB_THICKNESS_REGIME_A_NM = 180.0
MAX_SLAB_THICKNESS_REGIME_B_NM = 200.0
MIN_HOLE_DIAMETER_NM = 60.0
MAX_RADIUS_DEV_NM = 0.05
MIN_WALL_WIDTH_NM = 40.0
MAX_ASPECT_RATIO = 2.80
MAX_OUTER_RADIUS_NM = 2500.0
MAX_BEAM_LENGTH_NM = 10000.0
MAX_BEAM_WIDTH_NM = 1200.0
MIN_HOLES_2D = 40
MAX_HOLES_2D = 900
MIN_HOLES_NANOBEAM = 20
MAX_HOLES_NANOBEAM = 300
DEFAULT_SIGMA_POS_NM = 3.0

VALID_SLAB_SHAPES = ("infinite_slab", "disk", "nanobeam")


def extract_geometry(design: dict[str, Any]) -> tuple[float, float, list[tuple[float, float, float]]]:
    """Extract purely geometric attributes (t_nm, r0_nm, [(x, y, r), ...]).

    Strict metadata isolation (`FR-EAT-03`): ignores `name`, `ansatz_family`, `params`,
    `envelope_params`, `lattice_constant_nm`, `track`, or any auxiliary annotation keys.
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


def extract_outer_boundary(design: dict[str, Any]) -> dict[str, Any]:
    """Extract and validate optional physical outer boundary specification (rev4).

    Backward-compatible: omitting `outer_boundary` defaults to `{"slab_shape": "infinite_slab"}`.
    """
    if not isinstance(design, dict):
        raise TypeError("Candidate `build_cavity()` must return a dict.")

    raw = design.get("outer_boundary")
    if raw is None:
        return {"slab_shape": "infinite_slab"}
    if not isinstance(raw, dict):
        raise ValueError("`outer_boundary` must be a dict if provided.")

    shape = str(raw.get("slab_shape", "infinite_slab")).strip().lower()
    if shape not in VALID_SLAB_SHAPES:
        raise ValueError(f"Invalid `outer_boundary.slab_shape`={shape!r}; must be one of {VALID_SLAB_SHAPES}.")

    center_raw = raw.get("center_nm", (0.0, 0.0))
    if not isinstance(center_raw, (list, tuple)) or len(center_raw) != 2:
        raise ValueError("`outer_boundary.center_nm` must be a (cx, cy) pair.")
    cx = float(center_raw[0])
    cy = float(center_raw[1])
    if not (math.isfinite(cx) and math.isfinite(cy)):
        raise ValueError("`outer_boundary.center_nm` contains non-finite coordinates.")

    if shape == "infinite_slab":
        return {"slab_shape": "infinite_slab"}

    if shape == "disk":
        outer_r = float(raw.get("outer_radius_nm", 0.0))
        if not (math.isfinite(outer_r) and outer_r > 0.0):
            raise ValueError(f"`outer_boundary.outer_radius_nm`={outer_r} must be finite and > 0.")
        return {
            "slab_shape": "disk",
            "outer_radius_nm": outer_r,
            "center_nm": (cx, cy),
        }

    # nanobeam
    beam_len = float(raw.get("beam_length_nm", 0.0))
    beam_wid = float(raw.get("beam_width_nm", 0.0))
    angle_rad = float(raw.get("angle_rad", 0.0))
    if not (math.isfinite(beam_len) and beam_len > 0.0 and math.isfinite(beam_wid) and beam_wid > 0.0):
        raise ValueError(
            f"`outer_boundary` nanobeam requires finite positive beam_length_nm={beam_len}, beam_width_nm={beam_wid}."
        )
    if not math.isfinite(angle_rad):
        raise ValueError("`outer_boundary.angle_rad` must be finite.")
    return {
        "slab_shape": "nanobeam",
        "beam_length_nm": beam_len,
        "beam_width_nm": beam_wid,
        "center_nm": (cx, cy),
        "angle_rad": angle_rad,
    }


def _detect_linear_l3_core(holes: list[tuple[float, float, float]], a_eff_nm: float) -> bool:
    """Pure-geometry detector for conventional linear 3-missing-hole L3 defect cavities.

    Rotation- and translation-invariant: checks whether the hole centroid sits inside a
    triangular-lattice linear 3-vacancy corridor (0 holes at 0 and +-a along a lattice axis,
    surrounded by intact row-1/row-2 neighbors).
    """
    n = len(holes)
    if n < 60 or a_eff_nm <= 40.0:
        return False

    cx = sum(x for x, _, _ in holes) / n
    cy = sum(y for _, y, _ in holes) / n

    # Collect inner holes within 4.5*a of centroid
    inner: list[tuple[float, float]] = []
    r_lim2 = (4.5 * a_eff_nm) ** 2
    for x, y, _ in holes:
        dx = x - cx
        dy = y - cy
        if dx * dx + dy * dy <= r_lim2:
            inner.append((dx, dy))
    if len(inner) < 20:
        return False

    # Confirm empty core at origin (within 0.45*a)
    tol_empty2 = (0.45 * a_eff_nm) ** 2
    if any(dx * dx + dy * dy < tol_empty2 for dx, dy in inner):
        return False

    # Estimate dominant 6-fold bond orientation from inner nearest neighbors
    re6 = 0.0
    im6 = 0.0
    cnt = 0
    for i in range(len(inner)):
        xi, yi = inner[i]
        for j in range(i + 1, len(inner)):
            dx = inner[j][0] - xi
            dy = inner[j][1] - yi
            d = math.hypot(dx, dy)
            if 0.72 * a_eff_nm <= d <= 1.28 * a_eff_nm:
                ang = math.atan2(dy, dx)
                re6 += math.cos(6.0 * ang)
                im6 += math.sin(6.0 * ang)
                cnt += 1
    if cnt < 20:
        return False
    psi6_mag = math.hypot(re6, im6) / cnt
    if psi6_mag < 0.45:
        return False  # Not a triangular lattice

    base_ang = math.atan2(im6, re6) / 6.0
    s3_2 = math.sqrt(3.0) * 0.5
    for k in range(3):
        ang = base_ang + k * (math.pi / 3.0)
        ca, sa = math.cos(ang), math.sin(ang)
        rot = [(dx * ca + dy * sa, -dx * sa + dy * ca) for dx, dy in inner]

        # Check empty vacancies at (+-a, 0) within 0.45*a
        if any(math.hypot(u - a_eff_nm, v) < 0.45 * a_eff_nm or math.hypot(u + a_eff_nm, v) < 0.45 * a_eff_nm for u, v in rot):
            continue

        # Check axial end-holes near (+-2a, 0) allowing large L3 shifts (+-0.65*a along u, +-0.35*a along v)
        has_pos_end = any(1.60 * a_eff_nm <= u <= 2.75 * a_eff_nm and abs(v) <= 0.35 * a_eff_nm for u, v in rot)
        has_neg_end = any(-2.75 * a_eff_nm <= u <= -1.60 * a_eff_nm and abs(v) <= 0.35 * a_eff_nm for u, v in rot)
        if not (has_pos_end and has_neg_end):
            continue

        # Check row-1 neighbors at v ~ +-sqrt(3)/2 * a, u ~ +-0.5a, +-1.5a (expect >= 6 of 8)
        row1_hits = 0
        for sgn_v in (-1.0, 1.0):
            v_exp = sgn_v * s3_2 * a_eff_nm
            for u_exp in (-1.5 * a_eff_nm, -0.5 * a_eff_nm, 0.5 * a_eff_nm, 1.5 * a_eff_nm):
                if any(abs(u - u_exp) <= 0.35 * a_eff_nm and abs(v - v_exp) <= 0.45 * a_eff_nm for u, v in rot):
                    row1_hits += 1
        if row1_hits >= 6:
            return True

    return False


def check_fabrication_gates(
    design: dict[str, Any],
    *,
    regime: str | None = None,
    ban_l3_core: bool | None = None,
) -> tuple[bool, str, dict[str, Any]]:
    """Enforce rev4 `FR-GATE-01`..`FR-GATE-07` and compute geometric yield margins."""
    try:
        t_nm, r0_nm, holes = extract_geometry(design)
        outer = extract_outer_boundary(design)
    except Exception as exc:
        return False, str(exc), {}

    reg_str = (regime or os.environ.get("EAT_REGIME", "A_airbridge")).strip()
    max_t_nm = MAX_SLAB_THICKNESS_REGIME_B_NM if reg_str.upper().startswith("B") else MAX_SLAB_THICKNESS_REGIME_A_NM

    if not (math.isfinite(t_nm) and MIN_SLAB_THICKNESS_NM <= t_nm <= max_t_nm):
        return (
            False,
            f"Slab thickness t={t_nm:.2f} nm outside [{MIN_SLAB_THICKNESS_NM:.1f}, {max_t_nm:.1f}] nm for regime={reg_str} (FR-GATE-01).",
            {},
        )

    if not math.isfinite(r0_nm) or 2.0 * r0_nm < MIN_HOLE_DIAMETER_NM - 1.0e-6:
        return False, f"Hole diameter 2*r0={2.0 * r0_nm:.2f} nm < 60.0 nm minimum feature (FR-GATE-02).", {}

    aspect_ratio = t_nm / (2.0 * r0_nm)
    if aspect_ratio > MAX_ASPECT_RATIO + 1.0e-6:
        return (
            False,
            f"Etch aspect ratio t/(2*r0)={aspect_ratio:.3f} exceeds rev4 cap {MAX_ASPECT_RATIO:.2f} (FR-GATE-07).",
            {},
        )

    slab_shape = outer["slab_shape"]
    n_holes = len(holes)
    if slab_shape == "nanobeam":
        min_n, max_n = MIN_HOLES_NANOBEAM, MAX_HOLES_NANOBEAM
    else:
        min_n, max_n = MIN_HOLES_2D, MAX_HOLES_2D

    if not (min_n <= n_holes <= max_n):
        return (
            False,
            f"Hole count N={n_holes} outside allowed range [{min_n}, {max_n}] for slab_shape={slab_shape} (FR-GATE-04).",
            {},
        )

    # Uniform-hole check + topology-specific footprint & finite-boundary wall clearance
    cx = sum(x for x, _, _ in holes) / n_holes
    cy = sum(y for _, y, _ in holes) / n_holes
    max_outer_r = 0.0
    w_edge_min = float("inf")

    if slab_shape == "disk":
        r_disk = float(outer["outer_radius_nm"])
        bx, by = outer["center_nm"]
        if r_disk > MAX_OUTER_RADIUS_NM + 1.0e-6:
            return False, f"Disk outer_radius_nm={r_disk:.2f} nm exceeds 2500.0 nm (FR-GATE-04).", {}
        max_outer_r = r_disk
    elif slab_shape == "nanobeam":
        beam_len = float(outer["beam_length_nm"])
        beam_wid = float(outer["beam_width_nm"])
        bx, by = outer["center_nm"]
        ang = float(outer["angle_rad"])
        ca, sa = math.cos(-ang), math.sin(-ang)
        if beam_len > MAX_BEAM_LENGTH_NM + 1.0e-6 or beam_wid > MAX_BEAM_WIDTH_NM + 1.0e-6:
            return (
                False,
                f"Nanobeam footprint ({beam_len:.1f} x {beam_wid:.1f} nm) exceeds ({MAX_BEAM_LENGTH_NM:.0f} x {MAX_BEAM_WIDTH_NM:.0f} nm) (FR-GATE-04).",
                {},
            )
        half_l = 0.5 * beam_len
        half_w = 0.5 * beam_wid
        max_outer_r = math.hypot(half_l, half_w)

    for idx, (x, y, r) in enumerate(holes):
        if abs(r - r0_nm) > MAX_RADIUS_DEV_NM + 1.0e-9:
            return (
                False,
                f"Hole {idx} violates uniform-hole rule (|r={r:.4f} - r0={r0_nm:.4f}| > 0.05 nm; FR-GATE-02).",
                {},
            )
        if slab_shape == "infinite_slab":
            outer_r = math.hypot(x - cx, y - cy) + r
            if outer_r > max_outer_r:
                max_outer_r = outer_r
        elif slab_shape == "disk":
            edge_clear = r_disk - (math.hypot(x - bx, y - by) + r)
            if edge_clear < w_edge_min:
                w_edge_min = edge_clear
        else:  # nanobeam
            dx_b = x - bx
            dy_b = y - by
            u = dx_b * ca - dy_b * sa
            v = dx_b * sa + dy_b * ca
            edge_clear = min(half_l - (abs(u) + r), half_w - (abs(v) + r))
            if edge_clear < w_edge_min:
                w_edge_min = edge_clear

    if slab_shape == "infinite_slab" and max_outer_r > MAX_OUTER_RADIUS_NM + 1.0e-6:
        return (
            False,
            f"Device outer radius {max_outer_r:.2f} nm exceeds 2500.0 nm (D_device <= 5.0 um; FR-GATE-04).",
            {},
        )

    if slab_shape in ("disk", "nanobeam") and w_edge_min < MIN_WALL_WIDTH_NM - 1.0e-6:
        return (
            False,
            f"Minimum hole-to-outer-boundary wall w_edge={w_edge_min:.2f} nm < 40.0 nm (FR-GATE-03).",
            {},
        )

    # Exact bilateral sweep-line pairwise min-wall & nearest-neighbor pitch
    order = sorted(range(n_holes), key=lambda i: holes[i][0])
    min_pair_wall_nm = float("inf")
    nn_dists = [float("inf")] * n_holes

    for pos_a in range(n_holes):
        ia = order[pos_a]
        xa, ya, ra = holes[ia]
        best_a = nn_dists[ia]
        for pos_b in range(pos_a + 1, n_holes):
            ib = order[pos_b]
            xb, yb, rb = holes[ib]
            dx = xb - xa
            if dx > best_a and dx > min_pair_wall_nm + ra + rb and dx > MIN_WALL_WIDTH_NM + ra + rb:
                break
            d = math.hypot(dx, yb - ya)
            if d < best_a:
                best_a = d
            if d < nn_dists[ib]:
                nn_dists[ib] = d
            wall = d - (ra + rb)
            if wall < min_pair_wall_nm:
                min_pair_wall_nm = wall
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

    if min_pair_wall_nm < MIN_WALL_WIDTH_NM - 1.0e-6:
        return (
            False,
            f"Minimum dielectric wall w_min={min_pair_wall_nm:.2f} nm < 40.0 nm (FR-GATE-03).",
            {},
        )

    nn_sorted = sorted(nn_dists)
    mid = n_holes // 2
    a_eff_nm = nn_sorted[mid] if (n_holes % 2 == 1) else 0.5 * (nn_sorted[mid - 1] + nn_sorted[mid])

    ban_l3 = (
        ban_l3_core
        if ban_l3_core is not None
        else (os.environ.get("EAT_BAN_L3_CORE", "0").strip().lower() in ("1", "true", "yes"))
    )
    if ban_l3 and slab_shape == "infinite_slab" and _detect_linear_l3_core(holes, a_eff_nm):
        return (
            False,
            "Conventional linear 3-missing-hole L3 defect cavity is frozen as Baseline under rev4 (EAT_BAN_L3_CORE=1).",
            {},
        )

    min_wall_nm = min(min_pair_wall_nm, w_edge_min)
    w_margin = min_wall_nm - MIN_WALL_WIDTH_NM
    sigma_pair_wall = math.sqrt(2.0 * (DEFAULT_SIGMA_POS_NM ** 2) + 2.0 * (DEFAULT_SIGMA_POS_NM ** 2))
    yield_margin_3sigma = w_margin - 3.0 * sigma_pair_wall

    return True, "OK", {
        "t_nm": t_nm,
        "r0_nm": r0_nm,
        "aspect_ratio": aspect_ratio,
        "slab_shape": slab_shape,
        "n_holes": float(n_holes),
        "max_outer_r_nm": max_outer_r,
        "w_min_nm": min_wall_nm,
        "w_pair_min_nm": min_pair_wall_nm,
        "w_edge_min_nm": w_edge_min if math.isfinite(w_edge_min) else min_pair_wall_nm,
        "w_margin_nm": w_margin,
        "yield_margin_3sigma_nm": yield_margin_3sigma,
        "a_eff_nm": a_eff_nm,
    }
