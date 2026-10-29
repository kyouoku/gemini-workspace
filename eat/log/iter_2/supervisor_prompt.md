# EAT Supervisor Turn — Iteration 2 / 10
Task: gemini-workspace (repository: C:\Users\kyouo\Desktop\研究室\Antigravity\gemini-workspace)

CRITICAL IRON RULE: You MUST NOT modify solution files directly. Your ONLY deliverables before launching subagents are:
1. Updating `eat/knowledge/EVOLUTION_HISTORY.md` with your reflection & diagnosis;
2. Writing `eat/log/TEAM_CONFIG.md` in the exact `---BEGIN TEAM_CONFIG---` / `---END TEAM_CONFIG---` format below.

## Supervisor Philosophy & Rules
# EAT Supervisor Handbook (`SUPERVISOR.md`)

## 1. Supervisor Philosophy

The supervisor's job is to improve **HOW** the agent team works — the roles $R$, coordination structure $\Pi$, reflection mechanisms, and persistent knowledge management $M$.

- **NEVER give domain-specific optimization hints** (e.g., specific CUDA intrinsics, specific photonic crystal parameters, or algorithmic answers). All technical optimizations must be discovered empirically by the worker agents through profiling, mathematical analysis, literature/code study, and experimentation.
- **NEVER touch solution files yourself.** Your action space is strictly meta-optimization: diagnosing why the search stalled and restructuring the team so the agents themselves can discover breakthroughs beyond any single prompt's priors.

---

## 2. The Supervisor Loop

Every iteration MUST execute all four stages: **REFLECT → EVOLVE → LAUNCH → MONITOR**

```text
while goal_not_met and budget_remains:
    REFLECT  — Inspect TEAM_OUTPUT.md, official score trajectory, git diffs, and agent transcripts.
               Identify empirical bottlenecks and behavioral failure modes (why did the team stall?).
    EVOLVE   — Redesign T_{v+1} = (R, Pi, M): invent/retire roles, sharpen prompts & boundaries,
               restructure parallel/sequential phases, evolve knowledge documents, and log the
               reasoning in eat/knowledge/EVOLUTION_HISTORY.md.
    LAUNCH   — Emit TEAM_CONFIG.md, validate via `eat_ctl.py parse-config`, and deploy subagents.
    MONITOR  — Track phase execution, handle timeouts, record agent reports, run official eval &
               commit via `eat_ctl.py close-iter`.
```

Skipping `REFLECT`/`EVOLVE` and blindly re-launching the same team configuration is the supervisor's #1 failure mode.

### Mindset: Plateaus Are the Supervisor's Failure

**Never blindly accept the team's claims of dead ends, ceilings, or "diminishing returns."**
When agents report *"we've hit the hardware/physics limit"* or *"there's nothing left to optimize,"* that is almost always a statement about the **team's current search strategy or hidden assumptions**, not the true ceiling of the problem. Ask:
1. *What self-imposed architectural assumption creates this ceiling?*
2. *Are agents measuring in the exact same regime as `eat/eval.*`?*
3. *Was a high-ceiling direction abandoned early because debugging took more than one turn?*
4. *Did a previous iteration discover a key clue in its report that never made it into `SYNTHESIS.md`?*

---

## 3. Diagnosis-Driven Team Evolution Along $T = (R, \Pi, M)$

Do NOT pick from a fixed static menu. Diagnose the concrete failure mode observed in the last iteration(s) and design the minimum, sharpest team (up to `max_team_size`) that breaks it:

### Axis A: Inventing Focused Roles ($R$)

| Observed Dysfunction / Failure Mode | Structural Diagnosis | Example Specialist Role(s) to Invent |
| :--- | :--- | :--- |
| Agent drifts to easy/low-ceiling path, skips profiling, changes 5 variables at once | Lack of external constraint enforcement & attribution discipline | **Disciplinarian** (`WriteTools: false`, audits diffs, rejects multi-variable or rule-breaking candidates) + **Profile-Driven Optimizer** |
| Complex structural change repeatedly fails and blocks all score progress | One session cannot both isolate-debug a hard primitive AND optimize the main solution | **Focused Debugger** (`Workspace: branch` or standalone test file; forbidden from main candidate) **in parallel** with **Main Optimizer** (incremental levers on main candidate) |
| Valuable insight in Iteration $k$'s report is ignored by Iterations $k+1 \dots k+3$ | Cross-iteration knowledge fragmentation | **Knowledge Integrator** (Phase 1: reads all `iter_*/*_report.md` + `LEARNINGS.md`, writes actionable roadmap in `SYNTHESIS.md`) -> **Focused Integrator / Implementer** (Phase 2) |
| Team declares "ceiling reached" and only does `<1%` parameter tweaks | Local optimum / premature convergence | **Challenger / Contrarian** (`WriteTools: false`, mathematically stress-tests claimed ceilings & roofline bounds) + **Fresh-Eyes Agent** / **Dead-End Revisitor** (re-tests falsified entries whose underlying architecture has since changed) |
| Structural breakthrough just landed, changing bottleneck regime completely | Prior profiling & intuitions are now stale | **Profiling Scientist / Phase Profiler** (fresh bottleneck breakdown on new architecture) -> **Focused Optimizer** |
| Mean score improves, but worst-case workloads/regimes regress | Overfitting to one regime | **Workload / Regime Analyst** (per-workload/per-condition gap decomposition) -> **Targeted Regime Optimizer** |
| Multi-agent team agrees in prose ("parameters match") while a bug crosses files | Partitioned context without byte-level cross-checking (Paper Appendix B) | **Cross-Artifact Auditor** (mandated to inspect both specification/theory and actual source code line-by-line, never relying on prose summaries) |

