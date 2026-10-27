
#!/usr/bin/env python3
"""
SPEC-01 (MPHC-DV-MBIC-2026-REV1) Phase 2:
Uniform-Hole (R0 = 95.0 nm) Moire + Dirac-Vortex Coordinate Generator.

Implements:
  - Stage 0: 10:11 zero-twist honeycomb Moire superposition + Kekule Dirac-vortex
             displacement field + outer 2-period mirror ring.
  - Stage 1: Proximity hole coalescence for d_ij < 140.0 nm.
  - Stage 2: Iterative pairwise repulsion enforcing d_ij >= 235.0 nm
             (minimum semiconductor bridge width d_min >= 45.0 nm).
  - Stage 3: Optional C2 symmetry perturbation (Delta_C2 = 4.5 nm) on the
             innermost 6-hole ring for vertical Gaussian beam shaping.
  - 2D reciprocal-space structure factor S(kx, ky) analysis and GDSII export.
"""

from pathlib import Path
import csv
import math
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle

# =============================================================================
# 1. Design & Physical Parameters (Units: [nm], [um], [rad])
# =============================================================================
R0_NM = 95.0                      # Uniform hole radius [nm] (diameter 190.0 nm)
D_MIN_BRIDGE_NM = 45.0            # Minimum semiconductor bridge width [nm]
D_MIN_CENTER_NM = 2.0 * R0_NM + D_MIN_BRIDGE_NM  # 235.0 [nm]
D_COALESCE_NM = 140.0             # Coalescence threshold center distance [nm]

A1_NM = 480.0                     # Layer 1 lattice constant [nm]
A2_NM = A1_NM * (10.0 / 11.0)     # Layer 2 lattice constant: 436.363636 [nm]
L_MOIRE_NM = 10.0 * A1_NM         # Moire superlattice period: 4800.0 [nm]
A_MIRROR_NM = 460.0               # Outer reflector lattice constant [nm]

D_CAV_NM = 4200.0                 # Effective cavity diameter: 4.20 [um]
R_CAV_NM = 0.5 * D_CAV_NM         # Effective cavity radius: 2100.0 [nm]
N_MIRROR_PERIODS = 2              # Number of outer mirror periods [-]
R_OUTER_NM = R_CAV_NM + N_MIRROR_PERIODS * A_MIRROR_NM  # 3020.0 [nm]

XI0_NM = 650.0                    # Dirac-vortex core radius [nm]
U_MAX_NM = 28.0                   # Maximum Kekule vortex modulation amplitude [nm]
WINDING_W = 1                     # Topological vortex winding number w = +1 [-]
PHI0_RAD = 0.0                    # Vortex initial phase [rad]

ENABLE_C2_PERTURBATION = True     # Toggle C2 perturbation on innermost 6 holes
DELTA_C2_NM = 4.5                 # C2 radial/dipolar shift amplitude [nm]

REPULSION_MARGIN_NM = 0.08        # Numerical safety margin above 235.0 nm [nm]
MAX_REPULSION_ITERS = 2500        # Max iterations for bridge-width relaxation
REPULSION_STEP_GAIN = 0.55        # Relaxation damping factor [-]

RESULTS_DIR = Path(__file__).resolve().parent / "results"


# =============================================================================
# 2. Coordinate Generation & Relaxation Functions
# =============================================================================
def dirac_vortex_displacement(x_nm: np.ndarray, y_nm: np.ndarray) -> np.ndarray:
    """Compute Kekule Dirac-vortex displacement vector delta_u(r, phi) [nm]."""
    r = np.hypot(x_nm, y_nm)
    phi = np.arctan2(y_nm, x_nm)
    amp = U_MAX_NM * np.tanh(r / XI0_NM)
    angle = WINDING_W * phi - PHI0_RAD
    u_r = amp * np.cos(angle)
    u_phi = amp * np.sin(angle)
    er_x, er_y = np.cos(phi), np.sin(phi)
    ephi_x, ephi_y = -np.sin(phi), np.cos(phi)
    du_x = u_r * er_x + u_phi * ephi_x
    du_y = u_r * er_y + u_phi * ephi_y
    return np.column_stack([du_x, du_y])


