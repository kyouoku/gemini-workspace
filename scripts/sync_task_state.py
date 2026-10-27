#!/usr/bin/env python3
"""
scripts/sync_task_state.py
タスク振り分け時の提出用フォルダ自動作成および成果品検知時のタスク状態・TODO自動同期スクリプト
運用規約: TASK_MANAGEMENT.md §4, FLAG_MANAGEMENT.md §3
"""
from datetime import datetime
from pathlib import Path
import re
import shutil
import sys

def get_jst_now_str() -> str:
    now = datetime.now()
    return now.strftime("%Y-%m-%d %H:%M JST")

def get_today_log_path(root: Path) -> Path:
    now = datetime.now()
    log_dir = root / "logs"
    log_dir.mkdir(parents=True, exist_ok=True)
    return log_dir / f"{now.strftime('%Y-%m-%d')}.md"

def ensure_submission_folders(root: Path) -> list:
    """
    tasks/ および human_tasks/ 配下の全タスクに対して、
    outputs/<タスク名>/ が存在しなければ .gitkeep つきで自動作成する。
    """
    created = []
    task_dirs = [
        root / "tasks" / "ready",
        root / "tasks" / "doing",
        root / "tasks" / "done",
        root / "human_tasks" / "ready",
        root / "human_tasks" / "doing",
        root / "human_tasks" / "done",
    ]
    for td in task_dirs:
        if not td.exists():
            continue
        for yf in td.glob("*.yaml"):
            task_id = yf.stem
            out_dir = root / "outputs" / task_id
            if not out_dir.exists():
                out_dir.mkdir(parents=True, exist_ok=True)
                (out_dir / ".gitkeep").touch()
                created.append(task_id)
            elif not any(out_dir.iterdir()):
                (out_dir / ".gitkeep").touch()
    return created

def get_deliverables(out_dir: Path) -> list:
    """
    outputs/<タスク名>/ 配下に .gitkeep 以外の成果品ファイルが存在するか判定。
    存在すればそのファイル名リストを返す。
    """
    if not out_dir.exists():
        return []
    deliverables = [f.name for f in out_dir.iterdir() if f.is_file() and f.name != ".gitkeep"]
    subdirs = [d.name for d in out_dir.iterdir() if d.is_dir() and d.name != "__pycache__"]
    return sorted(deliverables + subdirs)

def update_human_task_yaml(yaml_path: Path, task_id: str, now_str: str) -> str:
    txt = yaml_path.read_text(encoding="utf-8")
    txt = re.sub(r"^status:\s*.*$", "status: completed", txt, flags=re.MULTILINE)
    if re.search(r"^assignee:\s*$", txt, flags=re.MULTILINE):
        txt = re.sub(r"^assignee:\s*$", "assignee: user", txt, flags=re.MULTILINE)
    if re.search(r"^completed_at:\s*.*$", txt, flags=re.MULTILINE):
        txt = re.sub(r"^completed_at:\s*.*$", f"completed_at: {now_str}", txt, flags=re.MULTILINE)
    else:
        txt += f"\ncompleted_at: {now_str}\n"
    if re.search(r"^outputs:\s*.*$", txt, flags=re.MULTILINE):
        txt = re.sub(r"^outputs:\s*.*$", f"outputs: outputs/{task_id}/", txt, flags=re.MULTILINE)
    else:
        txt += f"outputs: outputs/{task_id}/\n"
    return txt

def update_gemini_task_yaml(yaml_path: Path, task_id: str, now_str: str) -> str:
    txt = yaml_path.read_text(encoding="utf-8")
    txt = re.sub(r"^status:\s*.*$", "status: completed", txt, flags=re.MULTILINE)
    if re.search(r"^completed_at:\s*.*$", txt, flags=re.MULTILINE):
        txt = re.sub(r"^completed_at:\s*.*$", f"completed_at: {now_str}", txt, flags=re.MULTILINE)
    if re.search(r"^outputs:\s*.*$", txt, flags=re.MULTILINE):
        txt = re.sub(r"^outputs:\s*.*$", f"outputs: outputs/{task_id}/", txt, flags=re.MULTILINE)
    return txt