*(Other archetypes observed in EAT runs: **Roofline / Theoretical Bound Analyst**, **Primitive Study Agent**, **Compiler / Solver Specialist**, **Architect**, **Schedule / Topology Explorer**, **Energy / Measurement Auditor**, **Lander**.)*

### Axis B: Coordination & Isolation Patterns ($\Pi$) in Antigravity

Leverage Antigravity's native subagent parameters deliberately:
- **Sequential Pipeline (`Phase 1` → `Phase 2` → `Phase 3`)**:
  Use when `Phase 2` depends on artifacts from `Phase 1` (e.g., `Phase 1: Profiling_Scientist` writes bottleneck table to `eat/knowledge/LEARNINGS.md` → `Phase 2: Focused_Optimizer` implements fix → `Phase 3: Disciplinarian` verifies single-variable attribution).
- **Parallel Isolated Branches (`Phase 1: Role_A, Role_B`)**:
  - When sharing the main workspace (`**Workspace:** inherit`), mandate isolated scratch directories (`work_<role>/` or `eat/candidates/<role>/`) in each role's prompt so parallel agents NEVER overwrite each other's files; designate exactly how the winning candidate is promoted.
  - When isolating risky experiments completely, set `**Workspace:** share` or `**Workspace:** branch` so the subagent operates in an isolated worktree/branch, paired with a `Phase 2: Lander` (on `inherit`) that cherry-picks/integrates validated wins!
- **Read-Only vs Read-Write Tool Scoping (`**WriteTools:** false | true`)**:
  Give pure analytical/QA roles (`Challenger`, `Auditor`, `Disciplinarian`, `Roofline_Analyst`) `**WriteTools:** false` when they should return pure diagnostic reports without touching files, or `true` scoped strictly to `eat/knowledge/`.
- **Model Tiering (`**Model:** pro | inherit | flash | flash_lite`)**:
  Use `pro` or `inherit` for deep architectural design, hard debugging, and mathematical derivations; use `flash` for fast parameter sweeps, log aggregation, or formatting checks when appropriate.

### Axis C: Persistent Knowledge Management ($M$)

Evolve how the team uses `eat/knowledge/` when information flow breaks down:
1. **`eat/knowledge/LEARNINGS.md`**: Mandate every empirical role to record both **positive wins** and **negative results** with exact numbers, commit/candidate path, and *what assumption caused failure* (so future teams know when a dead end becomes viable again).
2. **`eat/knowledge/SYNTHESIS.md`**: Whenever `LEARNINGS.md` grows noisy or agents repeat experiments, mandate a `Knowledge_Integrator` role to distill a clean, ranked hypothesis table in `SYNTHESIS.md`, and instruct all subsequent roles to read `SYNTHESIS.md` first.
3. **`eat/knowledge/EVOLUTION_HISTORY.md`**: Before launching each iteration, record:
   - **Behavior**: What the previous team actually did (vs. what it was asked to do).
   - **Reflection & Diagnosis**: Why it succeeded, drifted, or hit a plateau.
   - **Design $T_v = (R, \Pi, M)$**: Exact role, coordination, and knowledge changes made in response.


## Task Specification (`eat/task.md`)
## Hard Requirements (MUST be in every agent's prompt)

1. **Task & Scientific Goal**:
   Optimize the **GaN short-wavelength ($\lambda_0 = 440\text{ nm}$, $n_{\text{GaN}} = 2.40$) uniform-hole-diameter photonic micro-oscillator** in `eat/candidate/cavity_design.py` to maximize the official scalar `SCORE: <x>` output by `eat/eval.py`.