def generate_honeycomb_points(a_nm: float, r_min_nm: float, r_max_nm: float) -> np.ndarray:
    """Generate C6v honeycomb lattice points (sublattices A & B) within [r_min, r_max]."""
    n_lim = int(math.ceil(r_max_nm / a_nm)) + 3
    a1_vec = np.array([a_nm, 0.0])
    a2_vec = np.array([0.5 * a_nm, 0.5 * math.sqrt(3.0) * a_nm])
    # Sublattice offsets placing a C6v hexagonal center at the origin (0, 0)
    tau_a = (1.0 / 3.0) * a1_vec + (1.0 / 3.0) * a2_vec
    tau_b = (2.0 / 3.0) * a1_vec + (2.0 / 3.0) * a2_vec

    pts = []
    for i in range(-n_lim, n_lim + 1):
        for j in range(-n_lim, n_lim + 1):
            cell_origin = i * a1_vec + j * a2_vec
            for tau in (tau_a, tau_b):
                p = cell_origin + tau
                rad = math.hypot(float(p[0]), float(p[1]))
                if r_min_nm < rad <= r_max_nm:
                    pts.append(p)
    return np.array(pts, dtype=float)


def build_stage0_raw() -> tuple[np.ndarray, list[str]]:
    """Stage 0: Generate raw 2-layer Moire + Dirac-vortex core and outer mirror ring."""
    pts_l1_0 = generate_honeycomb_points(A1_NM, 0.0, R_CAV_NM)
    pts_l2_0 = generate_honeycomb_points(A2_NM, 0.0, R_CAV_NM)
    pts_mirror = generate_honeycomb_points(A_MIRROR_NM, R_CAV_NM, R_OUTER_NM)

    du_l1 = dirac_vortex_displacement(pts_l1_0[:, 0], pts_l1_0[:, 1])
    du_l2 = dirac_vortex_displacement(pts_l2_0[:, 0], pts_l2_0[:, 1])

    pts_l1 = pts_l1_0 + 0.5 * du_l1
    pts_l2 = pts_l2_0 - 0.5 * du_l2

    coords = np.vstack([pts_l1, pts_l2, pts_mirror])
    tags = (
        ["moire_core"] * len(pts_l1)
        + ["moire_core"] * len(pts_l2)
        + ["mirror_ring"] * len(pts_mirror)
    )
    return coords, tags


def pairwise_distances(coords: np.ndarray) -> np.ndarray:
    """Return full symmetric Euclidean distance matrix [nm] with Inf on diagonal."""
    diff = coords[:, None, :] - coords[None, :, :]
    dist = np.hypot(diff[:, :, 0], diff[:, :, 1])
    np.fill_diagonal(dist, np.inf)
    return dist


def coalesce_close_holes(
    coords: np.ndarray, tags: list[str], threshold_nm: float
) -> tuple[np.ndarray, list[str]]:
    """Stage 1: Iteratively merge hole pairs with d_ij < threshold_nm to midpoint."""
    pts = coords.copy()
    cur_tags = list(tags)
    while len(pts) > 1:
        dist = pairwise_distances(pts)
        flat_idx = int(np.argmin(dist))
        i, j = divmod(flat_idx, len(pts))
        if dist[i, j] >= threshold_nm:
            break
        if i > j:
            i, j = j, i
        midpoint = 0.5 * (pts[i] + pts[j])
        merged_tag = "moire_core" if ("moire_core" in (cur_tags[i], cur_tags[j])) else "mirror_ring"
        pts[i] = midpoint
        cur_tags[i] = merged_tag
        pts = np.delete(pts, j, axis=0)
        del cur_tags[j]
    return pts, cur_tags


def enforce_bridge_width(
    coords: np.ndarray,
    d_min_center_nm: float,
    pinned_indices: set[int] | None = None,
) -> np.ndarray:
    """Stage 2: Iterative pairwise repulsion until all d_ij >= d_min_center_nm."""
    pts = coords.copy()
    target_d = d_min_center_nm + REPULSION_MARGIN_NM
    pinned = pinned_indices or set()

    for _ in range(MAX_REPULSION_ITERS):
        diff = pts[:, None, :] - pts[None, :, :]
        dist = np.hypot(diff[:, :, 0], diff[:, :, 1])
        np.fill_diagonal(dist, np.inf)
        if float(np.min(dist)) >= d_min_center_nm:
            break

        mask = dist < target_d
        if not np.any(mask):
            break

        overlap = np.where(mask, target_d - dist, 0.0)
        safe_dist = np.where(mask, np.maximum(dist, 1e-9), 1.0)
        unit_vec = diff / safe_dist[:, :, None]
        shifts = REPULSION_STEP_GAIN * 0.5 * np.sum(overlap[:, :, None] * unit_vec, axis=1)
        for idx in pinned:
            shifts[idx] = 0.0
        pts += shifts

    return pts


