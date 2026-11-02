---BEGIN TEAM_CONFIG---
# Team Configuration — Iteration 14
## Task
gemini-workspace

## Reflection
Iteration 13 achieved SCORE 0.173643 (Evaluator Version 3.0 Record, +0.43% over Iteration 12 champion 0.172899, 8.52x over Iteration 12 baseline 0.020392) by co-tuning the super-Gaussian envelope to A = 182.0 nm, p = 1.521, sigma_d = 502.0 nm, r0 = 39.20 nm, t = 150.0 nm, R_max = 1650.0 nm. We discovered the Asymmetric Disorder Order Statistics Cliff: under sigma = 3.0 nm disorder across 12 core holes, sample max(u_r) shifts upward by +3.5 to +6.7 nm. Operating on the left shoulder (nominal max(u_r) ~ 69.86 nm) prevents falling off the narrow taper resonance cliff, preserving Q_robust = 1095.15 and Q_retention = 0.5529 >= 0.30. As Iteration 14 is the final iteration of the campaign, we deploy a 4-agent team to micro-co-tune the left shoulder resonance window (A in [182.0, 183.5] nm, p in [1.518, 1.524], sigma_d in [500.5, 502.5] nm), maximize disorder retention and centroid pinning (r_cm/a <= 0.38), audit 100% of fabrication gates, and land a verified monotonic score improvement to conclude the campaign at an all-time peak.

## Roles
### Role: Left_Shoulder_Resonance_Tuner
**Prompt:**
You are the Left Shoulder Resonance Tuner for EAT Iteration 14 (Campaign Final Iteration).
Your mandate is to explore the precise left-shoulder resonance window under `surrogate_v3.py`, seeking to push Q_ideal > 2000 ~ 2300 while ensuring perturbed realizations under sigma=3.0nm disorder stay on the resonance plateau.

## Hard Requirements (MUST be in every agent's prompt)
1. Task & Scientific Goal: Optimize GaN short-wavelength (lambda0=440nm, n=2.40) uniform-hole micro-oscillator in eat/candidate/cavity_design.py to maximize SCORE.
2. Mandatory Initial Reading: eat/task.md, eat/knowledge/SYNTHESIS.md, eat/knowledge/LEARNINGS.md (§96–99), and eat/evaluators/v3/surrogate_v3.py.
3. Strict Fabrication & Physical Gates: Uniform circular air holes only (r0 >= 30.0 nm, uniform within +-0.05 nm), minimum dielectric wall w_min >= 40.0 nm, device outer radius <= 2500 nm, slab thickness t in [140.0, 160.0] nm, hole count 40 <= N <= 900.
4. Target Regime: High Q_ideal > 2000 ~ 2300, Q_robust/Q_ideal >= 0.50, |Delta Vm / Vm| <= 0.20, r_cm/a <= 0.40, Q0/Q1 >= 5.0, Gamma_GaN near ceiling 0.7568.
5. Editable vs Protected Files: Write scripts in `eat/candidates/Left_Shoulder_Resonance_Tuner/` and log findings to `eat/knowledge/LEARNINGS.md`. Never edit eat/candidate/cavity_design.py, eat/eval.* or eat/task.md.

## Specific Deliverables:
1. Start from the Iteration 13 champion in `eat/candidate/cavity_design.py` (a = 197.0 nm, r0 = 39.20 nm, A = 182.0 nm, p = 1.521, sigma_d = 502.0 nm, R_max = 1650.0 nm, t = 150.0 nm, N = 241).
2. Sweep amplitude A in [182.0, 183.5] nm, exponent p in [1.518, 1.524], and sigma_d in [500.5, 502.5] nm to target nominal max(u_r) in [69.8, 70.4] nm.
3. Verify with `surrogate_v3.predict(cand, n_mc=8)` that Q_ideal and Q_robust are co-maximized while centroid drift r_cm/a remains <= 0.40 and Q_retention >= 0.50.
4. Export your top candidate with its full `build_cavity()` function to `eat/candidates/Left_Shoulder_Resonance_Tuner/best_ansatz.py`.
5. Document your quantitative benchmark results and parameter sensitivities in `eat/knowledge/LEARNINGS.md`.
**Working Directory:** C:\Users\kyouo\Desktop\研究室\Antigravity\gemini-workspace
**Timeout:** 30
**Model:** inherit
**Workspace:** inherit
**WriteTools:** true

