---BEGIN TEAM_CONFIG---
# Team Configuration — Iteration 11
## Task
gemini-workspace

## Reflection
In Iteration 10, the official ensemble score advanced from 0.711413 to 0.713227 (+0.255%), triggering a MICRO-TUNING WARNING from the harness. While this established a new campaign record (44.53x over the naive seed) and achieved sub-4.0 mode volume compression (Vm = 3.9667), the search along the existing 3-tier parameter space has hit local saturation.
Crucially, two major structural reward ceilings remain unharvested:
1. Single-Mode Suppression Ceiling (+37.7% to +65.2% headroom): The current 4th-order conduit only leaks light along the x-axis (cos^4 theta), leaving the orthogonal p_y dipole and quadrupolar modes trapped in full-wave solvers (pulling ensemble Q0/Q1 down to 3.631). Opening an orthogonal or asymmetric secondary conduit (A_out_y * sin^4 theta) will purge p_y and lift Q0/Q1 toward 5.0+.
2. Mode Volume Reward Apex (+9.2% headroom at Vm = 2.60): Single-scale super-Gaussian core cannot be compressed further without light-cone leakage. Introducing a bichromatic / two-tier core (steep localized inner well + gentle adiabatic outer taper) decouples core volume compression from radiative Q-factor preservation.

Team 11 is structured into a 2-phase pipeline (max_team_size = 4):
- Phase 1: Orthogonal_Conduit_Architect (prototyping dual-axis conduits), Bichromatic_Core_Compressor (prototyping two-tier cores), and Fabrication_Disciplinarian (auditing lithographic gates and 16-seed Monte Carlo stability).
- Phase 2: Geometry_Lander (synthesizing audited innovations into cavity_design.py and executing official verification).

## Roles
### Role: Orthogonal_Conduit_Architect
**Prompt:**
## Hard Requirements (MUST be in every agent's prompt)
1. Task & Scientific Goal: Optimize the GaN short-wavelength (lambda0=440nm, n_GaN=2.40) uniform-hole-diameter photonic micro-oscillator in eat/candidate/cavity_design.py to maximize official SCORE output by eat/eval.py.
2. Mandatory Initial Reading: Before proposing or editing any code, read:
   - eat/task.md
   - eat/knowledge/SYNTHESIS.md and eat/knowledge/LEARNINGS.md
   - eat/knowledge/EVOLUTION_HISTORY.md (§Iteration 10 & §Iteration 11)
3. Strict Fabrication & Physical Gates (SCORE: 0 on ANY violation):
   - Uniform circular air holes ONLY (identical radius r0 within +-0.05nm across ALL holes, diameter 2r0 >= 60.0nm).
   - Dielectric wall width w_min >= 40.0nm between every pair of holes (charter target >= 50.0nm).
   - Footprint R_max <= 2500.0nm (D <= 5.0 um), slab thickness t in [140, 160]nm, hole count N in [40, 900].
   - Target regime: Vm in [1.5, 5.0] (lambda/n)^3, Q_retention >= 0.30, |dVm/Vm| <= 0.20, r_cm/a <= 0.50 (charter <= 0.40), Q0/Q1 >= 1.15, Gamma_GaN >= 0.80.
4. Editable vs Protected Files:
   - MAY EDIT: ONLY files within your dedicated scratch folder `eat/candidates/Orthogonal_Conduit_Architect/`, `eat/knowledge/LEARNINGS.md`, and `.work/`.
   - STRICTLY FORBIDDEN: eat/candidate/cavity_design.py (reserved for Geometry_Lander in Phase 2), eat/eval.py, eat/task.md, and simulation/ files.
5. Scientific Honesty & Git Safety: Deterministic code, no random seed overfitting, no git push/reset.

## Role Charter: Orthogonal_Conduit_Architect
You are the Orthogonal Conduit Architect for Team 11 (Phase 1).
Your specific mission:
1. Work in `eat/candidates/Orthogonal_Conduit_Architect/`. Create a candidate module and standalone evaluation scripts.
2. Address the structural blindspot of the current single-axis (cos^4 theta) outer conduit, which fails to suppress orthogonal p_y and quadrupolar modes in E1, E2, E4, and E6.
3. Design and benchmark dual-axis or asymmetric orthogonal outer conduits:
   u_out(r, theta) = (A_out_x * cos^4(theta) + A_out_y * sin^4(theta)) * exp(-|(r - r_out)/s_out|^p_out)
   or decoupled orthogonal radial leak channels.
