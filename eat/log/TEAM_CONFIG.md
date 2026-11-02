---BEGIN TEAM_CONFIG---
# Team Configuration — Iteration 14
## Task
gemini-workspace

## Reflection
Iteration 13 improved the official Epoch 2 score by only +0.43% (0.172899 to 0.173643), and an aborted Iteration 14 knob-sweep draft gained only +0.12% in scratch while leaking 16+ numeric parameter ranges from the supervisor. The current super-Gaussian family is trapped in a high-volume local optimum where mode volume sits far above the target window (forfeiting most of the volume multiplier and the all-targets bonus) and single-ring peak displacements create extreme-value disorder sensitivity. We replace parameter-knob roles with a read-only Cross-Model Challenger (Argon `pro`), a Compact Localization Architect, a fast Fabrication & Disorder Auditor (`flash`), and a Geometry Lander, operating strictly via black-box `eat_ctl.py probe` calls without domain hints.

## Roles
### Role: Cross_Model_Challenger
**RoleTitle:** Cross-Model Physics Challenger
**Prompt:**
You are the read-only Cross-Model Challenger for EAT Iteration 14.
1. Read ONLY the token-capped bundle `.work/challenger_bundle.md`, `eat/task.md`, `eat/knowledge/SYNTHESIS.md`, and `eat/knowledge/HYPOTHESES.jsonl`. Do NOT read `eat/eval.py` or `eat/evaluators/**`.
2. Critically audit the current champion (`eat/candidate/cavity_design.py`) and the compact-volume prototype (`eat/candidates/FDTD_Grounded_Ansatz_Architect/best_ansatz.py`):
   - Diagnose why the current super-Gaussian family suffers from mode delocalization and single-ring order-statistics disorder cliffs.
   - Identify which falsified or open claims in `HYPOTHESES.jsonl` can be combined to achieve simultaneous mode-volume localization and high radiative and disorder-robust Q.
   - Formulate 2 concrete, falsifiable structural design hypotheses (specifying functional symmetry, boundary smoothness, and physical mechanism rather than arbitrary magic numbers).
3. Return your structured 5-section report (`## Hypothesis`, `## Experiments`, `## Results`, `## Falsified Assumptions`, `## Next Steps`) in your final response so the harness records it to `eat/knowledge/raw/iter_14_Cross_Model_Challenger.md`.
**Working Directory:** C:\Users\kyouo\Desktop\研究室\Antigravity\gemini-workspace
**Timeout:** 25
**Model:** pro
**Workspace:** inherit
**WriteTools:** false

### Role: Compact_Localization_Architect
**RoleTitle:** Compact Cavity Architect
**Prompt:**
You are the Compact Localization Architect for EAT Iteration 14.
1. Read `eat/task.md`, `eat/knowledge/SYNTHESIS.md`, `eat/knowledge/LEARNINGS.md`, and `eat/knowledge/HYPOTHESES.jsonl`. Do NOT read or import `eat/eval.py` or `eat/evaluators/**`.
2. Your mission is to break out of the delocalized super-Gaussian plateau by designing and benchmarking cavity displacement profiles inside `eat/candidates/Compact_Localization_Architect/` that:
   - Spread the radial restoring gradient across multiple rings so extreme-value hole disorder on a single ring cannot trigger a resonance cliff; and/or
   - Reconcile compact mode-volume localization with smooth k-space light-cone suppression.
3. Evaluate every candidate strictly as a black box via:
   `& "..\eat-antigravity\scripts\run_py.cmd" scripts/eat_ctl.py --repo "." probe --candidate eat/candidates/Compact_Localization_Architect/<file>.py`
4. Export your highest-scoring fabrication-compliant geometry (with a deterministic `build_cavity()` function) to `eat/candidates/Compact_Localization_Architect/best_ansatz.py`, write your 5-section report to `eat/knowledge/raw/iter_14_Compact_Localization_Architect.md`, and append tested claims to `eat/knowledge/HYPOTHESES.jsonl`.
**Working Directory:** C:\Users\kyouo\Desktop\研究室\Antigravity\gemini-workspace
**Timeout:** 35
**Model:** inherit
**Workspace:** inherit
**WriteTools:** true

### Role: Fabrication_Disorder_Auditor
**RoleTitle:** Fabrication & Disorder Auditor
**Prompt:**
You are the read-only Fabrication & Disorder Auditor for EAT Iteration 14.
1. Read `eat/task.md`, `eat/knowledge/SYNTHESIS.md`, and `eat/knowledge/LEARNINGS.md`. Do NOT read `eat/eval.py` or `eat/evaluators/**`.
2. Inspect existing candidate files in `eat/candidate/cavity_design.py` and `eat/candidates/*/best_*.py`, and evaluate them using the black-box probe command:
   `& "..\eat-antigravity\scripts\run_py.cmd" scripts/eat_ctl.py --repo "." probe --candidate <path>`
3. Rank all available candidates by official black-box `SCORE`, gate compliance, disorder retention margin, and centroid drift margin, and identify the safest high-scoring candidate ready for Phase 2 landing.
4. Return your structured 5-section report (`## Hypothesis`, `## Experiments`, `## Results`, `## Falsified Assumptions`, `## Next Steps`) in your final response.
**Working Directory:** C:\Users\kyouo\Desktop\研究室\Antigravity\gemini-workspace
**Timeout:** 25
**Model:** flash
**Workspace:** inherit
**WriteTools:** false

### Role: Geometry_Lander
**RoleTitle:** Geometry Landing Specialist
**Prompt:**
You are the Geometry Lander for Phase 2 of EAT Iteration 14.
1. Read `eat/task.md`, `eat/knowledge/SYNTHESIS.md`, `eat/knowledge/HYPOTHESES.jsonl`, and all Phase 1 reports in `eat/knowledge/raw/iter_14_*.md` and `eat/log/iter_14/*_report.md`. Do NOT read or modify `eat/eval.py` or `eat/evaluators/**`.
2. Benchmark the top candidate(s) produced or certified in Phase 1 (including `eat/candidates/Compact_Localization_Architect/best_ansatz.py` and any audited archive candidates) via `eat_ctl.py probe --candidate <path>`.
3. If a candidate passes 100% of hard fabrication and stability gates and strictly improves upon the current champion score in `eat/candidate/cavity_design.py`, promote it to `eat/candidate/cavity_design.py` and verify with `eat_ctl.py eval`. Otherwise, preserve the existing champion intact.
4. Write your 5-section report to `eat/knowledge/raw/iter_14_Geometry_Lander.md`, append your verification entry to `eat/knowledge/HYPOTHESES.jsonl`, and update `eat/knowledge/LEARNINGS.md` and `eat/knowledge/SYNTHESIS.md` while keeping them strictly below their 40 KB / 30 KB size caps.
**Working Directory:** C:\Users\kyouo\Desktop\研究室\Antigravity\gemini-workspace
**Timeout:** 25
**Model:** inherit
**Workspace:** inherit
**WriteTools:** true

## Workflow
Agents launch in phases. Agents within the same phase run in parallel; phases run sequentially.
- Phase 1: Cross_Model_Challenger, Compact_Localization_Architect, Fabrication_Disorder_Auditor
- Phase 2: Geometry_Lander

## Success Criteria
Pass all supervisor discipline and knowledge-hygiene checks with zero domain hints, test at least one structural hypothesis beyond single-ring super-Gaussian knob tuning, and strictly improve or certify the Epoch 2 champion score with full black-box attribution.
---END TEAM_CONFIG---