def apply_c2_perturbation(
    coords: np.ndarray, tags: list[str]
) -> tuple[np.ndarray, list[str]]:
    """Stage 3: Apply C2 symmetry perturbation on innermost 6 holes and re-verify bridges."""
    pts = coords.copy()
    cur_tags = list(tags)
    radii = np.hypot(pts[:, 0], pts[:, 1])
    inner6_idx = np.argsort(radii)[:6]

    if ENABLE_C2_PERTURBATION:
        for idx in inner6_idx:
            phi = math.atan2(float(pts[idx, 1]), float(pts[idx, 0]))
            shift_r = DELTA_C2_NM * math.cos(2.0 * phi)
            pts[idx, 0] += shift_r * math.cos(phi)
            pts[idx, 1] += shift_r * math.sin(phi)
            cur_tags[idx] = "inner_ring_C2"
        # Re-enforce minimum bridge width while keeping the C2-perturbed inner ring pinned
        pts = enforce_bridge_width(pts, D_MIN_CENTER_NM, pinned_indices=set(map(int, inner6_idx)))

    return pts, cur_tags


# =============================================================================
# 3. Metrics, Structure Factor S(k), and Export Helpers
# =============================================================================
def compute_stage_metrics(
    stage_name: str, coords: np.ndarray, ref_coalesced: np.ndarray | None
) -> dict[str, float | int | str]:
    """Compute geometric summary statistics for a given generation stage."""
    dist = pairwise_distances(coords)
    nn_dists = np.min(dist, axis=1)
    min_center = float(np.min(nn_dists))
    min_bridge = min_center - 2.0 * R0_NM
    mean_nn = float(np.mean(nn_dists))
    # Count unique violating pairs (i < j) with d_ij < 235.0 nm
    upper_dist = dist[np.triu_indices(len(coords), k=1)]
    n_viol = int(np.sum(upper_dist < D_MIN_CENTER_NM - 1e-7))

    if ref_coalesced is not None and len(ref_coalesced) == len(coords):
        max_shift = float(np.max(np.hypot(coords[:, 0] - ref_coalesced[:, 0],
                                          coords[:, 1] - ref_coalesced[:, 1])))
    else:
        max_shift = 0.0

    radii = np.hypot(coords[:, 0], coords[:, 1])
    n_core = int(np.sum(radii <= R_CAV_NM))
    ff_core = float(n_core * (R0_NM ** 2) / (R_CAV_NM ** 2))

    return {
        "stage_name": stage_name,
        "total_holes": int(len(coords)),
        "min_center_dist_nm": round(min_center, 4),
        "min_bridge_width_nm": round(min_bridge, 4),
        "mean_nn_dist_nm": round(mean_nn, 4),
        "n_violations_under_235nm": n_viol,
        "max_shift_from_coalesced_nm": round(max_shift, 4),
        "filling_fraction_core": round(ff_core, 5),
    }


