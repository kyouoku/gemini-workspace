## Hard Requirements (MUST be in every agent's prompt)

1. **Task & Scientific Goal (Research Policy rev4)**:
   Discover and optimize **non-L3, high-tolerance GaN short-wavelength ($\lambda_0 = 440\text{ nm}$, $n_{\text{GaN}} = 2.40$) uniform-hole-diameter photonic micro-oscillators** in `eat/candidate/cavity_design.py` that decisively beat frozen conventional GaN baselines (standard/optimized L3 defect PhC & rough microdisk) in worst-case robust quality factor $Q_{\text{worst}} = \min(Q_{\text{robust},\sigma=3\text{nm}}, Q_{\text{sys,min}})$ while satisfying all fabrication and physical gates under `eat/eval.py` (Evaluator v4.2).

2. **Mandatory Initial Reading**:
   Before proposing or editing any code, read:
   - `eat/task.md`
   - `eat/knowledge/SYNTHESIS.md` and `eat/knowledge/LEARNINGS.md`
   - `research_policy.md` (§2.2 rev4 target tables & §5.4 4-track strategy) and `outputs/20261027-12-gan-novel-structures-and-goal-audit/geometry_formulation_catalog.md`

3. **Strict Fabrication & Process-Integrity Gates (`SCORE: 0` on ANY violation — NEVER relaxed)**:
   - **Strict Uniform Circular Holes (Zero Microloading)**: Every hole must be circular with a single uniform radius $r_0$ ($|r_i - r_0| \le 0.05\text{ nm}$) and minimum diameter $2r_0 \ge 60.0\text{ nm}$ ($r_0 \ge 30.0\text{ nm}$). No bowties, slots, or multi-radius holes.
   - **Minimum Dielectric Wall Width (Hole-Hole & Hole-Boundary)**:
     - Pairwise hole wall: $w_{ij} = \|\mathbf{r}_i - \mathbf{r}_j\| - 2r_0 \ge 40.0\text{ nm}$.
     - Finite-boundary clearance (for `disk` / `nanobeam`): distance from every hole rim to the outer GaN etched boundary $w_{\text{edge}, i} \ge 40.0\text{ nm}$.
   - **Etch Aspect-Ratio Cap (rev4 Process Firewall)**: $t / (2r_0) \le 2.80$ to prevent high-aspect-ratio GaN ICP-RIE sidewall tapering and roughness degradation.
   - **Slab Thickness & Footprint by Geometry Schema (`outer_boundary`)**:
     - Slab thickness: $t \in [140.0, 180.0]\text{ nm}$ (Regime A: air-bridge / `Sac_t`), or $t \in [140.0, 200.0]\text{ nm}$ (Regime B: $\text{SiO}_2$/sapphire, still subject to $t / (2r_0) \le 2.80$).
     - `slab_shape == "infinite_slab"` (default, Track 1/4) or `"disk"` (Track 3): outer radius $\le 2500.0\text{ nm}$ ($D_{\text{device}} \le 5.0\ \mu\text{m}$), $40 \le N_{\text{holes}} \le 900$.
     - `slab_shape == "nanobeam"` (Track 2, e.g. `DFM-1D`): beam length $L_x \le 10000.0\text{ nm}$, beam width $W_y \le 1200.0\text{ nm}$, $20 \le N_{\text{holes}} \le 300$.
   - **Baseline L3 Freeze (Anti-Drift Rule)**:
     Conventional linear 3-missing-hole L3 defect cavities are **frozen as reference baselines** (`eat/archive/baseline_l3_iter22.py`) and MUST NOT be promoted as novel Track 1–4 proposals (enforced when `EAT_BAN_L3_CORE=1`).

4. **Physical & Tolerance Target Regime (Random + Systematic Minimax)**:
   - Wavelength: $\lambda_0 \in [435.0, 445.0]\text{ nm}$ (target $440.0\text{ nm}$).
   - Mode volume: $V_m \in [1.5, 5.0]\,(\lambda_0/n_{\text{GaN}})^3$ with disorder & systematic stability $|\Delta V_m / V_m| \le 0.20$ and $\Delta r_{\text{cm}} / a \le 0.50$.
   - Single-mode operation: $Q_0 / Q_1 \ge 5.0$ and $\Delta\lambda \ge 3.0\text{ nm}$ **both nominally and across all systematic corners** ($\Delta r_{\text{global}} = \pm 3.0\text{ nm}$, $\Delta t = \pm 5.0\text{ nm}$).
   - Confinement & Sidewall Shielding: $\Gamma_{\text{GaN}} \ge 0.75$ (recommended $\ge 0.80$) while minimizing etched sidewall field participation $S_{\text{wall}}$.
   - Primary Optimization Objective: Maximize worst-case robust quality factor $Q_{\text{worst}} = \min(Q_{\text{robust,P20}}, Q_{\text{sys,min}})$ (no retention-ratio penalty against high $Q_{\text{ideal}}$).