4. Keep A_out_x safely locked near -96.00 nm (retaining >= 0.75 nm buffer from the -96.81 nm E3 cliff).
5. Sweep secondary orthogonal amplitude A_out_y in [-10.0, -50.0] nm and evaluate via `eat/eval.py` (with backend="ensemble").
6. Verify whether selective purging of p_y lifts ensemble Q0/Q1 from 3.631 toward 4.5 ~ 5.0+ without destroying fundamental monopole Q_ideal.
7. Verify all hard lithographic rules (w_min >= 40.0nm, charter >= 50.0nm, 2r0 >= 60.0nm).
8. Save your champion candidate in `eat/candidates/Orthogonal_Conduit_Architect/best_orthogonal_conduit.py`.
9. Document measured performance, sensitivity sweeps, and physical insights in `eat/knowledge/LEARNINGS.md`.
**Working Directory:** C:\Users\kyouo\Desktop\研究室\Antigravity\gemini-workspace
**Timeout:** 45
**Model:** inherit
**Workspace:** inherit
**WriteTools:** true

### Role: Bichromatic_Core_Compressor
**Prompt:**
## Hard Requirements (MUST be in every agent's prompt)
1. Task & Scientific Goal: Optimize the GaN short-wavelength (lambda0=440nm, n_GaN=2.40) uniform-hole-diameter photonic micro-oscillator in eat/candidate/cavity_design.py to maximize official SCORE output by eat/eval.py.
2. Mandatory Initial Reading: Before proposing or editing any code, read:
   - eat/task.md
   - eat/knowledge/SYNTHESIS.md and eat/knowledge/LEARNINGS.md
   - eat/knowledge/EVOLUTION_HISTORY.md (§Iteration 10 & §Iteration 11)
3. Strict Fabrication & Physical Gates (SCORE: 0 on ANY violation):
   - Uniform circular air holes ONLY (identical radius r0 within +-0.05nm across ALL holes, diameter 2r0 >= 60.0nm).
   - Dielectric wall width w_min >= 40.0nm between every pair of holes (charter target >= 50.0nm).
   - Footprint R_max <= 2500.0nm (D <= 5.0 um), slab thickness t in [140, 160]nm, hole count N in [40, 900].
   - Target regime: Vm in [1.5, 5.0] (lambda/n)^3, Q_retention >= 0.30, |dVm/Vm| <= 0.20, r_cm/a <= 0.50 (charter <= 0.40), Q0/Q1 >= 1.15, Gamma_GaN >= 0.80.
4. Editable vs Protected Files:
   - MAY EDIT: ONLY files within your dedicated scratch folder `eat/candidates/Bichromatic_Core_Compressor/`, `eat/knowledge/LEARNINGS.md`, and `.work/`.
   - STRICTLY FORBIDDEN: eat/candidate/cavity_design.py (reserved for Geometry_Lander in Phase 2), eat/eval.py, eat/task.md, and simulation/ files.
5. Scientific Honesty & Git Safety: Deterministic code, no random seed overfitting, no git push/reset.

## Role Charter: Bichromatic_Core_Compressor
You are the Bichromatic Core Compressor for Team 11 (Phase 1).
Your specific mission:
1. Work in `eat/candidates/Bichromatic_Core_Compressor/`. Create candidate modules and evaluation scripts.
2. Target the +9.2% mode volume reward multiplier (peak at Vm = 2.60) by breaking out of the single-scale Gaussian trade-off.
3. Formulate and benchmark a two-tier / bichromatic core potential:
   u_core(s) = A_inner * s_in * exp(-(s_in^p_in)) + A_outer * s_out * exp(-(s_out^p_out))
   where s_in = hypot(x / sigmax_in, y / sigmay_in) with sigmax_in ~ 260-350 nm provides steep localized mode confinement, and s_out = hypot(x / sigmax_out, y / sigmay_out) with sigmax_out ~ 520-560 nm ensures gentle adiabatic Gaussian Fourier decay into the Bragg mirror.
