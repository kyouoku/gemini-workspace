"""Real-space 5x5 Farjadpour Subpixel Anisotropic Permittivity Discretization (`FR-PHYS-01`, rev4).

rev4 Extensions:
- Finite-boundary SDF union (`disk` for MPL-WGM, `nanobeam` for DFM-1D) seamlessly merged into
  the 5x5 Farjadpour anisotropic subpixel tensor (`phi_total = min(phi_holes, phi_ext)`).
- Rectangular grid support `(ngx, ngy)` for high-aspect-ratio 1D nanobeams without wasted air cells.
- Optional deterministic subgrid shift `(shift_x_um, shift_y_um)` to eliminate pitch-grid aliasing.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Any

import numpy as np

from .slab3d import EPS_AIR, EPS_GAN, UM_SCALE, SlabModel

SUBPIXEL_OVERSAMPLE = 5


@dataclass
class GridMaterial:
    ngx: int
    ngy: int
    L_x_um: float
    L_y_um: float
    h_um: float
    origin_x_um: float
    origin_y_um: float
    eta_xx: np.ndarray  # (ngx-1, ngy) on x-edges
    eta_yy: np.ndarray  # (ngx, ngy-1) on y-edges
    f_air_cell: np.ndarray  # (ngx, ngy) physical air fraction
    eps_phys_cell: np.ndarray  # (ngx, ngy) cell physical eps
    phys_eta_xx: np.ndarray  # (ngx, ngy) for field recovery
    phys_eta_xy: np.ndarray  # (ngx, ngy)
    phys_eta_yy: np.ndarray  # (ngx, ngy)
    array_radius_um: float
    centroid_um: tuple[float, float]
    in_body_mask: np.ndarray
    outer_boundary: dict[str, Any] = field(default_factory=lambda: {"slab_shape": "infinite_slab"})

    # Backward-compatible aliases for square-grid callers
    @property
    def ng(self) -> int:
        return self.ngx

    @property
    def L_um(self) -> float:
        return self.L_x_um

    @property
    def domain_origin_um(self) -> float:
        return self.origin_x_um


def _hole_sdf_and_normal_block(
    holes_um: np.ndarray,
    radii_um: np.ndarray,
    x0_um: float,
    y0_um: float,
    step_um: float,
    n_pts_x: int,
    n_pts_y: int,
    outer_boundary: dict[str, Any] | None = None,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Local bounding-box signed distance & analytic unit normal on fine subgrid.

    Sign convention: `phi > 0` inside GaN dielectric, `phi < 0` inside air (holes or exterior).
    Normal `(nx, ny)` points along `+grad(phi)` (from air into GaN).
    """
    phi = np.full((n_pts_x, n_pts_y), 1.0e6, dtype=np.float32)
    nx = np.zeros((n_pts_x, n_pts_y), dtype=np.float32)
    ny = np.zeros((n_pts_x, n_pts_y), dtype=np.float32)

    inv_step = 1.0 / step_um
    base_pad = 4.0 * step_um

    for k in range(holes_um.shape[0]):
        cx = float(holes_um[k, 0])
        cy = float(holes_um[k, 1])
        r0 = float(radii_um[k])
        pad = r0 + base_pad

        ix_lo = max(0, int(math.floor((cx - pad - x0_um) * inv_step)))
        ix_hi = min(n_pts_x, int(math.ceil((cx + pad - x0_um) * inv_step)) + 1)
        iy_lo = max(0, int(math.floor((cy - pad - y0_um) * inv_step)))
        iy_hi = min(n_pts_y, int(math.ceil((cy + pad - y0_um) * inv_step)) + 1)
        if ix_lo >= ix_hi or iy_lo >= iy_hi:
            continue

        xs = x0_um + np.arange(ix_lo, ix_hi, dtype=np.float32) * step_um - np.float32(cx)
        ys = y0_um + np.arange(iy_lo, iy_hi, dtype=np.float32) * step_um - np.float32(cy)
        dx = xs[:, None]
        dy = ys[None, :]
        dist = np.hypot(dx, dy)
        sdf = dist - np.float32(r0)

        sub_phi = phi[ix_lo:ix_hi, iy_lo:iy_hi]
        better = sdf < sub_phi
        if np.any(better):
            safe_d = np.maximum(dist, np.float32(1.0e-8))
            sub_phi[better] = sdf[better]
            sub_nx = nx[ix_lo:ix_hi, iy_lo:iy_hi]
            sub_ny = ny[ix_lo:ix_hi, iy_lo:iy_hi]
            sub_nx[better] = (dx / safe_d)[better]
            sub_ny[better] = (dy / safe_d)[better]

    # Merge finite outer boundary (GaN body intersected with hole-complement => phi_total = min(phi_holes, phi_ext))
    ob = outer_boundary or {}
    shape = ob.get("slab_shape", "infinite_slab")
    if shape == "disk":
        r_disk_um = np.float32(float(ob["outer_radius_nm"]) / UM_SCALE)
        xs_all = x0_um + np.arange(n_pts_x, dtype=np.float32) * np.float32(step_um)
        ys_all = y0_um + np.arange(n_pts_y, dtype=np.float32) * np.float32(step_um)
        r_grid = np.hypot(xs_all[:, None], ys_all[None, :])
        phi_ext = r_disk_um - r_grid
        better = phi_ext < phi
        if np.any(better):
            safe_r = np.maximum(r_grid, np.float32(1.0e-8))
            phi[better] = phi_ext[better]
            nx[better] = (-xs_all[:, None] / safe_r)[better]
            ny[better] = (-ys_all[None, :] / safe_r)[better]
    elif shape == "nanobeam":
        half_l = np.float32(0.5 * float(ob["beam_length_nm"]) / UM_SCALE)
        half_w = np.float32(0.5 * float(ob["beam_width_nm"]) / UM_SCALE)
        xs_all = x0_um + np.arange(n_pts_x, dtype=np.float32) * np.float32(step_um)
        ys_all = y0_um + np.arange(n_pts_y, dtype=np.float32) * np.float32(step_um)
        ax = np.abs(xs_all)[:, None]
        ay = np.abs(ys_all)[None, :]
        qx = ax - half_l
        qy = ay - half_w
        ox = np.maximum(qx, np.float32(0.0))
        oy = np.maximum(qy, np.float32(0.0))
        d_out = np.hypot(ox, oy)
        d_in = np.minimum(np.maximum(qx, qy), np.float32(0.0))
        phi_ext = -(d_out + d_in)

        better = phi_ext < phi
        if np.any(better):
            phi[better] = phi_ext[better]
            sx = np.where(xs_all[:, None] >= 0.0, np.float32(1.0), np.float32(-1.0))
            sy = np.where(ys_all[None, :] >= 0.0, np.float32(1.0), np.float32(-1.0))
            is_corner = (qx > 0.0) & (qy > 0.0)
            safe_do = np.maximum(d_out, np.float32(1.0e-8))
            x_dom = qx >= qy
            ext_nx = np.where(is_corner, -sx * ox / safe_do, np.where(x_dom, -sx, np.float32(0.0)))
            ext_ny = np.where(is_corner, -sy * oy / safe_do, np.where(x_dom, np.float32(0.0), -sy))
            nx[better] = ext_nx[better]
            ny[better] = ext_ny[better]

    return phi, nx, ny


