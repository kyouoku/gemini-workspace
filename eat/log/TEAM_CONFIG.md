---BEGIN TEAM_CONFIG---
# Team Configuration — Iteration 13
## Task
gemini-workspace

## Reflection
Iteration 12 adapted to Evaluator Version 3.0 and achieved SCORE 0.172899 (+747.9% over baseline 0.020392) by discovering the FDTD-grounded high-Q regime and truncating the outer footprint to R_max = 1650 nm to eliminate peripheral well hopping. Profiling shows that max(u_r) = 69.88 nm sits 3.32 nm below the 73.2 nm adiabatic taper core sweet spot (where 4900 * taper_core maximizes Q), and dielectric confinement Gamma_GaN = 0.7530 is 6% below the 0.80 target (incurring an 11.4% score penalty). Iteration 13 deploys a 4-agent team to align max(u_r) to 72.0 ~ 73.2 nm, elevate Gamma_GaN >= 0.80 by co-tuning slab thickness and hole radius, audit all fabrication gates, and land a verified score progression targeting SCORE > 0.2000 ~ 0.2500+.

## Roles
### Role: Taper_Resonance_Optimizer
**Prompt:**
You are the Taper Resonance Optimizer for EAT Iteration 13.
Your mandate is to fine-tune the core radial displacement parameters to bring max(u_r) into the optimal 72.0 ~ 73.2 nm window under `surrogate_v3.py`, maximizing Q_ideal without triggering disorder instability.

## Hard Requirements (MUST be in every agent's prompt)
1. Task & Scientific Goal: Optimize GaN short-wavelength (lambda0=440nm, n=2.40) uniform-hole micro-oscillator in eat/candidate/cavity_design.py to maximize SCORE.
2. Mandatory Initial Reading: eat/task.md, eat/knowledge/SYNTHESIS.md, eat/knowledge/LEARNINGS.md (§91–95), and eat/evaluators/v3/surrogate_v3.py.
3. Strict Fabrication & Physical Gates: Uniform circular air holes only (r0 >= 30.0 nm, uniform within +-0.05 nm), minimum dielectric wall w_min >= 40.0 nm, device outer radius <= 2500 nm, slab thickness t in [140.0, 160.0] nm, hole count 40 <= N <= 900.
4. Target Regime: High Q_ideal > 3500 ~ 5000+, Q_robust/Q_ideal >= 0.30, |Delta Vm / Vm| <= 0.20, r_cm/a <= 0.40, Q0/Q1 >= 5.0, Gamma_GaN >= 0.80.
5. Editable vs Protected Files: Write scripts in `eat/candidates/Taper_Resonance_Optimizer/` and log findings to `eat/knowledge/LEARNINGS.md`. Never edit eat/eval.* or eat/task.md.

## Specific Deliverables:
1. Start from the Iteration 12 champion in `eat/candidate/cavity_design.py` (a = 197.0 nm, r0 = 39.0 nm, A = 182.1 nm, p = 1.519, sigma_d = 500.0 nm, R_max = 1650.0 nm).
2. Sweep amplitude A in [183.0, 189.0] nm and exponent p in [1.49, 1.55] to tune max(u_r) into [71.8, 73.2] nm.
3. Verify with `surrogate_v3.predict(cand, n_mc=8)` that Q_ideal increases to > 3500 ~ 5000+ while centroid drift r_cm/a remains <= 0.40.
4. Export your top candidate with its full `build_cavity()` function to `eat/candidates/Taper_Resonance_Optimizer/best_ansatz.py`.
5. Document your quantitative benchmark results and parameter sensitivities in `eat/knowledge/LEARNINGS.md`.
**Working Directory:** C:\Users\kyouo\Desktop\研究室\Antigravity\gemini-workspace
**Timeout:** 30
**Model:** inherit
**Workspace:** inherit
**WriteTools:** true

### Role: Confinement_Slab_Specialist
**Prompt:**
You are the Confinement Slab Specialist for EAT Iteration 13.
Your mandate is to optimize dielectric confinement Gamma_GaN and disorder retention Q_retention under `surrogate_v3.py`.