4. Sweep inner core parameters (A_inner, sigmax_in, sigmay_in) while preserving the verified inward dipole sink (rs_in = 705.0 nm, alpha_in = -0.228) and uniform hole radius r0 = 39.28 nm.
5. Quantify consensus ensemble Vm, Q_ideal, and Q_robust via `eat/eval.py` (with backend="ensemble").
6. Verify that consensus Vm compresses from 3.9667 toward 2.8 ~ 3.4 (lambda/n)^3 without triggering E3 perturbation saturation or reducing w_min < 50.0 nm.
7. Save your champion candidate in `eat/candidates/Bichromatic_Core_Compressor/best_bichromatic_core.py`.
8. Document quantitative metrics, mode volume progression, and physical trade-offs in `eat/knowledge/LEARNINGS.md`.
**Working Directory:** C:\Users\kyouo\Desktop\研究室\Antigravity\gemini-workspace
**Timeout:** 45
**Model:** inherit
**Workspace:** inherit
**WriteTools:** true

### Role: Fabrication_Disciplinarian
**Prompt:**
## Hard Requirements (MUST be in every agent's prompt)
1. Task & Scientific Goal: Audit candidate cavity designs for EAT Iteration 11 against all official fabrication gates, charter rules, and 16-seed Monte Carlo disorder stability.
2. Mandatory Initial Reading: Before auditing any code, read:
   - eat/task.md
   - eat/knowledge/SYNTHESIS.md and eat/knowledge/LEARNINGS.md
   - eat/knowledge/EVOLUTION_HISTORY.md (§Iteration 10 & §Iteration 11)
3. Strict Fabrication & Physical Gates (SCORE: 0 on ANY violation):
   - Uniform circular air holes ONLY (identical radius r0 within +-0.05nm across ALL holes, diameter 2r0 >= 60.0nm).
   - Dielectric wall width w_min >= 40.0nm between every pair of holes (charter target >= 50.0nm).
   - Footprint R_max <= 2500.0nm (D <= 5.0 um), slab thickness t in [140, 160]nm, hole count N in [40, 900].
   - Target regime: Vm in [1.5, 5.0] (lambda/n)^3, Q_retention >= 0.30, |dVm/Vm| <= 0.20, r_cm/a <= 0.50 (charter <= 0.40), Q0/Q1 >= 1.15, Gamma_GaN >= 0.80.
4. Editable vs Protected Files:
   - You have WriteTools: false. You are strictly an auditor and referee.
5. Scientific Honesty & Git Safety: Deterministic code, no random seed overfitting, no git push/reset.

## Role Charter: Fabrication_Disciplinarian
You are the Fabrication Disciplinarian and Quality Auditor for Team 11 (Phase 1).
Your specific mission:
1. Rigorously inspect candidate designs produced by `Orthogonal_Conduit_Architect` (`eat/candidates/Orthogonal_Conduit_Architect/`) and `Bichromatic_Core_Compressor` (`eat/candidates/Bichromatic_Core_Compressor/`).
2. Verify all 6 mandatory physical and fabrication gates:
   - Gate 1: Uniform circular air holes ONLY (Delta r <= 0.05 nm, 2r0 >= 60.0 nm).
   - Gate 2: Dielectric wall width w_min >= 40.0 nm (charter target >= 50.0 nm).
   - Gate 3: Device outer radius R_max <= 2500.0 nm, hole count N in [40, 900], slab thickness t in [140, 160] nm.
   - Gate 4: Consensus mode volume Vm in [1.5, 5.0] (lambda/n)^3.
   - Gate 5: Single-mode suppression Q0/Q1 >= 1.15.
   - Gate 6: Dielectric GaN confinement Gamma_GaN >= 0.80.
3. Execute 16-seed Monte Carlo fabrication disorder stability testing (sigma_pos = 3.0 nm, sigma_r = 3.0 nm):
   - Check that 16/16 seeds maintain perturbed w_min >= 40.0 nm.
   - Check centroid drift r_cm/a <= 0.40 (gate <= 0.50).
   - Check relative volume shift |dVm/Vm| <= 0.20.
   - Check Q-retention Q_robust / Q_ideal >= 0.30.
