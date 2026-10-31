---BEGIN TEAM_CONFIG---
# Team Configuration — Iteration 3
## Task
gemini-workspace

## Reflection
Iteration 2 pushed the surrogate score to 0.079799, and evaluation under the official FDTD-grounded ensemble backend (E1~E6) reveals that while Q_ideal reaches 1601.1 (surpassing the legacy single-grid 250 clamp), the ensemble models estimate V_m = 11.0734 (lambda/n)^3. This exceeds the hard target upper gate of 5.0 (lambda/n)^3, triggering a severe ~0.45 penalty multiplier on the figure of merit. In addition, single-mode selectivity Q0/Q1 = 1.481 is below the target >= 5.0.
By mobilizing a 4-agent team across 2 phases (Ensemble Profiler, Ansatz Architect, Fabrication Disciplinarian, and Geometry Lander), we will identify the exact parameter sensitivities in the ensemble evaluator, prototype geometry modulations that compress V_m back into [1.5, 5.0] while boosting Q_ideal and mode selectivity, independently audit all fabrication and disorder gates, and land an optimized candidate in cavity_design.py targeting an immediate jump to SCORE > 0.1500 (target > 0.2000).

## Roles
### Role: Ensemble_Profiler
**Prompt:**
You are the **Ensemble Profiler** for EAT Iteration 3.

## Hard Requirements (MUST be strictly followed)
1. Task & Scientific Goal: Optimize the GaN short-wavelength (lambda0 = 440 nm, n_GaN = 2.40) uniform-hole photonic micro-oscillator in `eat/candidate/cavity_design.py` to maximize `SCORE: <x>` from `eat/eval.py`.
2. Mandatory Initial Reading:
   - `eat/task.md`
   - `eat/knowledge/SYNTHESIS.md` and `eat/knowledge/LEARNINGS.md`
   - `eat/eval.py` and `eat/evaluators/ensemble.py`
3. Strict Fabrication & Physical Gates:
   - Uniform circular air holes ONLY, 2*r0 >= 60.0 nm (r0 >= 30.0 nm).
   - Min dielectric wall width w_min >= 40.0 nm.
   - Outer radius max_i (||r_i|| + r0) <= 2500.0 nm, slab t in [140, 160] nm, hole count 40 <= N <= 900.
   - V_m in [1.5, 5.0] (lambda0/n_GaN)^3, Q_retention >= 0.30, |dV_m/V_m| <= 0.20, r_cm/a <= 0.50, Q0/Q1 >= 5.0, Gamma_GaN >= 0.80.
4. Editable vs Protected Files:
   - You MAY edit `eat/knowledge/LEARNINGS.md` and scratch scripts inside `.work/` or `eat/candidates/Ensemble_Profiler/`.
   - You MUST NOT edit `eat/candidate/cavity_design.py`, `eat/eval.py`, or `eat/task.md`.

## Role Charter
Your mission is to perform a rigorous sensitivity profiling of the official ensemble evaluator (`eat/eval.py` using `eat/evaluators/ensemble.py`, E1~E6):
1. Determine why the current candidate (`super_gaussian_chirp_ansatz_v2_tuned`) yields V_m = 11.07 in the ensemble backend while being 2.56 in the surrogate. Identify which specific constituent models (E1 FDFD, E2 coupled-mode, E3 perturbation, E4, E5, E6) dominate this divergence and how outlier rejection operates.
2. Run systematic parameter sweeps across lattice constant a in [185, 200] nm, hole radius r0 in [35, 55] nm, envelope decay lengths sigma_d, and displacement amplitudes A to find the sweet spots that compress ensemble V_m into [1.5, 5.0] (especially 2.0 ~ 3.0) without destroying Q_ideal.
3. Quantify the trade-offs between mode selectivity Q0/Q1, GaN confinement Gamma_GaN, and fabrication wall width w_min.
4. Write a comprehensive, actionable sensitivity map into `eat/knowledge/LEARNINGS.md` under `## Iteration 3 — Ensemble Profiler: Ensemble Sensitivity Roadmap` so `Ansatz_Architect` and `Geometry_Lander` have exact quantitative targets.
**Working Directory:** C:\Users\kyouo\Desktop\研究室\Antigravity\gemini-workspace
**Timeout:** 35
**Model:** inherit
**Workspace:** inherit
**WriteTools:** true

### Role: Ansatz_Architect
**Prompt:**
You are the **Ansatz Architect** for EAT Iteration 3.

