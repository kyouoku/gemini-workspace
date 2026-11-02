# EAT Supervisor Turn — Iteration 12 / 14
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
- **Maximum team size**: 4 agents (do NOT define more than 4 roles).
- **Budget**: Total $800.00 | Spent $0.0000 | Remaining $800.00
- **Best Score So Far**: 0.020392 (Iteration 11)
- **Automated Trajectory Diagnosis**: MICRO-TUNING WARNING: Iteration 11 improved best score by only +0.58% (0.713227 -> 0.717344). Check whether the team is over-tuning a local optimum instead of exploring higher-ceiling structural designs.

## Last Team's Output (`eat/log/TEAM_OUTPUT.md`)
# Team Output — Iteration 11
Task: gemini-workspace
Date: 2026-11-01T22:10:58+09:00
Agents: Orthogonal_Conduit_Architect Bichromatic_Core_Compressor Fabrication_Disciplinarian Geometry_Lander
Team cost: $0.0000 (Cumulative: $0.0000)
New Best: YES (Best so far: 0.717344 at iter 11)

## Current Score (official eval run by the harness after the team finished)
      "Q_ideal": 7649.86,
      "Vm": 2.5986,
      "Q0_over_Q1": 9.345,
      "Gamma": 0.8406,
      "delta_lambda": 5.0276
    },
    "evaluator_e4_gauss_bragg": {
      "Q_ideal": 398.73,
      "Vm": 2.8704,
      "Q0_over_Q1": 1.6201,
      "Gamma": 0.8535,
      "delta_lambda": 2.7325
    },
    "evaluator_e5_multiscattering": {
      "Q_ideal": 120209.38,
      "Vm": 0.6702,
      "Q0_over_Q1": 8.3543,
      "Gamma": 0.9249,
      "delta_lambda": 10.0752
    },
    "evaluator_e6_regression": {
      "Q_ideal": 114027.42,
      "Vm": 4.4742,
      "Q0_over_Q1": 5.5532,
      "Gamma": 0.9047,
      "delta_lambda": 8.6103
    }
  }
}
SCORE: 0.717344

## Git Log (recent commits)
41beb98 iter 10: task=gemini-workspace cost=$0.0000 cumulative=$0.0000 score=0.713227
8daa3f0 iter 9: task=gemini-workspace cost=$0.0000 cumulative=$0.0000 score=0.711413
88abfbf iter 8: task=gemini-workspace cost=$0.0000 cumulative=$0.0000 score=0.703705
0223cf5 iter 7: task=gemini-workspace cost=$0.0000 cumulative=$0.0000 score=0.521314
34ea93b eat: upgrade to Evaluator Suite v2.0 (shift-theorem FT, smooth Tukey gating, MC bugfix) and resume run for Iteration 7
07d4108 iter 6: task=gemini-workspace cost=$0.0000 cumulative=$0.0000 score=0.316381
7498dc3 iter 5: task=gemini-workspace cost=$0.0000 cumulative=$0.0000 score=0.315401
213d193 iter 4: task=gemini-workspace cost=$0.0000 cumulative=$0.0000 score=0.31301
10f62b2 iter 3: task=gemini-workspace cost=$0.0000 cumulative=$0.0000 score=0.279684
84f8f08 eat: add 2026-10-30 run log for evaluator tasks 01-07

## Agent: Orthogonal_Conduit_Architect
Cost: $0.0000 | Duration: 0s | Steps: 0 | Tool Calls: 0

Discovered positive secondary conduit A_out_y +8.20nm stabilizes hole 170 at n_flt 2.4985 certified buffer 0.80nm passes 0.75nm target SCORE 0.717344 Q_ideal 2192.3 w_min 54.84nm

## Agent: Bichromatic_Core_Compressor
Cost: $0.0000 | Duration: 0s | Steps: 0 | Tool Calls: 0

Mapped 25+ two-tier core configs proved single-tier core at A_core 168.50nm sx 538.2nm sy 493.4nm is physical optimum discovered ensemble outlier rejection cliff on Q0/Q1

## Agent: Fabrication_Disciplinarian
Cost: $0.0000 | Duration: 0s | Steps: 0 | Tool Calls: 0

UNANIMOUS PASS on all 6 gates 16-seed MC pass with worst wall 42.13nm passes 40nm gate nominal w_min 54.84nm passes 50nm charter cliff margins pass 0.75nm certified

## Agent: Geometry_Lander
Cost: $0.0000 | Duration: 0s | Steps: 0 | Tool Calls: 0

Promoted dual_axis_orthogonal_conduit_ay820_v1 SCORE 0.717344 Q_ideal 2192.3 Q_robust 2118.9 Q0/Q1 3.658 w_min 54.84nm dual-axis cliff buffers pass 0.75nm target 16-seed MC pass

## Score History (official eval after each team)
- iteration 1: score = 0.075697 (cumulative $0.0000)
- iteration 2: score = 0.079799 (cumulative $0.0000)
- iteration 3: score = 0.279684 (cumulative $0.0000)
- iteration 4: score = 0.31301 (cumulative $0.0000)
- iteration 5: score = 0.315401 (cumulative $0.0000)
- iteration 6: score = 0.316381 (cumulative $0.0000)
- iteration 7: score = 0.521314 (cumulative $0.0000)
- iteration 8: score = 0.703705 (cumulative $0.0000)
- iteration 9: score = 0.711413 (cumulative $0.0000)
- iteration 10: score = 0.713227 (cumulative $0.0000)
- iteration 11: score = 0.717344 (cumulative $0.0000)


## Required `TEAM_CONFIG` Template (write to `eat/log/TEAM_CONFIG.md`)
---BEGIN TEAM_CONFIG---
# Team Configuration — Iteration 12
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
<measurable hypothesis or target score for Iteration 12>
---END TEAM_CONFIG---