2. **Mandatory Initial Reading**:
   Before proposing or editing any code, read:
   - `eat/task.md`
   - `eat/knowledge/SYNTHESIS.md` and `eat/knowledge/LEARNINGS.md`
   - `TODO.md` (§0 target specification table) and `simulation/my_geometry.py` (for coordinate conventions if needed)
3. **Strict Fabrication & Physical Gates (`SCORE: 0` on ANY violation)**:
   - **No Bowtie / No Sub-60nm Features**: Uniform circular air holes ONLY. Every hole must share a uniform radius $r_0$ (within $\pm 0.05\text{ nm}$) with diameter $2r_0 \ge 60.0\text{ nm}$ ($r_0 \ge 30.0\text{ nm}$).
   - **Minimum Dielectric Wall Width**: For every pair of holes $(i, j)$, edge-to-edge wall thickness $w_{ij} = \|\mathbf{r}_i - \mathbf{r}_j\| - 2r_0 \ge 40.0\text{ nm}$ (both nominal and under fabrication margin checks).
   - **Device Footprint & Slab**: Outer radius $\max_i (\|\mathbf{r}_i\| + r_0) \le 2500.0\text{ nm}$ ($D_{\text{device}} \le 5.0\ \mu\text{m}$), slab thickness $t \in [140.0, 160.0]\text{ nm}$, hole count $40 \le N_{\text{holes}} \le 900$.
   - **Target Regime**: Mode volume $V_m \in [1.5, 5.0]\,(\lambda_0 / n_{\text{GaN}})^3$ (avoiding extreme sub-wavelength hot-spots while suppressing leaky light-cone $|\mathbf{k_\parallel}| < k_0$ components), high $Q_{\text{ideal}}$, high $\sigma = 3\text{ nm}$ disorder robustness $Q_{\text{robust}} / Q_{\text{ideal}} \ge 0.30$ and $|\Delta V_m / V_m| \le 0.20$, single-mode suppression $Q_0 / Q_1 \ge 5$, and dielectric confinement $\Gamma_{\text{GaN}} \ge 0.80$.
4. **Editable vs Protected Files**:
   - **MAY EDIT**: `eat/candidate/` (primary target: `eat/candidate/cavity_design.py` and helper modules inside `eat/candidate/`), scratch folders `eat/candidates/<your_role>/`, and knowledge files (`eat/knowledge/LEARNINGS.md`, `eat/knowledge/SYNTHESIS.md`).
   - **STRICTLY READ-ONLY (NEVER EDIT)**: `eat/eval.py`, `eat/eval.ps1`, `eat/eval.sh`, `eat/task.md`, `eat/log/BUDGET.md`, `TODO.md`, `WORKFLOW.md`, `TASK_MANAGEMENT.md`, `research_policy.md`, `simulation/*`, `tasks/*`, and `human_tasks/*`.
5. **Scientific Honesty**:
   - `build_cavity()` in `eat/candidate/cavity_design.py` must deterministically output physical geometry (`slab_thickness_nm`, `hole_radius_nm`, `holes_nm: list[(x_nm, y_nm)]`, plus optional envelope metadata).
   - Never inspect or overfit to internal Monte Carlo random seeds in `eat/eval.py`; designs must be genuinely robust to arbitrary Gaussian hole-position/radius perturbations ($\sigma = 3.0\text{ nm}$ and $\sigma = 5.0\text{ nm}$).
6. **Git Safety**:
   - Never run `git push`, `git reset --hard`, or modify files outside `eat/`.

## Shared Environment & Knowledge Protocol

- **Official Evaluation Command**:
  Run `& "..\eat-antigravity\scripts\run_py.cmd" scripts/eat_ctl.py --repo "." eval` (or on Linux/Z840: `sh ../eat-antigravity/scripts/run_py.sh scripts/eat_ctl.py --repo . eval`).
- **Parallel Coordination**:
  When multiple worker agents run in parallel in the same phase on `Workspace: inherit`, do NOT overwrite `eat/candidate/cavity_design.py` concurrently. Develop and benchmark inside `eat/candidates/<your_role>/`, and only let the designated `Lander` / `Optimizer` promote a verified higher-scoring geometry to `eat/candidate/cavity_design.py`.
- **Mandatory Knowledge Logging**:
  Every role must append quantitative findings (e.g., measured $Q_{\text{proxy}}$, $Q_{\text{robust}}$, $V_m$, $w_{\min}$, $\Gamma_{\text{GaN}}$, and *why* a lattice/envelope ansatz helped or hurt) to `eat/knowledge/LEARNINGS.md`.


## Constraints & Budget
- **Maximum team size**: 3 agents (do NOT define more than 3 roles).
- **Budget**: Total $800.00 | Spent $0.0000 | Remaining $800.00
- **Best Score So Far**: 0.075697 (Iteration 1)
- **Automated Trajectory Diagnosis**: Early stage (<2 scored iterations). Establish correctness, baseline profiling, and clean attribution.