def update_todo_file(root: Path, completed_tasks: list, now_str: str) -> bool:
    todo_path = root / "TODO.md"
    if not todo_path.exists():
        return False
    todo_txt = todo_path.read_text(encoding="utf-8")
    modified = False

    lines = todo_txt.splitlines(keepends=True)
    new_lines = []
    for line in lines:
        if line.startswith("|") and "`[ID:" in line:
            updated_line = line
            for tid in completed_tasks:
                if f"`{tid}`" in line:
                    # 人間タスクの場合: H:計算 を完了にする
                    if "human" in tid:
                        updated_line = updated_line.replace("- [ ] `H:計算`", "- [x] `H:計算`")
                        updated_line = updated_line.replace("- [~] `H:計算`", "- [x] `H:計算`")
                        # 備考欄更新
                        parts = updated_line.split("|")
                        if len(parts) >= 7:
                            parts[5] = f" 🟪 **A5:正本昇格待ち**<br>成果品確認済 (`outputs/{tid}/`) "
                            updated_line = "|".join(parts)
                    # ミュータスクの場合: G:生成 を完了にする
                    else:
                        updated_line = updated_line.replace("- [ ] `G:生成`", "- [x] `G:生成`")
                        updated_line = updated_line.replace("- [~] `G:生成`", "- [x] `G:生成`")
            if updated_line != line:
                modified = True
            new_lines.append(updated_line)
        else:
            new_lines.append(line)

    todo_txt = "".join(new_lines)

    # ダッシュボードサマリー集計 (Table 1)
    p0_match = re.search(r"<!-- TODO-LIST-P0-START -->(.*?)<!-- TODO-LIST-P0-END -->", todo_txt, re.DOTALL)
    if p0_match:
        p0_block = p0_match.group(1)
        p0_h_done = len(re.findall(r"-\s*\[x\]\s*`H:計算`", p0_block))
        p0_badge = "🟩 **A4検収・配備済 ➔ H:計算実行待ち**" if p0_h_done == 0 else (
            "🟪 **H計算完了 ➔ A5正本昇格待ち**" if p0_h_done == 4 else f"🟦 **H:計算進行中 ({p0_h_done}/4)**"
        )
        p0_val = f"**{p0_h_done} / 4**" if p0_h_done == 4 else f"{p0_h_done} / 4"
        todo_txt = re.sub(
            r"(\|\s*\*\*P0 \(直近・最優先\)\*\*\s*\|.*?\|\s*)\d+ / 4(\s*\|\s*\*\*0 / 4\*\*\s*\|\s*)(?:[^\n|]+)(\s*\|)",
            rf"\g<1>{p0_val}\g<2>{p0_badge}\g<3>",
            todo_txt
        )

    p1_match = re.search(r"<!-- TODO-LIST-P1-START -->(.*?)<!-- TODO-LIST-P1-END -->", todo_txt, re.DOTALL)
    if p1_match:
        p1_block = p1_match.group(1)
        p1_h_done = len(re.findall(r"-\s*\[x\]\s*`H:計算`", p1_block))
        p1_badge = "🟩 **A4検収・配備済 ➔ H:計算実行待ち**" if p1_h_done == 0 else (
            "🟪 **H計算完了 ➔ A5正本昇格待ち**" if p1_h_done == 4 else f"🟦 **H:計算進行中 ({p1_h_done}/4)**"
        )
        p1_val = f"**{p1_h_done} / 4**" if p1_h_done == 4 else f"{p1_h_done} / 4"
        todo_txt = re.sub(
            r"(\|\s*\*\*P1 \(短期\)\*\*\s*\|.*?\|\s*)\d+ / 4(\s*\|\s*\*\*0 / 4\*\*\s*\|\s*)(?:[^\n|]+)(\s*\|)",
            rf"\g<1>{p1_val}\g<2>{p1_badge}\g<3>",
            todo_txt
        )

    # 最終更新日時
    todo_txt = re.sub(
        r"> \*\*最終更新\*\*:\s*`[^`]+`",
        f"> **最終更新**: `{now_str}`",
        todo_txt
    )

    todo_path.write_text(todo_txt, encoding="utf-8", newline="\n")
    return modified

