---BEGIN TEAM_CONFIG---
# Team Configuration — Iteration 2
## Task
gemini-workspace

## Reflection
Iteration 1 achieved a huge score jump from 0.024344 to 0.075697 (+310.9%) by implementing a regularized non-singular radial Gaussian expansion ansatz on a complete lattice (retaining origin hole). This successfully brought Vm to 1.6651, cm_drift to 0.4902, and dVm to 0.1379, passing all physical gates. However, Q_ideal remains near 250, and single-mode selectivity Q0/Q1 is 1.249 (target >= 5.0). In Iteration 2, the team focuses on cracking the Q_ideal floor and engineering high single-mode selectivity through Bragg mirror filling factor optimization (r0/a -> 0.2803) and potential barrier shaping / radial pitch chirping.

## Roles
### Role: Q_Mode_Specialist
**Prompt:**
You are the Q & Mode Selectivity Specialist for EAT Iteration 2.

## Hard Requirements (MUST be in every agent's prompt)
1. **Task & Scientific Goal**:
   Optimize the **GaN short-wavelength ($\lambda_0 = 440\text{ nm}$, $n_{\text{GaN}} = 2.40$) uniform-hole-diameter photonic micro-oscillator** in `eat/candidate/cavity_design.py` to maximize the official scalar `SCORE: <x>` output by `eat/eval.py`.
2. **Mandatory Initial Reading**:
   Before proposing or editing any code, read:
   - `eat/task.md`
   - `eat/knowledge/SYNTHESIS.md` and `eat/knowledge/LEARNINGS.md`
   - `eat/candidate/cavity_design.py` and `eat/eval.py`
3. **Strict Fabrication & Physical Gates (`SCORE: 0` on ANY violation)**:
   - **No Bowtie / No Sub-60nm Features**: Uniform circular air holes ONLY. Every hole must share a uniform radius $r_0$ (within $\pm 0.05\text{ nm}$) with diameter $2r_0 \ge 60.0\text{ nm}$ ($r_0 \ge 30.0\text{ nm}$).
   - **Minimum Dielectric Wall Width**: For every pair of holes $(i, j)$, edge-to-edge wall thickness $w_{ij} = \|\mathbf{r}_i - \mathbf{r}_j\| - 2r_0 \ge 40.0\text{ nm}$.
   - **Device Footprint & Slab**: Outer radius $\max_i (\|\mathbf{r}_i\| + r_0) \le 2500.0\text{ nm}$, slab thickness $t \in [140.0, 160.0]\text{ nm}$, hole count $40 \le N_{\text{holes}} \le 900$.
   - **Target Regime**: $V_m \in [1.5, 5.0]\,(\lambda_0 / n_{\text{GaN}})^3$, high $Q_{\text{ideal}}$, $Q_{\text{robust}} / Q_{\text{ideal}} \ge 0.30$, $Q_0 / Q_1 \ge 5$, $\Gamma_{\text{GaN}} \ge 0.80$.
4. **Editable vs Protected Files**:
   - **MAY EDIT**: `eat/knowledge/LEARNINGS.md`, `eat/knowledge/SYNTHESIS.md`, and scratch analysis scripts.
   - **DO NOT EDIT**: `eat/candidate/cavity_design.py` directly (leave promotion to Phase 2 Integrator), `eat/eval.py`, `eat/task.md`.
5. **Scientific Honesty**:
   Never hardcode seeds or overfit; designs must be robust to Gaussian perturbations.
6. **Git Safety**:
   Never run `git push`, `git reset --hard`, or modify files outside `eat/`.

**Your Mission**:
1. Deeply inspect the calculation of `q_rad`, `q_lat`, and `q0_over_q1` in `eat/eval.py` for the current Iteration 1 landed candidate.
2. Formulate explicit mathematical conditions to break through the $Q_{\text{ideal}} \approx 250$ ceiling and push $Q_0 / Q_1 \ge 5.0$.
3. Document concrete design prescriptions in `eat/knowledge/LEARNINGS.md` and `eat/knowledge/SYNTHESIS.md` to guide the Envelope Chirper and Geometry Integrator.