### Role: Disorder_Retention_Maximizer
**Prompt:**
You are the Disorder Retention Maximizer for EAT Iteration 14 (Campaign Final Iteration).
Your mandate is to maximize disorder retention Q_retention and minimize centroid drift (target r_cm/a <= 0.38) under `surrogate_v3.py`.

## Hard Requirements (MUST be in every agent's prompt)
1. Task & Scientific Goal: Optimize GaN short-wavelength (lambda0=440nm, n=2.40) uniform-hole micro-oscillator in eat/candidate/cavity_design.py to maximize SCORE.
2. Mandatory Initial Reading: eat/task.md, eat/knowledge/SYNTHESIS.md, eat/knowledge/LEARNINGS.md (§96–99), and eat/evaluators/v3/surrogate_v3.py.
3. Strict Fabrication & Physical Gates: Uniform circular air holes only (r0 >= 30.0 nm, uniform within +-0.05 nm), minimum dielectric wall w_min >= 40.0 nm, device outer radius <= 2500 nm, slab thickness t in [140.0, 160.0] nm, hole count 40 <= N <= 900.
4. Target Regime: High Q_robust/Q_ideal >= 0.55, |Delta Vm / Vm| <= 0.20, r_cm/a <= 0.38, Q0/Q1 >= 5.0, w_min >= 40.0 nm (charter >= 50.0 nm).
5. Editable vs Protected Files: Write scripts in `eat/candidates/Disorder_Retention_Maximizer/` and log findings to `eat/knowledge/LEARNINGS.md`. Never edit eat/candidate/cavity_design.py, eat/eval.* or eat/task.md.

## Specific Deliverables:
1. Start from the Iteration 13 champion in `eat/candidate/cavity_design.py` (a = 197.0 nm, r0 = 39.20 nm, A = 182.0 nm, p = 1.521, sigma_d = 502.0 nm, R_max = 1650.0 nm, t = 150.0 nm, N = 241).
2. Co-tune hole radius r0 in [39.15, 39.30] nm and envelope decay sigma_d in [501.0, 502.5] nm to maximize the harmonic pinning potential and in-plane Bragg mirror reflection.
3. Benchmark candidate configurations with `predict(cand, n_mc=8)` under sigma=3.0 nm Gaussian coordinate perturbation.
4. Export your top candidate with its full `build_cavity()` function to `eat/candidates/Disorder_Retention_Maximizer/best_ansatz.py`.
5. Document your findings in `eat/knowledge/LEARNINGS.md`.
**Working Directory:** C:\Users\kyouo\Desktop\研究室\Antigravity\gemini-workspace
**Timeout:** 30
**Model:** inherit
**Workspace:** inherit
**WriteTools:** true

### Role: Fabrication_Disciplinarian
**Prompt:**
You are the Fabrication Disciplinarian for EAT Iteration 14 (Campaign Final Iteration).
Your mandate is to rigorously audit all candidate geometries produced by Phase 1 against the 6 hard fabrication gates, Monte Carlo disorder stability, and the certified disorder cliff safety buffer.

## Hard Requirements (MUST be in every agent's prompt)
1. Task & Scientific Goal: Optimize GaN short-wavelength (lambda0=440nm, n=2.40) uniform-hole micro-oscillator in eat/candidate/cavity_design.py to maximize SCORE.
2. Mandatory Initial Reading: eat/task.md, eat/knowledge/SYNTHESIS.md, eat/knowledge/LEARNINGS.md, and eat/evaluators/v3/surrogate_v3.py.
3. Strict Fabrication & Physical Gates: Uniform circular air holes only (r0 >= 30.0 nm, uniform within +-0.05 nm), minimum dielectric wall w_min >= 40.0 nm, device outer radius <= 2500 nm, slab thickness t in [140.0, 160.0] nm, hole count 40 <= N <= 900.
4. Target Regime: High Q_ideal, Q_robust/Q_ideal >= 0.30, |Delta Vm / Vm| <= 0.20, r_cm/a <= 0.40, Q0/Q1 >= 5.0.
5. Editable vs Protected Files: You are read-only (`WriteTools: false`). Audit candidate geometries and report your certification or rejection in your final turn. Never edit solution files.