def log_completion(root: Path, completed_info: list, now_str: str):
    if not completed_info:
        return
    log_file = get_today_log_path(root)
    log_entry = [
        f"\n## outputs成果品検知・タスク完了自動同期 {now_str}\n",
        "- 自動同期エージェント / `scripts/sync_task_state.py` により実行",
        "- 処理内容:",
    ]
    for tid, target_dir, files in completed_info:
        file_str = ", ".join(files[:5])
        if len(files) > 5:
            file_str += f" 他計{len(files)}件"
        log_entry.append(f"  - `{tid}`: `{target_dir}` へ移動（成果品: {file_str}）")
    log_entry.append("")

    with open(log_file, "a", encoding="utf-8") as f:
        f.write("\n".join(log_entry))

def sync():
    root = Path(__file__).resolve().parents[1]
    now_str = get_jst_now_str()
    print(f"[{now_str}] Starting task state sync...")

    # 1. 提出用空フォルダの存在保証
    created_dirs = ensure_submission_folders(root)
    if created_dirs:
        print(f"Created {len(created_dirs)} missing submission folder(s) in outputs/:")
        for cd in created_dirs:
            print(f"  + outputs/{cd}/")

    # 2. outputs/ の成果品スキャン
    completed_tasks = []
    completed_info = []

    # 2.1 人間タスクの検査 (human_tasks/{ready,doing}/*.yaml)
    for state in ("ready", "doing"):
        h_dir = root / "human_tasks" / state
        if not h_dir.exists():
            continue
        for yf in sorted(h_dir.glob("*.yaml")):
            tid = yf.stem
            out_dir = root / "outputs" / tid
            deliverables = get_deliverables(out_dir)
            # 人間タスクは summary.csv または result.yaml が存在する場合に完了とみなす
            if deliverables and any(f in deliverables for f in ("summary.csv", "result.yaml")):
                print(f"Deliverables found for human task '{tid}': {deliverables}")
                new_yaml_txt = update_human_task_yaml(yf, tid, now_str)
                dst_yf = root / "human_tasks" / "done" / yf.name
                dst_yf.write_text(new_yaml_txt, encoding="utf-8", newline="\n")
                yf.unlink()
                completed_tasks.append(tid)
                completed_info.append((tid, "human_tasks/done/", deliverables))
                print(f"  -> Moved to human_tasks/done/{yf.name} (status: completed)")

    # 2.2 ミュータスクの検査 (tasks/{ready,doing}/*.yaml)
    for state in ("ready", "doing"):
        m_dir = root / "tasks" / state
        if not m_dir.exists():
            continue
        for yf in sorted(m_dir.glob("*.yaml")):
            tid = yf.stem
            out_dir = root / "outputs" / tid
            deliverables = get_deliverables(out_dir)
            # ミュータスクは result.yaml またはコード成果品が存在する場合に完了とみなす
            if deliverables and any(f in deliverables for f in ("result.yaml", "run.py", "theory_derivation.md")):
                print(f"Deliverables found for gemini task '{tid}': {deliverables}")
                new_yaml_txt = update_gemini_task_yaml(yf, tid, now_str)
                dst_yf = root / "tasks" / "done" / yf.name
                dst_yf.write_text(new_yaml_txt, encoding="utf-8", newline="\n")
                yf.unlink()
                completed_tasks.append(tid)
                completed_info.append((tid, "tasks/done/", deliverables))
                print(f"  -> Moved to tasks/done/{yf.name} (status: completed)")

    # 3. TODO.md & logs の同期
    if completed_tasks:
        update_todo_file(root, completed_tasks, now_str)
        log_completion(root, completed_info, now_str)
        print(f"Synchronized {len(completed_tasks)} task(s) into TODO.md and logs.")
    else:
        print("No new deliverables to synchronize. Task states are up to date.")

if __name__ == "__main__":
    sync()