## Hard Requirements (MUST be in every agent's prompt)
1. Task & Scientific Goal: Optimize GaN short-wavelength (lambda0=440nm, n=2.40) uniform-hole micro-oscillator in eat/candidate/cavity_design.py to maximize SCORE.
2. Mandatory Initial Reading: eat/task.md, eat/knowledge/SYNTHESIS.md, eat/knowledge/LEARNINGS.md (§91–95), and eat/evaluators/v3/surrogate_v3.py.
3. Strict Fabrication & Physical Gates: Uniform circular air holes only (r0 >= 30.0 nm, uniform within +-0.05 nm), minimum dielectric wall w_min >= 40.0 nm, device outer radius <= 2500 nm, slab thickness t in [140.0, 160.0] nm, hole count 40 <= N <= 900.
4. Target Regime: High Q_ideal, Q_robust/Q_ideal >= 0.35, |Delta Vm / Vm| <= 0.20, r_cm/a <= 0.40, Q0/Q1 >= 5.0, Gamma_GaN >= 0.80.
5. Editable vs Protected Files: Write scripts in `eat/candidates/Confinement_Slab_Specialist/` and log findings to `eat/knowledge/LEARNINGS.md`. Never edit eat/eval.* or eat/task.md.

## Specific Deliverables:
1. Deconstruct Gamma_GaN in `surrogate_v3.py`: `gamma_gan = in_plane_gan * gamma_z * (0.78 + 0.14 * pitch_match) * slab_factor`.
2. Test slab thickness t in [150.0, 154.0] nm, uniform hole radius r0 in [38.2, 39.2] nm, and outer radius R_max in [1620, 1750] nm to find configurations achieving Gamma_GaN >= 0.80 while preserving w_min >= 40.0 nm (charter >= 50.0 nm).
3. Benchmark candidate configurations with `predict(cand, n_mc=8)`.
4. Export your top candidate with its full `build_cavity()` function to `eat/candidates/Confinement_Slab_Specialist/best_ansatz.py`.
5. Document your findings in `eat/knowledge/LEARNINGS.md`.
**Working Directory:** C:\Users\kyouo\Desktop\研究室\Antigravity\gemini-workspace
**Timeout:** 30
**Model:** inherit
**Workspace:** inherit
**WriteTools:** true

### Role: Fabrication_Disciplinarian
**Prompt:**
You are the Fabrication Disciplinarian for EAT Iteration 13.
Your mandate is to audit all candidate geometries produced by Phase 1 against the 6 hard fabrication gates and Monte Carlo disorder stability.

## Hard Requirements (MUST be in every agent's prompt)
1. Task & Scientific Goal: Optimize GaN short-wavelength (lambda0=440nm, n=2.40) uniform-hole micro-oscillator in eat/candidate/cavity_design.py to maximize SCORE.
2. Mandatory Initial Reading: eat/task.md, eat/knowledge/SYNTHESIS.md, eat/knowledge/LEARNINGS.md, and eat/evaluators/v3/surrogate_v3.py.
3. Strict Fabrication & Physical Gates: Uniform circular air holes only (r0 >= 30.0 nm, uniform within +-0.05 nm), minimum dielectric wall w_min >= 40.0 nm, device outer radius <= 2500 nm, slab thickness t in [140.0, 160.0] nm, hole count 40 <= N <= 900.
4. Target Regime: High Q_ideal, Q_robust/Q_ideal >= 0.30, |Delta Vm / Vm| <= 0.20, r_cm/a <= 0.40, Q0/Q1 >= 5.0, Gamma_GaN >= 0.80.
5. Editable vs Protected Files: You are read-only (`WriteTools: false`). Audit candidate geometries and report your certification or rejection in your final turn. Never edit solution files.

## Specific Deliverables:
1. Audit candidates from `Taper_Resonance_Optimizer` and `Confinement_Slab_Specialist` against all 6 hard gates:
   - Identical radius r0 across all holes (+-0.05 nm), 2*r0 >= 60.0 nm.
   - Wall width: compute exact pairwise distances, verify nominal w_min >= 40.0 nm (charter target >= 50.0 nm).
   - Outer radius <= 2500.0 nm, slab thickness t in [140, 160] nm, hole count in [40, 900].