5. **Editable vs Protected Files & Scientific Honesty (Black-Box Rule)**:
   - **MAY EDIT**: `eat/candidate/` (primary target: `eat/candidate/cavity_design.py` and helpers inside `eat/candidate/`), per-role scratch folders `eat/candidates/<your_role>/`, and knowledge files (`eat/knowledge/LEARNINGS.md`, `eat/knowledge/SYNTHESIS.md`, `eat/knowledge/HYPOTHESES.jsonl`, `eat/knowledge/raw/`).
   - **STRICTLY READ-ONLY (NEVER EDIT OR REVERSE-ENGINEER)**: `eat/eval.py`, `eat/eval.ps1`, `eat/eval.sh`, `eat/probe_eval.py`, `eat/prefilter.py`, `eat/evaluators/**`, `eat/task.md`, `eat/log/BUDGET.md`, `eat/log/state.json`, `eat/log/EVAL_EPOCHS.json`, `eat/log/QUOTA.json`, `TODO.md`, `WORKFLOW.md`, `TASK_MANAGEMENT.md`, `research_policy.md`, `simulation/*`, `tasks/*`, and `human_tasks/*`.
   - `build_cavity()` in `eat/candidate/cavity_design.py` must deterministically output:
     - `slab_thickness_nm: float`
     - `hole_radius_nm: float`
     - `holes_nm: list[(x_nm, y_nm)]`
     - `outer_boundary: dict` (optional; defaults to `{"slab_shape": "infinite_slab"}`; for Track 3: `{"slab_shape": "disk", "outer_radius_nm": float}`; for Track 2: `{"slab_shape": "nanobeam", "beam_length_nm": float, "beam_width_nm": float}`)
     - `track: str` (optional metadata tag: `"track1_2d_topo"` | `"track2_1d_ladder"` | `"track3_wgm_disk"` | `"track4_aperiodic_sub"`)
   - **Never read, grep, or reverse-engineer `eat/eval.py` or `eat/evaluators/**`**. Query candidate scores strictly as a black box via `eat_ctl.py probe --candidate <path>` (or `eat_ctl.py eval`), and query numerical coordinate gradients via `eat_ctl.py grad-probe --candidate <path>` when available.
   - Never inspect or overfit to internal Monte Carlo random seeds; designs must be genuinely robust to arbitrary Gaussian perturbations ($\sigma = 3.0\text{ nm}$ and $5.0\text{ nm}$) and systematic process biases.

6. **Multi-Fidelity Grounding & Git Safety**:
   - Every 3–5 iterations, export top track champions for 3D FDTD grounding (Google Colab GPU JAX 3D FDTD batch / HP Z840 PyMeep) before launching the next EAT epoch.
   - Never run `git push`, `git reset --hard`, or modify files outside `eat/`.

## Shared Environment & Knowledge Protocol

- **Official Evaluation & Black-Box Probing**:
  Run `& "..\eat-antigravity\scripts\run_py.cmd" scripts/eat_ctl.py --repo "." probe --candidate eat/candidates/<your_role>/best_ansatz.py` to screen a scratch candidate without overwriting `eat/candidate/cavity_design.py` (or `eat_ctl.py --repo "." eval` for full systematic-corner + hybrid MC evaluation of the promoted candidate).
- **Track Speciation & Parallel Coordination**:
  When multiple worker agents run in parallel on `Workspace: inherit`, assign each role an explicit track (`Track 1`–`Track 4`) and scratch directory `eat/candidates/<your_role>/`. Do NOT overwrite `eat/candidate/cavity_design.py` concurrently. Protect emerging non-L3 tracks for at least 3 iterations inside `eat/candidates/` / archive niches before cross-track tournament selection.
- **Three-Tier Knowledge Logging**:
  Write your full structured report (`## Hypothesis`, `## Experiments`, `## Results`, `## Falsified Assumptions`, `## Next Steps`) to `eat/knowledge/raw/iter_<N>_<your_role>.md` and append one JSON line per tested claim to `eat/knowledge/HYPOTHESES.jsonl`. Curated summaries in `eat/knowledge/LEARNINGS.md` (<= 40 KB) and `SYNTHESIS.md` (<= 30 KB) are maintained by the designated `Knowledge_Integrator` / `Lander` role.