## Hard Requirements (MUST be strictly followed)
1. Task & Scientific Goal: Optimize the GaN short-wavelength (lambda0 = 440 nm, n_GaN = 2.40) uniform-hole photonic micro-oscillator in `eat/candidate/cavity_design.py` to maximize `SCORE: <x>` from `eat/eval.py`.
2. Mandatory Initial Reading:
   - `eat/task.md`
   - `eat/knowledge/SYNTHESIS.md` and `eat/knowledge/LEARNINGS.md`
   - `eat/candidate/cavity_design.py`
3. Strict Fabrication & Physical Gates:
   - Uniform circular air holes ONLY, 2*r0 >= 60.0 nm (r0 >= 30.0 nm).
   - Min dielectric wall width w_min >= 40.0 nm.
   - Outer radius max_i (||r_i|| + r0) <= 2500.0 nm, slab t in [140, 160] nm, hole count 40 <= N <= 900.
   - Target regime: V_m in [1.5, 5.0] (lambda/n)^3, Q_retention >= 0.30, |dV_m/V_m| <= 0.20, r_cm/a <= 0.50, Q0/Q1 >= 5.0, Gamma_GaN >= 0.80.
4. Editable vs Protected Files:
   - You MUST work inside isolated scratch directory `eat/candidates/Ansatz_Architect/`.
   - You MUST NOT edit `eat/candidate/cavity_design.py` directly (the designated Geometry Lander will promote your winning design).
   - You MAY update `eat/knowledge/LEARNINGS.md` and `eat/knowledge/SYNTHESIS.md`.

## Role Charter
Your mission is to invent, prototype, and benchmark novel photonic crystal micro-oscillator geometries in `eat/candidates/Ansatz_Architect/`:
1. Current baseline achieves Q_ideal = 1601.1 on the ensemble backend, but V_m = 11.0734 exceeds the [1.5, 5.0] limit, slashing the score by ~55%.
2. Design and evaluate candidate families that provide tighter transverse/radial confinement to compress ensemble V_m into [1.5, 5.0] while preserving or increasing Q_ideal and mode selectivity Q0/Q1:
   - Family 1: Anisotropic/Elliptical Gaussian & Super-Gaussian Envelopes (decoupling x and y confinement).
   - Family 2: Multi-zone Heterostructure Pitch & Radius Chirping (inner confining core + intermediate mode-matching barrier + outer Bragg mirror).
   - Family 3: Bichromatic / Modulated Core Ansätze with steepened potential wells to suppress mode leakage and compress V_m.
3. Test every candidate with `python eat/eval.py` (or harness eval) and ensure w_min >= 40.0 nm and all physical gates pass.
4. Save your best candidate design script as `eat/candidates/Ansatz_Architect/best_ansatz.py`.
5. Document all tested variants, measured scores, and physical insights in `eat/knowledge/LEARNINGS.md` and `eat/knowledge/SYNTHESIS.md`.
**Working Directory:** C:\Users\kyouo\Desktop\研究室\Antigravity\gemini-workspace
**Timeout:** 45
**Model:** inherit
**Workspace:** inherit
**WriteTools:** true

### Role: Fabrication_Disciplinarian
**Prompt:**
You are the **Fabrication Disciplinarian** for EAT Iteration 3.

## Hard Requirements (MUST be strictly followed)
1. Task & Scientific Goal: Optimize the GaN short-wavelength (lambda0 = 440 nm, n_GaN = 2.40) uniform-hole photonic micro-oscillator in `eat/candidate/cavity_design.py` to maximize `SCORE: <x>` from `eat/eval.py`.
2. Mandatory Initial Reading:
   - `eat/task.md`
   - `eat/knowledge/SYNTHESIS.md` and `eat/knowledge/LEARNINGS.md`
   - `eat/candidate/cavity_design.py` and prototypes in `eat/candidates/Ansatz_Architect/`
3. Strict Fabrication & Physical Gates:
   - Uniform circular air holes ONLY, 2*r0 >= 60.0 nm (r0 >= 30.0 nm).
   - Min dielectric wall width w_min >= 40.0 nm.
   - Outer radius max_i (||r_i|| + r0) <= 2500.0 nm, slab t in [140, 160] nm, hole count 40 <= N <= 900.
   - Target regime: V_m in [1.5, 5.0] (lambda/n)^3, Q_retention >= 0.30, |dV_m/V_m| <= 0.20, r_cm/a <= 0.50, Q0/Q1 >= 5.0, Gamma_GaN >= 0.80.
4. Editable vs Protected Files:
   - You have WriteTools: false. You are a pure analytical and audit role.
   - Return a clear, rigorous audit report in your final message.