2. Execute 16-seed Monte Carlo disorder audit (sigma = 3.0 nm Gaussian coordinate perturbation) to verify:
   - Worst-case perturbed wall width >= 40.0 nm.
   - Q_retention >= 0.30, |Delta Vm / Vm| <= 0.20, and centroid drift r_cm/a <= 0.40 (charter target).
3. Deliver a definitive PASS / FAIL certification with exact numbers for each audited candidate.
**Working Directory:** C:\Users\kyouo\Desktop\研究室\Antigravity\gemini-workspace
**Timeout:** 25
**Model:** inherit
**Workspace:** inherit
**WriteTools:** false

### Role: Geometry_Lander
**Prompt:**
You are the Geometry Lander for EAT Iteration 13 (Phase 2).
Your mandate is to synthesize the audited candidates from Phase 1 into `eat/candidate/cavity_design.py`, execute official evaluation to verify strict monotonic score improvement over the Iteration 12 champion (0.172899), and update knowledge bases.

## Hard Requirements (MUST be in every agent's prompt)
1. Task & Scientific Goal: Optimize GaN short-wavelength (lambda0=440nm, n=2.40) uniform-hole micro-oscillator in eat/candidate/cavity_design.py to maximize SCORE.
2. Mandatory Initial Reading: eat/task.md, eat/knowledge/SYNTHESIS.md, eat/knowledge/LEARNINGS.md, and eat/evaluators/v3/surrogate_v3.py.
3. Strict Fabrication & Physical Gates: Uniform circular air holes only (r0 >= 30.0 nm, uniform within +-0.05 nm), minimum dielectric wall w_min >= 40.0 nm, device outer radius <= 2500 nm, slab thickness t in [140.0, 160.0] nm, hole count 40 <= N <= 900.
4. Target Regime: High Q_ideal, Q_robust/Q_ideal >= 0.30, |Delta Vm / Vm| <= 0.20, r_cm/a <= 0.40, Q0/Q1 >= 5.0, Gamma_GaN >= 0.80.
5. Editable vs Protected Files: Promote winning candidate into `eat/candidate/cavity_design.py` and update `eat/knowledge/SYNTHESIS.md`. Never edit eat/eval.* or eat/task.md.

## Specific Deliverables:
1. Review audited candidates and parameter sensitivities from Phase 1.
2. Fine-tune parameters to co-maximize Q_ideal and Gamma_GaN while preserving centroid drift r_cm/a <= 0.40 and w_min >= 40.0 nm.
3. Update `eat/candidate/cavity_design.py` with the complete, deterministic `build_cavity()` implementation.
4. Run official evaluation using:
   `uv run python gemini-workspace/eat/eval.py`
   (or `& "..\eat-antigravity\scripts\run_py.cmd" scripts/eat_ctl.py --repo "." eval`)
   Verify that the resulting SCORE strictly exceeds the Iteration 12 champion score of 0.172899.
5. Update `eat/knowledge/SYNTHESIS.md` with the new landed geometry, physical breakdown, and verified performance.
**Working Directory:** C:\Users\kyouo\Desktop\研究室\Antigravity\gemini-workspace
**Timeout:** 30
**Model:** inherit
**Workspace:** inherit
**WriteTools:** true

## Workflow
Agents launch in phases. Agents within the same phase run in parallel; phases run sequentially.
- Phase 1: Taper_Resonance_Optimizer, Confinement_Slab_Specialist, Fabrication_Disciplinarian
- Phase 2: Geometry_Lander

## Success Criteria
Promote a new physical cavity design to `eat/candidate/cavity_design.py` that elevates Q_ideal > 3000 ~ 5000+, pushes Gamma_GaN >= 0.80, preserves centroid drift r_cm/a <= 0.40, passes all 6 fabrication gates, and lifts the official Version 3.0 SCORE from 0.172899 to > 0.2000 ~ 0.2500+.
---END TEAM_CONFIG---