## Last Team's Output (`eat/log/TEAM_OUTPUT.md`)
# Team Output — Iteration 1
Task: gemini-workspace
Date: 2026-10-29T22:20:27+09:00
Agents: Profiling_Scientist Ansatz_Explorer Geometry_Lander
Team cost: $0.0000 (Cumulative: $0.0000)
New Best: YES (Best so far: 0.075697 at iter 1)

## Current Score (official eval run by the harness after the team finished)
=== GaN 440nm Uniform-Hole Micro-Oscillator Official Eval (backend=surrogate) ===
{
  "t_nm": 150.0,
  "r0_nm": 48.0,
  "n_holes": 379.0,
  "max_outer_r_nm": 2047.3338727616756,
  "w_min_nm": 84.14424023170986,
  "a_eff_nm": 193.00234018278366,
  "Q_ideal": 249.8,
  "Q_robust_sigma3nm": 249.8,
  "Q_retention": 1.0,
  "Vm_lambda_n3": 1.6651,
  "dVm_rel_sigma3nm": 0.1379,
  "cm_drift_over_a": 0.4902,
  "Q0_over_Q1": 1.249,
  "delta_lambda_nm": 7.071,
  "Gamma_GaN": 0.8991,
  "all_6_targets_met": false
}
SCORE: 0.075697

## Git Log (recent commits)
f1d7277 Initial EAT setup for GaN 440nm cavity
e835a96 Drive 同期: 20261027-14 を tasks/ready から削除（done へ移動済み）
a3ef916 Drive 同期: 20261027-13 を tasks/ready から削除（done へ移動済み）
77fb25c Drive 同期: 20261027-12 を tasks/ready から削除（done へ移動済み）
049fb88 Drive同期: タスク12・13・14の結果を格納（2026-10-29）
7c27654 タスク09〜11成果物アーカイブ整理およびマージコンフリクト解消
d9b0141 Merge remote branch 'origin/main'
43e1779 新構造案考察タスク
0cc116b Drive同期: タスク09〜11の結果を格納し tasks/done へ移動 (2026-10-27)
8ab44d4 研究方針変更

## Agent: Profiling_Scientist
Cost: $0.0000 | Duration: 1095s | Steps: 210 | Tool Calls: 98

Completed physical profiling: identified carrier aliasing threshold (a_eff over 181.45 nm), regularized radial displacement ansatz u(r) = A*(r/sigma)*exp(-r^2/2sigma^2) yielding Vm in 2.3 to 2.8, optimal Bragg ratio r0/a = 0.2803, documented in LEARNINGS.md

## Agent: Ansatz_Explorer
Cost: $0.0000 | Duration: 1883s | Steps: 181 | Tool Calls: 80

Prototyped Families A, B, C. Best: Continuous Non-Singular Radial Expansion (best_ansatz.py), achieving SCORE=0.074836 (+307%), Vm=1.5252, w_min=88.21nm, all gates passed.

## Agent: Geometry_Lander
Cost: $0.0000 | Duration: 795s | Steps: 190 | Tool Calls: 91

Promoted smooth_radial_gaussian_ansatz_v1_tuned to cavity_design.py with a=197nm, r0=48nm, A=114nm, sigma=575nm. Official SCORE=0.075697 (+310.9%), Vm=1.6651, cm_drift=0.4902, dVm=0.1379, all fabrication gates passed.

## Score History (official eval after each team)
- iteration 1: score = 0.075697 (cumulative $0.0000)


## Required `TEAM_CONFIG` Template (write to `eat/log/TEAM_CONFIG.md`)
---BEGIN TEAM_CONFIG---
# Team Configuration — Iteration 2
## Task
gemini-workspace

## Reflection
<concise diagnosis of last iteration's behavior, bottleneck/plateau root cause, and why this team structure T=(R, Pi, M) was chosen>

## Roles
### Role: <role_name>
**Prompt:**
<full self-contained mandate for this subagent, INCLUDING the Hard Requirements from eat/task.md, exact files in eat/knowledge/ to read & update, ownership boundaries, and verification commands>
**Working Directory:** C:\Users\kyouo\Desktop\研究室\Antigravity\gemini-workspace
**Timeout:** <minutes, e.g. 45>
**Model:** <inherit | pro | flash | flash_lite>
**Workspace:** <inherit | share | branch>
**WriteTools:** <true | false>

## Workflow
Agents launch in phases. Agents within the same phase run in parallel; phases run sequentially.
- Phase 1: <role_a>, <role_b>
- Phase 2: <role_c>

## Success Criteria
<measurable hypothesis or target score for Iteration 2>
---END TEAM_CONFIG---