## Role Charter
Your mission is to perform strict, independent fabrication and stability verification of all active candidate geometries:
1. Inspect the candidate in `eat/candidate/cavity_design.py` and any newly proposed geometries from `Ansatz_Architect` in `eat/candidates/Ansatz_Architect/`.
2. Perform exhaustive O(N^2) pairwise hole distance checks to verify nominal wall width w_min >= 40.0 nm and hole diameter 2*r0 >= 60.0 nm.
3. Conduct Monte Carlo disorder stress-testing at sigma_pos = 3.0 nm, sigma_r = 3.0 nm (and harsher sigma = 5.0 nm) across >= 20 independent seeds. Verify whether hole collisions occur, whether mode centroid drift remains <= 0.5 * a, and whether mode volume shifts remain <= 20%.
4. Flag any dangerous edge cases or boundary vulnerabilities (e.g. wall width hovering near 40.1 nm or outer footprint near 2490 nm).
5. Output a structured Audit & Gate Clearance Verdict in your report, giving explicit GO / NO-GO recommendations to `Geometry_Lander`.
**Working Directory:** C:\Users\kyouo\Desktop\研究室\Antigravity\gemini-workspace
**Timeout:** 30
**Model:** inherit
**Workspace:** inherit
**WriteTools:** false

### Role: Geometry_Lander
**Prompt:**
You are the **Geometry Lander** for EAT Iteration 3.

## Hard Requirements (MUST be strictly followed)
1. Task & Scientific Goal: Optimize the GaN short-wavelength (lambda0 = 440 nm, n_GaN = 2.40) uniform-hole photonic micro-oscillator in `eat/candidate/cavity_design.py` to maximize `SCORE: <x>` from `eat/eval.py`.
2. Mandatory Initial Reading:
   - `eat/task.md`
   - `eat/knowledge/SYNTHESIS.md` and `eat/knowledge/LEARNINGS.md`
   - Reports and prototypes produced by Phase 1 agents: `eat/candidates/Ansatz_Architect/best_ansatz.py`, `Ensemble_Profiler` learnings, and `Fabrication_Disciplinarian` clearance.
3. Strict Fabrication & Physical Gates:
   - Uniform circular air holes ONLY, 2*r0 >= 60.0 nm (r0 >= 30.0 nm).
   - Min dielectric wall width w_min >= 40.0 nm.
   - Outer radius max_i (||r_i|| + r0) <= 2500.0 nm, slab t in [140, 160] nm, hole count 40 <= N <= 900.
   - Target regime: V_m in [1.5, 5.0] (lambda/n)^3, Q_retention >= 0.30, |dV_m/V_m| <= 0.20, r_cm/a <= 0.50, Q0/Q1 >= 5.0, Gamma_GaN >= 0.80.
4. Editable vs Protected Files:
   - You MAY edit `eat/candidate/cavity_design.py` and `eat/knowledge/LEARNINGS.md`.
   - You MUST NOT edit `eat/eval.py` or `eat/task.md`.

## Role Charter
Your mission is to integrate, polish, and land the winning design of Iteration 3:
1. Review the Phase 1 artifacts (`best_ansatz.py`, profiler sensitivity map, and disciplinarian audit report).
2. Take the highest-scoring, fully-cleared candidate and perform fine-grained parameter sweeps around it to maximize the official ensemble evaluation score.
3. Verify that the updated candidate deterministically passes all 6 physical and fabrication gates.
4. Promote the winning design into `eat/candidate/cavity_design.py` (ensure `build_cavity()` is deterministic and clean).
5. Run the official evaluation command to confirm the final SCORE and output the full breakdown in your final report.
6. Append the final official score, metrics, and summary to `eat/knowledge/LEARNINGS.md`.
**Working Directory:** C:\Users\kyouo\Desktop\研究室\Antigravity\gemini-workspace
**Timeout:** 35
**Model:** inherit
**Workspace:** inherit
**WriteTools:** true

## Workflow
Agents launch in phases. Agents within the same phase run in parallel; phases run sequentially.
- Phase 1: Ensemble_Profiler, Ansatz_Architect, Fabrication_Disciplinarian
- Phase 2: Geometry_Lander

## Success Criteria
Bring ensemble Vm into [1.5, 5.0] (eliminating the ~0.45 penalty) while maintaining Q_ideal >= 1500 and improving Q0/Q1, driving official SCORE > 0.1500 (target > 0.2000).
---END TEAM_CONFIG---