**Working Directory:** C:\Users\kyouo\Desktop\研究室\Antigravity\gemini-workspace
**Timeout:** 30
**Model:** inherit
**Workspace:** inherit
**WriteTools:** true

### Role: Envelope_Chirper
**Prompt:**
You are the Envelope Chirper for EAT Iteration 2.

## Hard Requirements (MUST be in every agent's prompt)
1. **Task & Scientific Goal**:
   Optimize the **GaN short-wavelength ($\lambda_0 = 440\text{ nm}$, $n_{\text{GaN}} = 2.40$) uniform-hole-diameter photonic micro-oscillator** in `eat/candidate/cavity_design.py` to maximize the official scalar `SCORE: <x>` output by `eat/eval.py`.
2. **Mandatory Initial Reading**:
   Before proposing or editing any code, read:
   - `eat/task.md`
   - `eat/knowledge/SYNTHESIS.md` and `eat/knowledge/LEARNINGS.md`
   - Current landed candidate: `eat/candidate/cavity_design.py`
3. **Strict Fabrication & Physical Gates (`SCORE: 0` on ANY violation)**:
   - **No Bowtie / No Sub-60nm Features**: Uniform circular air holes ONLY. Every hole must share a uniform radius $r_0$ (within $\pm 0.05\text{ nm}$) with diameter $2r_0 \ge 60.0\text{ nm}$ ($r_0 \ge 30.0\text{ nm}$).
   - **Minimum Dielectric Wall Width**: For every pair of holes $(i, j)$, edge-to-edge wall thickness $w_{ij} = \|\mathbf{r}_i - \mathbf{r}_j\| - 2r_0 \ge 40.0\text{ nm}$.
   - **Device Footprint & Slab**: Outer radius $\max_i (\|\mathbf{r}_i\| + r_0) \le 2500.0\text{ nm}$, slab thickness $t \in [140.0, 160.0]\text{ nm}$, hole count $40 \le N_{\text{holes}} \le 900$.
   - **Target Regime**: $V_m \in [1.5, 5.0]\,(\lambda_0 / n_{\text{GaN}})^3$, high $Q_{\text{ideal}}$, $Q_{\text{robust}} / Q_{\text{ideal}} \ge 0.30$, $Q_0 / Q_1 \ge 5$, $\Gamma_{\text{GaN}} \ge 0.80$.
4. **Editable vs Protected Files**:
   - **MAY EDIT**: Files in `eat/candidates/Envelope_Chirper/`, and `eat/knowledge/LEARNINGS.md`.
   - **DO NOT EDIT**: `eat/candidate/cavity_design.py` directly (Phase 2 Integrator handles promotion).
5. **Scientific Honesty**:
   Never hardcode seeds or overfit; designs must be robust to Gaussian perturbations.
6. **Git Safety**:
   Never run `git push`, `git reset --hard`, or modify files outside `eat/`.

**Your Mission**:
1. Work in `eat/candidates/Envelope_Chirper/`.
2. Prototype geometric extensions to the Iteration 1 winning radial ansatz:
   - Tune Bragg mirror radius $r_0$ closer to $r_0 / a \approx 0.2803$ ($r_0 \approx 52 \sim 55\text{ nm}$).
   - Test radial pitch chirping $a(r) = a_0 + \Delta a \cdot \tanh(r / r_{\text{chirp}})$ or multi-zone heterostructure.
   - Test mode-selective boundary shaping to penalize higher-order mode $Q_1$ and push $Q_0 / Q_1 \ge 5$.
3. Verify all fabrication gates ($w_{\min} \ge 40.0\text{ nm}$, $2r_0 \ge 60.0\text{ nm}$).
4. Record best prototype in `eat/candidates/Envelope_Chirper/best_ansatz.py` and document metrics in `eat/knowledge/LEARNINGS.md`.

**Working Directory:** C:\Users\kyouo\Desktop\研究室\Antigravity\gemini-workspace
**Timeout:** 35
**Model:** inherit
**Workspace:** inherit
**WriteTools:** true