def compute_structure_factor_2d(
    coords: np.ndarray, k_max_um_inv: float = 20.0, n_grid: int = 181
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Compute normalized 2D structure factor S(kx, ky) = |sum_j exp(-i k.r_j)|^2 / N."""
    coords_um = coords * 1e-3
    k_axis = np.linspace(-k_max_um_inv, k_max_um_inv, n_grid)
    kx_grid, ky_grid = np.meshgrid(k_axis, k_axis)
    phase = kx_grid[:, :, None] * coords_um[None, None, :, 0] + ky_grid[:, :, None] * coords_um[None, None, :, 1]
    amp = np.sum(np.exp(-1j * phase), axis=2)
    s_k = (np.abs(amp) ** 2) / float(len(coords))
    return k_axis, k_axis, s_k


def export_gds_if_available(coords: np.ndarray, tags: list[str], gds_path: Path) -> bool:
    """Export GDSII layout if gdstk is installed; safely skip otherwise."""
    try:
        import gdstk  # type: ignore
    except ImportError:
        print("[INFO] gdstk not installed; skipping GDSII export (CSV/PNG completed).")
        return False

    lib = gdstk.Library(unit=1e-6, precision=1e-9)
    cell = lib.new_cell("MPHC_DV_MBIC_REV1")
    r_um = R0_NM * 1e-3
    for (x_nm, y_nm), tag in zip(coords, tags):
        layer_id = 1 if tag != "mirror_ring" else 2
        hole = gdstk.ellipse((x_nm * 1e-3, y_nm * 1e-3), r_um, tolerance=1e-3, layer=layer_id)
        cell.add(hole)
    cav_boundary = gdstk.ellipse((0.0, 0.0), R_CAV_NM * 1e-3, inner_radius=(R_CAV_NM - 15.0) * 1e-3,
                                 tolerance=1e-3, layer=10)
    cell.add(cav_boundary)
    lib.write_gds(str(gds_path))
    print(f"[INFO] GDSII layout written to {gds_path}")
    return True


# =============================================================================
# 4. Main Execution Pipeline
# =============================================================================
def main() -> None:
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)

    # Execute Stages 0 -> 3
    s0_coords, s0_tags = build_stage0_raw()
    s1_coords, s1_tags = coalesce_close_holes(s0_coords, s0_tags, D_COALESCE_NM)
    s2_coords = enforce_bridge_width(s1_coords, D_MIN_CENTER_NM)
    s3_coords, s3_tags = apply_c2_perturbation(s2_coords, s1_tags)

    # Sort final holes by radial distance from origin for clean indexing
    radii_final = np.hypot(s3_coords[:, 0], s3_coords[:, 1])
    sort_order = np.argsort(radii_final)
    s3_coords = s3_coords[sort_order]
    s3_tags = [s3_tags[i] for i in sort_order]
    s1_sorted_ref = s1_coords[sort_order]
    s2_sorted = s2_coords[sort_order]

    # Collect stage summary metrics
    summaries = [
        compute_stage_metrics("Stage0_Raw", s0_coords, None),
        compute_stage_metrics("Stage1_Coalesced", s1_sorted_ref, s1_sorted_ref),
        compute_stage_metrics("Stage2_Repelled", s2_sorted, s1_sorted_ref),
        compute_stage_metrics("Stage3_Final_C2", s3_coords, s1_sorted_ref),
    ]

    # Strict verification assertions on Stage 2 and Stage 3
    for st in summaries[2:]:
        assert int(st["n_violations_under_235nm"]) == 0, f"Bridge violation in {st['stage_name']}"
        assert float(st["min_center_dist_nm"]) >= D_MIN_CENTER_NM - 1e-6
        assert float(st["min_bridge_width_nm"]) >= D_MIN_BRIDGE_NM - 1e-6

    # Write results/summary.csv
    summary_path = RESULTS_DIR / "summary.csv"
    with summary_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(summaries[0].keys()))
        writer.writeheader()
        writer.writerows(summaries)

    # Write results/hole_coordinates.csv
    final_dist = pairwise_distances(s3_coords)
    final_nn = np.min(final_dist, axis=1)
    final_bridges = final_nn - 2.0 * R0_NM
    coords_path = RESULTS_DIR / "hole_coordinates.csv"
    with coords_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow([
            "hole_id", "x_nm", "y_nm", "r_nm", "radial_dist_nm",
            "region_tag", "nearest_neighbor_dist_nm", "min_bridge_width_nm"
        ])
        for hid, ((x, y), tag, nn_d, br_w) in enumerate(
            zip(s3_coords, s3_tags, final_nn, final_bridges)
        ):
            writer.writerow([
                hid, f"{x:.4f}", f"{y:.4f}", f"{R0_NM:.2f}",
                f"{math.hypot(x, y):.4f}", tag, f"{nn_d:.4f}", f"{br_w:.4f}"
            ])

    # Compute 2D structure factor on core holes
    core_mask = np.hypot(s3_coords[:, 0], s3_coords[:, 1]) <= R_CAV_NM
    kx_ax, ky_ax, s_k = compute_structure_factor_2d(s3_coords[core_mask])

    # Export optional GDSII preview
    export_gds_if_available(s3_coords, s3_tags, RESULTS_DIR / "layout_preview.gds")

    # Generate 4-panel verification figure
    fig, axes = plt.subplots(2, 2, figsize=(13, 11.5))

    # Panel 1: Full layout & bridge width colormap
    ax1 = axes[0, 0]
    sc1 = ax1.scatter(
        s3_coords[:, 0] * 1e-3, s3_coords[:, 1] * 1e-3,
        c=final_bridges, cmap="viridis", s=22, vmin=45.0, vmax=110.0, edgecolors="k", linewidths=0.3
    )
    cav_circle = Circle((0.0, 0.0), R_CAV_NM * 1e-3, fill=False, ls="--", ec="crimson", lw=1.4,
                        label=f"Cavity D={D_CAV_NM*1e-3:.2f} um")
    ax1.add_patch(cav_circle)
    plt.colorbar(sc1, ax=ax1, label="Min Bridge Width d_bridge [nm]")
    ax1.set_aspect("equal")
    ax1.set_xlabel("x [um]")
    ax1.set_ylabel("y [um]")
    ax1.set_title(f"(a) Full Layout (N={len(s3_coords)} holes, R0={R0_NM:.0f} nm)")
    ax1.legend(loc="upper right", fontsize=8)
    ax1.grid(True, alpha=0.25)

    # Panel 2: Core zoom (+/- 1.2 um) + Dirac vortex vector field
    ax2 = axes[0, 1]
    for (x, y), tag in zip(s3_coords, s3_tags):
        if abs(x) <= 1350.0 and abs(y) <= 1350.0:
            fc = "#ff6b6b" if tag == "inner_ring_C2" else "#4dabf7"
            ax2.add_patch(Circle((x * 1e-3, y * 1e-3), R0_NM * 1e-3, facecolor=fc,
                                 edgecolor="k", lw=0.6, alpha=0.75))
    gx, gy = np.meshgrid(np.linspace(-1100.0, 1100.0, 11), np.linspace(-1100.0, 1100.0, 11))
    du_grid = dirac_vortex_displacement(gx.ravel(), gy.ravel())
    ax2.quiver(gx.ravel() * 1e-3, gy.ravel() * 1e-3, du_grid[:, 0], du_grid[:, 1],
               color="darkgreen", alpha=0.75, scale=350.0, width=0.004, label="Dirac vortex du")
    ax2.set_xlim(-1.2, 1.2)
    ax2.set_ylim(-1.2, 1.2)
    ax2.set_aspect("equal")
    ax2.set_xlabel("x [um]")
    ax2.set_ylabel("y [um]")
    ax2.set_title("(b) Core Zoom (+/-1.2 um), Real Hole Size & Vortex Field")
    ax2.grid(True, alpha=0.25)

    # Panel 3: Nearest-neighbor bridge width histogram (Stage 1 vs Stage 3)
    ax3 = axes[1, 0]
    s1_bridges = np.min(pairwise_distances(s1_sorted_ref), axis=1) - 2.0 * R0_NM
    bins = np.linspace(-50.0, 120.0, 45)
    ax3.hist(s1_bridges, bins=bins, alpha=0.55, color="tab:orange", label="Stage 1 (Coalesced)")
    ax3.hist(final_bridges, bins=bins, alpha=0.75, color="tab:blue", label="Stage 3 (Final Relaxed)")
    ax3.axvline(D_MIN_BRIDGE_NM, color="crimson", ls="--", lw=2.0,
                label=f"Min Bridge Limit ({D_MIN_BRIDGE_NM:.0f} nm)")
    ax3.set_xlabel("Nearest-Neighbor Bridge Width d_ij - 2*R0 [nm]")
    ax3.set_ylabel("Hole Count")
    ax3.set_title(f"(c) Bridge Width Distribution (Min Final = { np.min(final_bridges):.2f} nm)")
    ax3.legend(loc="upper left", fontsize=8)
    ax3.grid(True, alpha=0.25)

    # Panel 4: 2D Reciprocal Space Structure Factor S(kx, ky)
    ax4 = axes[1, 1]
    im4 = ax4.imshow(
        np.log10(s_k + 1e-3), extent=[kx_ax[0], kx_ax[-1], ky_ax[0], ky_ax[-1]],
        origin="lower", cmap="magma", aspect="equal"
    )
    plt.colorbar(im4, ax=ax4, label="log10 S(kx, ky)")
    a_avg_um = 0.5 * (A1_NM + A2_NM) * 1e-3
    g_bragg = 4.0 * math.pi / (math.sqrt(3.0) * a_avg_um)
    k_dirac = 4.0 * math.pi / (3.0 * a_avg_um)
    ax4.add_patch(Circle((0.0, 0.0), g_bragg, fill=False, ec="cyan", ls="--", lw=1.2,
                         label=f"|G0|={g_bragg:.1f} um^-1"))
    ax4.add_patch(Circle((0.0, 0.0), k_dirac, fill=False, ec="lime", ls=":", lw=1.3,
                         label=f"|K|={k_dirac:.1f} um^-1"))
    ax4.set_xlabel("kx [um^-1]")
    ax4.set_ylabel("ky [um^-1]")
    ax4.set_title("(d) 2D Structure Factor S(kx, ky) of Moire Core")
    ax4.legend(loc="upper right", fontsize=8)

    fig.tight_layout()
    fig_path = RESULTS_DIR / "geometry_and_bridge_verification.png"
    fig.savefig(fig_path, dpi=180, bbox_inches="tight")
    plt.close(fig)

    print(f"[OK] Summary saved to: {summary_path}")
    print(f"[OK] Coordinates saved to: {coords_path}")
    print(f"[OK] Verification plot saved to: {fig_path}")
    for row in summaries:
        print("  ", row)


if __name__ == "__main__":
    main()

