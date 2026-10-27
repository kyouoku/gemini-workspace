#!/usr/bin/env python3
"""
scripts/preflight_check.py
A-4 Pre-flight 自動検収スクリプト（構文検査 + AST による PyMeep/MPB API ハルシネーション監査）
運用規約: TASK_MANAGEMENT.md §4 Pre-flight チェックリスト
"""
import ast
import py_compile
import sys
from pathlib import Path

# PyMeep / MPB で LLM がハルシネーションを起こしやすい禁止属性・メソッド名
FORBIDDEN_ATTRS = {
    "error": "Meep Harminv Mode object uses '.err', NOT '.error' (raises AttributeError).",
    "last_source_time": "mp.Simulation has no '.last_source_time()' in Python API; use (2.0 * cutoff / df) + tmax.",
}

def check_file(py_path: Path) -> list[str]:
    errors: list[str] = []
    warnings: list[str] = []

    # 1. py_compile 構文チェック
    try:
        py_compile.compile(str(py_path), doraise=True)
    except py_compile.PyCompileError as e:
        errors.append(f"[SYNTAX] {e}")
        return errors

    src = py_path.read_text(encoding="utf-8")
    tree = ast.parse(src, filename=str(py_path))

    uses_meep = False
    has_am_master = False
    has_results_dir = "RESULTS_DIR" in src or '"results"' in src or "'results'" in src

    for node in ast.walk(tree):
        # import meep の検出
        if isinstance(node, ast.Import):
            for alias in node.names:
                if alias.name == "meep" or alias.name.startswith("meep."):
                    uses_meep = True
        elif isinstance(node, ast.ImportFrom):
            if node.module and (node.module == "meep" or node.module.startswith("meep.")):
                uses_meep = True

        # モジュールトップレベルでの無条件 import scipy の検出 (pmp 環境には scipy 未導入)
        if isinstance(node, ast.Module):
            for stmt in node.body:
                if isinstance(stmt, (ast.Import, ast.ImportFrom)):
                    mod_name = stmt.module if isinstance(stmt, ast.ImportFrom) else stmt.names[0].name
                    if mod_name and mod_name.startswith("scipy"):
                        errors.append(
                            f"[MISSING_PKG] Line {stmt.lineno}: Unconditional 'scipy' import (not installed in pmp env; wrap in try/except with NumPy fallback)."
                        )

        # 属性アクセス検査
        if isinstance(node, ast.Attribute):
            if node.attr in FORBIDDEN_ATTRS:
                errors.append(
                    f"[API_HALLUCINATION] Line {node.lineno}: '.{node.attr}' -> {FORBIDDEN_ATTRS[node.attr]}"
                )
            if node.attr == "show":
                errors.append(f"[GUI_CALL] Line {node.lineno}: 'plt.show()' is forbidden in headless runs.")
            if node.attr == "am_master":
                has_am_master = True

        # sim.run(...) に Harminv が after_sources なしで直接展開されていないか検査
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr == "run":
            for arg in node.args:
                if isinstance(arg, ast.Starred) and isinstance(arg.value, ast.Name):
                    if "harminv" in arg.value.id.lower():
                        errors.append(
                            f"[HARMINV_UNWRAPPED] Line {node.lineno}: '*{arg.value.id}' passed directly to "
                            f"sim.run(); wrap with mp.after_sources(*{arg.value.id})."
                        )

    if uses_meep and not has_am_master:
        errors.append("[MPI_GUARD] File imports 'meep' but never calls 'mp.am_master()'.")
    if py_path.name == "run.py" and not has_results_dir:
        warnings.append("[RESULTS_DIR] 'results' output directory reference not detected.")

    return errors + [f"(WARN) {w}" for w in warnings]

def main() -> int:
    root = Path(__file__).resolve().parents[1]
    targets = sorted((root / "sim_runs").glob("*/*.py"))
    if len(sys.argv) > 1:
        targets = [Path(p).resolve() for p in sys.argv[1:]]

    total_errors = 0
    print(f"=== Running Pre-flight AST & API Audit on {len(targets)} file(s) ===")
    for py_file in targets:
        rel = py_file.relative_to(root) if py_file.is_relative_to(root) else py_file
        issues = check_file(py_file)
        err_only = [i for i in issues if not i.startswith("(WARN)")]
        if err_only:
            total_errors += len(err_only)
            print(f"[FAIL] {rel}:")
            for issue in issues:
                print(f"  - {issue}")
        else:
            print(f"[PASS] {rel}" + (f" ({len(issues)} warning)" if issues else ""))

    if total_errors > 0:
        print(f"\nAudit FAILED with {total_errors} error(s).")
        return 1
    print("\nAll files PASSED Pre-flight AST & API audit.")
    return 0

if __name__ == "__main__":
    sys.exit(main())