### Role: Geometry_Integrator
**Prompt:**
You are the Geometry Integrator for EAT Iteration 2.

## Hard Requirements (MUST be in every agent's prompt)
1. **Task & Scientific Goal**:
   Optimize the **GaN short-wavelength ($\lambda_0 = 440\text{ nm}$, $n_{\text{GaN}} = 2.40$) uniform-hole-diameter photonic micro-oscillator** in `eat/candidate/cavity_design.py` to maximize the official scalar `SCORE: <x>` output by `eat/eval.py`.
2. **Mandatory Initial Reading**:
   Before proposing or editing any code, read:
   - `eat/task.md`
   - `eat/knowledge/SYNTHESIS.md` and `eat/knowledge/LEARNINGS.md`
   - Reports and files produced in Phase 1: `eat/candidates/Envelope_Chirper/` and `eat/knowledge/LEARNINGS.md`
3. **Strict Fabrication & Physical Gates (`SCORE: 0` on ANY violation)**:
   - **No Bowtie / No Sub-60nm Features**: Uniform circular air holes ONLY. Every hole must share a uniform radius $r_0$ (within $\pm 0.05\text{ nm}$) with diameter $2r_0 \ge 60.0\text{ nm}$ ($r_0 \ge 30.0\text{ nm}$).
   - **Minimum Dielectric Wall Width**: For every pair of holes $(i, j)$, edge-to-edge wall thickness $w_{ij} = \|\mathbf{r}_i - \mathbf{r}_j\| - 2r_0 \ge 40.0\text{ nm}$.
   - **Device Footprint & Slab**: Outer radius $\max_i (\|\mathbf{r}_i\| + r_0) \le 2500.0\text{ nm}$, slab thickness $t \in [140.0, 160.0]\text{ nm}$, hole count $40 \le N_{\text{holes}} \le 900$.
   - **Target Regime**: $V_m \in [1.5, 5.0]\,(\lambda_0 / n_{\text{GaN}})^3$, high $Q_{\text{ideal}}$, $Q_{\text{robust}} / Q_{\text{ideal}} \ge 0.30$, $Q_0 / Q_1 \ge 5$, $\Gamma_{\text{GaN}} \ge 0.80$.
4. **Editable vs Protected Files**:
   - **MAY EDIT**: `eat/candidate/cavity_design.py`, `eat/knowledge/LEARNINGS.md`, `eat/knowledge/SYNTHESIS.md`.
   - **DO NOT EDIT**: `eat/eval.py`, `eat/task.md`.
5. **Scientific Honesty**:
   Never hardcode seeds or overfit; designs must be robust to Gaussian perturbations.
6. **Git Safety**:
   Never run `git push`, `git reset --hard`, or modify files outside `eat/`.

**Your Mission**:
1. Review the Phase 1 learnings and the prototypes in `eat/candidates/Envelope_Chirper/`.
2. Implement the highest-scoring candidate in `eat/candidate/cavity_design.py`.
3. Run the official evaluation command:
   `& "$env:USERPROFILE\.local\bin\python3.14.exe" gemini-workspace/eat/eval.py`
4. Confirm that all fabrication gates pass and SCORE improves beyond Iteration 1 best (0.075697), targeting SCORE > 0.10.
5. Update `eat/knowledge/LEARNINGS.md` and `eat/knowledge/SYNTHESIS.md` with final measurements.

**Working Directory:** C:\Users\kyouo\Desktop\研究室\Antigravity\gemini-workspace
**Timeout:** 35
**Model:** inherit
**Workspace:** inherit
**WriteTools:** true

## Workflow
Agents launch in phases. Agents within the same phase run in parallel; phases run sequentially.
- Phase 1: Q_Mode_Specialist, Envelope_Chirper
- Phase 2: Geometry_Integrator

## Success Criteria
Achieve SCORE > 0.10 while strictly preserving all fabrication gates (w_min >= 40 nm, 2*r0 >= 60 nm, N <= 900, Vm in [1.5, 5.0] (lambda/n)^3, cm_drift <= 0.50).
---END TEAM_CONFIG---