def _farjadpour_tensor(
    phi_blocks: np.ndarray,
    nx_blocks: np.ndarray,
    ny_blocks: np.ndarray,
    h_sub: float,
    eps_bg: float,
    eps_hole: float,
    eta_bg: float,
    eta_hole: float,
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Compute C1-smooth 5x5 Farjadpour anisotropic inverse-permittivity tensor."""
    ramp = np.clip(0.5 - phi_blocks / (0.65 * h_sub), 0.0, 1.0)
    f_air = np.mean(ramp, axis=(-2, -1)).astype(np.float64)

    w_n = np.exp(-((phi_blocks / max(h_sub, 1.0e-6)) ** 2))
    w_sum = np.sum(w_n, axis=(-2, -1))
    mx = np.sum(w_n * nx_blocks, axis=(-2, -1)) / np.maximum(w_sum, 1.0e-12)
    my = np.sum(w_n * ny_blocks, axis=(-2, -1)) / np.maximum(w_sum, 1.0e-12)
    mnorm = np.hypot(mx, my)
    has_iface = (f_air > 1.0e-5) & (f_air < 1.0 - 1.0e-5) & (mnorm > 1.0e-3)
    ux = np.where(has_iface, mx / np.maximum(mnorm, 1.0e-12), 0.0)
    uy = np.where(has_iface, my / np.maximum(mnorm, 1.0e-12), 0.0)

    eps_par = (1.0 - f_air) * eps_bg + f_air * eps_hole
    eta_par = 1.0 / eps_par
    eta_perp = (1.0 - f_air) * eta_bg + f_air * eta_hole

    d_eta = np.where(has_iface, eta_perp - eta_par, 0.0)
    eta_base = np.where(has_iface, eta_par, eta_perp)

    eta_xx = eta_base + d_eta * (ux * ux)
    eta_yy = eta_base + d_eta * (uy * uy)
    eta_xy = d_eta * (ux * uy)
    return eta_xx, eta_yy, eta_xy, f_air


def canonical_align_geometry(
    holes_xy_nm: np.ndarray,
    radii_nm: np.ndarray | float,
    outer_boundary: dict[str, Any] | None = None,
) -> tuple[np.ndarray, np.ndarray]:
    """Center, rotation-align, mirror-canonicalize, and lexicographically sort holes (`AC-02`).

    Handles `infinite_slab`, `disk`, and `nanobeam` outer boundaries while remaining 100%
    Euclidean-invariant and metadata-free.
    """
    xy = np.asarray(holes_xy_nm, dtype=np.float64).copy()
    if xy.ndim != 2 or xy.shape[0] == 0:
        raise ValueError("`holes_xy_nm` must be a non-empty (N, 2) array.")
    n_holes = xy.shape[0]
    if np.ndim(radii_nm) == 0:
        r_arr = np.full(n_holes, float(radii_nm), dtype=np.float64)
    else:
        r_arr = np.asarray(radii_nm, dtype=np.float64).copy()

    ob = outer_boundary or {"slab_shape": "infinite_slab"}
    shape = ob.get("slab_shape", "infinite_slab")

    if shape == "nanobeam":
        bx, by = ob.get("center_nm", (0.0, 0.0))
        ang = float(ob.get("angle_rad", 0.0))
        xy[:, 0] -= float(bx)
        xy[:, 1] -= float(by)
        c, s = math.cos(-ang), math.sin(-ang)
        xr = xy[:, 0] * c - xy[:, 1] * s
        yr = xy[:, 0] * s + xy[:, 1] * c
        xy = np.column_stack([xr, yr])
        # Canonicalize reflection chirality without rotating off the beam axis
        sx = float(np.mean(xy[:, 0] ** 3))
        sy = float(np.mean(xy[:, 1] ** 3))
        if abs(sx) > 1.0e-3 and sx < 0.0:
            xy[:, 0] = -xy[:, 0]
        if abs(sy) > 1.0e-3 and sy < 0.0:
            xy[:, 1] = -xy[:, 1]
        order = sorted(
            range(n_holes),
            key=lambda i: (round(float(xy[i, 0]), 3), round(float(xy[i, 1]), 3), round(float(r_arr[i]), 3)),
        )
        return xy[order], r_arr[order]

    # 1. Translation canonicalization
    if shape == "disk":
        bx, by = ob.get("center_nm", (0.0, 0.0))
        xy[:, 0] -= float(bx)
        xy[:, 1] -= float(by)
    else:
        xy -= np.mean(xy, axis=0, keepdims=True)

    # 2. Intrinsic lattice bond-order angle (6-fold / 4-fold / 2-fold)
    diff = xy[:, None, :] - xy[None, :, :]
    dist = np.hypot(diff[:, :, 0], diff[:, :, 1])
    dist_diag = dist.copy()
    np.fill_diagonal(dist_diag, 1.0e18)
    nn_dist = np.min(dist_diag, axis=1)
    a_eff = float(np.median(nn_dist)) if nn_dist.size else 100.0
    bond_mask = (dist > 1.0e-6) & (dist <= 1.35 * max(a_eff, 1.0))
    angles = np.arctan2(diff[:, :, 1], diff[:, :, 0])[bond_mask]
    psi6 = complex(np.mean(np.exp(6j * angles))) if angles.size else 0.0j
    psi4 = complex(np.mean(np.exp(4j * angles))) if angles.size else 0.0j
    z = xy[:, 0] + 1j * xy[:, 1]
    r2_sum = float(np.sum(np.abs(z) ** 2))
    psi2 = complex(np.sum(z * z) / max(r2_sum, 1.0e-12))

    if abs(psi6) >= abs(psi4) and abs(psi6) > 0.15:
        m = 6
        theta0 = -math.atan2(psi6.imag, psi6.real) / 6.0
    elif abs(psi4) > 0.15:
        m = 4
        theta0 = -math.atan2(psi4.imag, psi4.real) / 4.0
    else:
        m = 2
        theta0 = -0.5 * math.atan2(psi2.imag, psi2.real)

    # 3. Resolve discrete 2*pi/m ambiguity
    aniso_tol = 0.05 * max(a_eff * a_eff, 1.0)
    best_xy = None
    best_key = (-1.0, -1.0e30)
    for k in range(m):
        ang = theta0 + (2.0 * math.pi * k) / float(m)
        c, s = math.cos(ang), math.sin(ang)
        xr = xy[:, 0] * c - xy[:, 1] * s
        yr = xy[:, 0] * s + xy[:, 1] * c
        aniso = float(np.sum(xr * xr - yr * yr))
        cur_abs = abs(aniso)
        if best_xy is None or cur_abs > best_key[0] + aniso_tol or (
            abs(cur_abs - best_key[0]) <= aniso_tol and aniso > best_key[1] + aniso_tol
        ):
            best_key = (cur_abs, aniso)
            best_xy = np.column_stack([xr, yr])
    assert best_xy is not None
    xy = best_xy

    # 4. Canonicalize reflection chirality
    r = np.hypot(xy[:, 0], xy[:, 1])
    r3 = max(float(np.mean(r ** 3)), 1.0e-9)
    sy = float(np.mean(xy[:, 1] * (3.0 * xy[:, 0] ** 2 - xy[:, 1] ** 2))) / r3
    sx = float(np.mean(xy[:, 0] * (xy[:, 0] ** 2 - 3.0 * xy[:, 1] ** 2))) / r3
    sxy = float(np.mean(xy[:, 0] * xy[:, 1] * r)) / r3
    if abs(sy) > 1.0e-4:
        if sy < 0.0:
            xy[:, 1] = -xy[:, 1]
    elif abs(sxy) > 1.0e-4:
        if sxy < 0.0:
            xy[:, 1] = -xy[:, 1]
    if abs(sx) > 1.0e-4 and sx < 0.0:
        xy[:, 0] = -xy[:, 0]

    # 5. Lexicographic sort for permutation invariance
    order = sorted(
        range(n_holes),
        key=lambda i: (round(float(xy[i, 0]), 3), round(float(xy[i, 1]), 3), round(float(r_arr[i]), 3)),
    )
    return xy[order], r_arr[order]


def build_grid_material(
    holes_xy_nm: np.ndarray,
    radii_nm: np.ndarray | float,
    slab: SlabModel,
    ng: int,
    L_um: float,
    os_factor: int = SUBPIXEL_OVERSAMPLE,
    *,
    outer_boundary: dict[str, Any] | None = None,
    L_y_um: float | None = None,
    ngy: int | None = None,
    grid_shift_um: tuple[float, float] = (0.0, 0.0),
) -> GridMaterial:
    """Discretize arbitrary hole coordinates, radii, and optional finite outer boundary onto Yee tensor grid."""
    holes_um = np.asarray(holes_xy_nm, dtype=np.float64) / UM_SCALE
    if np.ndim(radii_nm) == 0:
        radii_um = np.full(holes_um.shape[0], float(radii_nm) / UM_SCALE, dtype=np.float64)
    else:
        radii_um = np.asarray(radii_nm, dtype=np.float64) / UM_SCALE

    ob = dict(outer_boundary or {"slab_shape": "infinite_slab"})
    shape = ob.get("slab_shape", "infinite_slab")

    ngx = int(ng)
    L_x_um = float(L_um)
    h_um = L_x_um / float(ngx)
    if ngy is None:
        if L_y_um is None:
            ngy_use = ngx
            L_y_use = L_x_um
        else:
            ngy_use = max(41, int(round(float(L_y_um) / h_um)))
            if ngy_use % 2 == 0:
                ngy_use += 1
            L_y_use = ngy_use * h_um
    else:
        ngy_use = int(ngy)
        L_y_use = float(L_y_um) if L_y_um is not None else (ngy_use * h_um)

    h_sub = h_um / float(os_factor)
    cx0 = 0.0 if shape in ("disk", "nanobeam") else (float(np.mean(holes_um[:, 0])) if holes_um.size else 0.0)
    cy0 = 0.0 if shape in ("disk", "nanobeam") else (float(np.mean(holes_um[:, 1])) if holes_um.size else 0.0)
    if shape == "disk":
        array_r = float(ob["outer_radius_nm"]) / UM_SCALE
    elif shape == "nanobeam":
        array_r = 0.5 * math.hypot(float(ob["beam_length_nm"]), float(ob["beam_width_nm"])) / UM_SCALE
    else:
        array_r = float(np.max(np.hypot(holes_um[:, 0] - cx0, holes_um[:, 1] - cy0) + radii_um)) if holes_um.size else 0.0

    sx_um, sy_um = float(grid_shift_um[0]), float(grid_shift_um[1])
    origin_x_um = -0.5 * L_x_um + sx_um
    origin_y_um = -0.5 * L_y_use + sy_um

    step_fine = h_um / float(2 * os_factor)
    x0_fine = origin_x_um + step_fine
    y0_fine = origin_y_um + step_fine
    n_fine_x = ngx * 2 * os_factor
    n_fine_y = ngy_use * 2 * os_factor

    phi, nx, ny = _hole_sdf_and_normal_block(
        holes_um, radii_um, x0_fine, y0_fine, step_fine, n_fine_x, n_fine_y, outer_boundary=ob
    )

    def _extract_5x5(arr: np.ndarray, start_x: int, count_x: int, start_y: int, count_y: int) -> np.ndarray:
        sub = arr[start_x : start_x + count_x * 10 : 2, start_y : start_y + count_y * 10 : 2]
        return sub.reshape(count_x, os_factor, count_y, os_factor).transpose(0, 2, 1, 3)

    x_phi = _extract_5x5(phi, 5, ngx - 1, 0, ngy_use)
    x_nx = _extract_5x5(nx, 5, ngx - 1, 0, ngy_use)
    x_ny = _extract_5x5(ny, 5, ngx - 1, 0, ngy_use)
    _, eta_x_edge, _, _ = _farjadpour_tensor(
        x_phi, x_nx, x_ny, h_sub, slab.eps_gan_eff, slab.eps_hole_eff, slab.eta_gan_eff, slab.eta_hole_eff
    )

    y_phi = _extract_5x5(phi, 0, ngx, 5, ngy_use - 1)
    y_nx = _extract_5x5(nx, 0, ngx, 5, ngy_use - 1)
    y_ny = _extract_5x5(ny, 0, ngx, 5, ngy_use - 1)
    eta_y_edge, _, _, _ = _farjadpour_tensor(
        y_phi, y_nx, y_ny, h_sub, slab.eps_gan_eff, slab.eps_hole_eff, slab.eta_gan_eff, slab.eta_hole_eff
    )

    cell_phi = _extract_5x5(phi, 0, ngx, 0, ngy_use)
    cell_nx = _extract_5x5(nx, 0, ngx, 0, ngy_use)
    cell_ny = _extract_5x5(ny, 0, ngx, 0, ngy_use)
    p_exx, p_eyy, p_exy, f_air_cell = _farjadpour_tensor(
        cell_phi, cell_nx, cell_ny, h_sub, EPS_GAN, EPS_AIR, 1.0 / EPS_GAN, 1.0 / EPS_AIR
    )
    eps_phys_cell = (1.0 - f_air_cell) * EPS_GAN + f_air_cell * EPS_AIR

    # Compute device body mask (for unbiased mode selection across 2D slabs, WGM disks, & 1D nanobeams)
    xc = origin_x_um + (np.arange(ngx) + 0.5) * h_um
    yc = origin_y_um + (np.arange(ngy_use) + 0.5) * h_um
    if shape == "disk":
        in_body_mask = np.hypot(xc[:, None], yc[None, :]) <= (array_r + 0.15)
    elif shape == "nanobeam":
        hl = 0.5 * float(ob["beam_length_nm"]) / UM_SCALE
        hw = 0.5 * float(ob["beam_width_nm"]) / UM_SCALE
        in_body_mask = (np.abs(xc)[:, None] <= hl + 0.15) & (np.abs(yc)[None, :] <= hw + 0.25)
    else:
        in_body_mask = np.hypot(xc[:, None] - cx0, yc[None, :] - cy0) <= (array_r + 0.15)

    return GridMaterial(
        ngx=ngx,
        ngy=ngy_use,
        L_x_um=L_x_um,
        L_y_um=L_y_use,
        h_um=h_um,
        origin_x_um=origin_x_um,
        origin_y_um=origin_y_um,
        eta_xx=eta_x_edge,
        eta_yy=eta_y_edge,
        f_air_cell=f_air_cell,
        eps_phys_cell=eps_phys_cell,
        phys_eta_xx=p_exx,
        phys_eta_xy=p_exy,
        phys_eta_yy=p_eyy,
        array_radius_um=array_r,
        centroid_um=(cx0, cy0),
        in_body_mask=in_body_mask,
        outer_boundary=ob,
    )