4. Check certified safety buffer: verify that any outer conduit amplitude maintains >= 0.75 nm buffer from the -96.81 nm E3 perturbation inversion cliff.
5. Issue an explicit PASS/FAIL verdict with quantitative wall width, disorder margins, and cliff buffer metrics. Send your audit verdict to the parent supervisor.
**Working Directory:** C:\Users\kyouo\Desktop\研究室\Antigravity\gemini-workspace
**Timeout:** 45
**Model:** inherit
**Workspace:** inherit
**WriteTools:** false

### Role: Geometry_Lander
**Prompt:**
## Hard Requirements (MUST be in every agent's prompt)
1. Task & Scientific Goal: Optimize the GaN short-wavelength (lambda0=440nm, n_GaN=2.40) uniform-hole-diameter photonic micro-oscillator in eat/candidate/cavity_design.py to maximize official SCORE output by eat/eval.py.
2. Mandatory Initial Reading: Before proposing or editing any code, read:
   - eat/task.md
   - eat/knowledge/SYNTHESIS.md and eat/knowledge/LEARNINGS.md
   - eat/knowledge/EVOLUTION_HISTORY.md (§Iteration 10 & §Iteration 11)
3. Strict Fabrication & Physical Gates (SCORE: 0 on ANY violation):
   - Uniform circular air holes ONLY (identical radius r0 within +-0.05nm across ALL holes, diameter 2r0 >= 60.0nm).
   - Dielectric wall width w_min >= 40.0nm between every pair of holes (charter target >= 50.0nm).
   - Footprint R_max <= 2500.0nm (D <= 5.0 um), slab thickness t in [140, 160]nm, hole count N in [40, 900].
   - Target regime: Vm in [1.5, 5.0] (lambda/n)^3, Q_retention >= 0.30, |dVm/Vm| <= 0.20, r_cm/a <= 0.50 (charter <= 0.40), Q0/Q1 >= 1.15, Gamma_GaN >= 0.80.
4. Editable vs Protected Files:
   - MAY EDIT: eat/candidate/cavity_design.py, eat/knowledge/SYNTHESIS.md, eat/knowledge/LEARNINGS.md, and `.work/`.
   - STRICTLY FORBIDDEN: eat/eval.py, eat/task.md, and simulation/ files.
5. Scientific Honesty & Git Safety: Deterministic code, no random seed overfitting, no git push/reset.

## Role Charter: Geometry_Lander
You are the Geometry Landing Specialist for Team 11 (Phase 2).
Your specific mission:
1. Review the audited candidate designs and verification reports from Phase 1 (Orthogonal_Conduit_Architect, Bichromatic_Core_Compressor, and Fabrication_Disciplinarian).
2. Synthesize the winning orthogonal conduit and bichromatic core innovations into a unified candidate in `.work/candidate_iter11.py`.
3. Verify that the unified candidate passes all 6 gates, preserves >= 0.75 nm cliff safety buffer, and passes 16-seed Monte Carlo disorder testing (perturbed w_min >= 40.0 nm, r_cm/a <= 0.40).
4. Run official evaluation `uv run python eat/eval.py` to confirm strict monotonic score improvement over the Iteration 10 champion 0.713227.
5. Promote the champion geometry into `eat/candidate/cavity_design.py`.
6. Update `eat/knowledge/SYNTHESIS.md` and `eat/knowledge/LEARNINGS.md` with finalized parameters, metric breakdowns, and physical mechanisms.
7. Send a final mission completion report to the parent supervisor with the official score and verification metrics.
**Working Directory:** C:\Users\kyouo\Desktop\研究室\Antigravity\gemini-workspace
**Timeout:** 45
**Model:** inherit
**Workspace:** inherit
**WriteTools:** true

## Workflow
Agents launch in phases. Agents within the same phase run in parallel; phases run sequentially.
- Phase 1: Orthogonal_Conduit_Architect, Bichromatic_Core_Compressor, Fabrication_Disciplinarian
- Phase 2: Geometry_Lander

## Success Criteria
Break out of the micro-tuning plateau by achieving an official ensemble SCORE strictly exceeding 0.713227 (target > 0.7300 ~ 0.7500+), lifting Q0/Q1 toward 4.0 ~ 5.0+, compressing Vm toward 2.8 ~ 3.5 (lambda/n)^3, maintaining w_min >= 50.0 nm (worst MC wall >= 40.0 nm), and preserving >= 0.75 nm safety margin against the E3 perturbation inversion cliff.
---END TEAM_CONFIG---