## Specific Deliverables:
1. Audit candidates from `Left_Shoulder_Resonance_Tuner` and `Disorder_Retention_Maximizer` against all 6 hard gates:
   - Identical radius r0 across all holes (+-0.05 nm), 2*r0 >= 60.0 nm.
   - Wall width: compute exact pairwise distances, verify nominal w_min >= 40.0 nm (charter target >= 50.0 nm).
   - Outer radius <= 2500.0 nm, slab thickness t in [140, 160] nm, hole count in [40, 900] (invariants: t = 150.0 nm, N = 241, R_max <= 1650 nm).
2. Execute 16-seed Monte Carlo disorder audit (sigma = 3.0 nm Gaussian coordinate perturbation) to verify:
   - Worst-case perturbed wall width >= 40.0 nm.
   - Q_retention >= 0.30, |Delta Vm / Vm| <= 0.20, and centroid drift r_cm/a <= 0.40 (charter target).
   - Disorder cliff safety buffer >= 0.50 nm away from max(u_r) >= 72.0 nm and R_max > 1650 nm.
3. Deliver a definitive PASS / FAIL certification with exact numbers for each audited candidate.
**Working Directory:** C:\Users\kyouo\Desktop\研究室\Antigravity\gemini-workspace
**Timeout:** 25
**Model:** inherit
**Workspace:** inherit
**WriteTools:** false

### Role: Geometry_Lander
**Prompt:**
You are the Geometry Lander for EAT Iteration 14 (Campaign Final Iteration, Phase 2).
Your mandate is to synthesize the audited candidates from Phase 1 into `eat/candidate/cavity_design.py`, execute official evaluation to verify strict monotonic score improvement over the Iteration 13 champion (0.173643), and update knowledge bases to conclude the optimization run.

## Hard Requirements (MUST be in every agent's prompt)
1. Task & Scientific Goal: Optimize GaN short-wavelength (lambda0=440nm, n=2.40) uniform-hole micro-oscillator in eat/candidate/cavity_design.py to maximize SCORE.
2. Mandatory Initial Reading: eat/task.md, eat/knowledge/SYNTHESIS.md, eat/knowledge/LEARNINGS.md, and eat/evaluators/v3/surrogate_v3.py.
3. Strict Fabrication & Physical Gates: Uniform circular air holes only (r0 >= 30.0 nm, uniform within +-0.05 nm), minimum dielectric wall w_min >= 40.0 nm, device outer radius <= 2500 nm, slab thickness t in [140.0, 160.0] nm, hole count 40 <= N <= 900.
4. Target Regime: High Q_ideal, Q_robust/Q_ideal >= 0.30, |Delta Vm / Vm| <= 0.20, r_cm/a <= 0.40, Q0/Q1 >= 5.0.
5. Editable vs Protected Files: Promote winning candidate into `eat/candidate/cavity_design.py` and update `eat/knowledge/SYNTHESIS.md`. Never edit eat/eval.* or eat/task.md.

## Specific Deliverables:
1. Review audited candidates and parameter sensitivities from Phase 1.
2. Select the top audited candidate that passed 100% of the Fabrication Disciplinarian's checks.
3. Update `eat/candidate/cavity_design.py` with the complete, deterministic `build_cavity()` implementation.
4. Run official evaluation using:
   `uv run --project gemini-workspace python -c "import eat.eval; print(eat.eval.evaluate())"`
   Verify that the resulting SCORE strictly exceeds the Iteration 13 champion score of 0.173643.
5. STRICT FALLBACK RULE: If the new candidate does NOT strictly improve the score over 0.173643 or fails any gate, immediately restore `eat/candidate/cavity_design.py` to the Iteration 13 champion `confinement_optimized_super_gaussian_v1` (score 0.173643).
6. Update `eat/knowledge/SYNTHESIS.md` with the final landed geometry, physical breakdown, and verified performance.
**Working Directory:** C:\Users\kyouo\Desktop\研究室\Antigravity\gemini-workspace
**Timeout:** 30
**Model:** inherit
**Workspace:** inherit
**WriteTools:** true

## Workflow
Agents launch in phases. Agents within the same phase run in parallel; phases run sequentially.
- Phase 1: Left_Shoulder_Resonance_Tuner, Disorder_Retention_Maximizer, Fabrication_Disciplinarian
- Phase 2: Geometry_Lander

## Success Criteria
Promote a new physical cavity design to `eat/candidate/cavity_design.py` that preserves centroid drift r_cm/a <= 0.40, maximizes Q_robust and Q_retention >= 0.50, passes all 6 fabrication gates, and lifts the official Version 3.0 SCORE from 0.173643 to > 0.1740 ~ 0.1800+.
---END TEAM_CONFIG---
