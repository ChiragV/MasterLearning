"""Git lab: watch .git/ change at every step, then make a mess and recover.

Runs in a throwaway repo at Git/lab_repo/ (reset every run; git-ignored).
Covers plan.md's Git section live: add -> blob+index, commit -> trees+commit+ref,
branch -> one ref file, worktree -> test a branch in a second folder untouched main,
merge (fast-forward and true merge with conflict), push shape (local bare remote),
then messes: secret committed, branch deleted — both recovered.
Run: .venv/bin/python Git/git_lab.py
"""
from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
LAB = HERE / "lab_repo"
WT = HERE / "lab_wt_test"
BARE = HERE / "lab_remote.git"


def sh(cmd: list[str], cwd: Path = LAB, check: bool = True) -> str:
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
    out = (r.stdout + r.stderr).strip()
    print(f"[git] $ {' '.join(str(c) for c in cmd)}\n{out[:500]}")
    if check and r.returncode != 0:
        raise RuntimeError(f"command failed: {cmd}: {out}")
    return out


def snapshot(label: str) -> None:
    objs = sum(1 for _ in (LAB / ".git/objects").rglob("*") if _.is_file()) if (LAB / ".git").exists() else 0
    refs = sorted(p.name for p in (LAB / ".git/refs/heads").glob("*")) if (LAB / ".git/refs/heads").exists() else []
    print(f"[git] SNAPSHOT {label}: object-files={objs} branches={refs} "
          f"HEAD={sh(['git', 'rev-parse', '--abbrev-ref', 'HEAD'], check=False).splitlines()[-1] if refs else '?'}")


def write(path: Path, text: str) -> None:
    path.write_text(text)
    try:
        shown = path.relative_to(HERE)
    except ValueError:
        shown = path
    print(f"[git] wrote {shown} ({len(text)} chars)")


def main() -> None:
    for d in (LAB, WT, BARE):
        if d.exists():
            shutil.rmtree(d)
    LAB.mkdir(parents=True)
    sh(["git", "init", "-b", "main"])
    sh(["git", "config", "user.name", "Lab"])
    sh(["git", "config", "user.email", "lab@example.com"])
    snapshot("after init (.git skeleton only)")

    write(LAB / "app.py", 'def answer():\n    return 42\n')
    sh(["git", "status", "--short"])
    sh(["git", "add", "app.py"])
    print("[git] after add: index row + new blob object")
    sh(["git", "ls-files", "-s"])
    sh(["git", "hash-object", "app.py"])
    snapshot("after add")

    sh(["git", "commit", "-m", "add answer()"])
    print("[git] after commit: commit object points at a tree; branch ref moved")
    sh(["git", "cat-file", "-p", "HEAD"])
    sh(["git", "ls-tree", "-r", "HEAD"])
    snapshot("after commit")

    print("\n== branch + worktree: test the branch without touching main's folder ==")
    sh(["git", "branch", "feature"])
    sh(["git", "worktree", "add", WT, "feature"])
    write(WT / "app.py", 'def answer():\n    return 43\n')
    write(WT / "test_app.py", "from app import answer\nassert answer() == 43\nprint('worktree test PASS')\n")
    r = subprocess.run(["python3", "test_app.py"], cwd=WT, capture_output=True, text=True)
    print(f"[git] worktree test run: {r.stdout.strip() or r.stderr.strip()}")
    sh(["git", "add", "-A"], cwd=WT)
    sh(["git", "commit", "-m", "feature: answer 43"], cwd=WT)
    sh(["git", "worktree", "remove", WT])
    print("[git] worktree removed; main folder still has answer()=42 until merge:")
    print(f"[git] main app.py now: {(LAB / 'app.py').read_text().strip()!r}")

    print("\n== merge feature (fast-forward: main ref just moves) ==")
    sh(["git", "merge", "feature"])
    snapshot("after fast-forward merge")

    print("\n== diverged merge with conflict ==")
    sh(["git", "checkout", "-b", "side"])
    write(LAB / "app.py", 'def answer():\n    return 200\n')
    sh(["git", "commit", "-qam", "side: answer 200"])
    sh(["git", "checkout", "main"])
    write(LAB / "app.py", 'def answer():\n    return 100\n')
    sh(["git", "commit", "-qam", "main: answer 100"])
    print("[git] main and side have now diverged from the same parent — merge must conflict")
    r = subprocess.run(["git", "merge", "side"], cwd=LAB, capture_output=True, text=True)
    print(f"[git] merge side -> rc={r.returncode}\n{r.stdout}{r.stderr}")
    print(f"[git] conflicted app.py:\n{(LAB / 'app.py').read_text()}")
    print("[git] mess option A: git merge --abort. We resolve instead:")
    write(LAB / "app.py", 'def answer():\n    return 300  # resolved: both wanted a new answer\n')
    sh(["git", "add", "app.py"])
    sh(["git", "commit", "-m", "merge side (resolved)"])
    sh(["git", "log", "--oneline", "--graph", "--all", "-8"])
    sh(["git", "cat-file", "-p", "HEAD"])  # note: merge commit has TWO parents

    print("\n== push shape: local bare remote ==")
    sh(["git", "init", "--bare", str(BARE)], cwd=HERE)
    sh(["git", "remote", "add", "origin", str(BARE)])
    sh(["git", "push", "-u", "origin", "main"])
    print("[git] bare remote refs/heads/main now at same SHA; objects travelled as a pack")

    print("\n== MESS 1: secret committed by mistake ==")
    write(LAB / ".env", "API_KEY=lab-do-not-commit\n")
    sh(["git", "add", ".env"])
    sh(["git", "commit", "-m", "oops secret"])
    print("[git] recover: untrack + gitignore + amend (local-only rewrite)")
    sh(["git", "rm", "--cached", ".env"])
    write(LAB / ".gitignore", ".env\n")
    sh(["git", "add", ".gitignore"])
    sh(["git", "commit", "--amend", "-m", "remove secret (amended)", "--no-edit"], check=False)
    print("[git] note for real repos: once pushed, amend is not enough — rotate the secret")

    print("\n== MESS 2: branch deleted by mistake ==")
    sh(["git", "branch", "-D", "side"])
    sh(["git", "reflog", "-5"])
    side_sha = None
    for line in sh(["git", "reflog", "--format=%H %gs"]).splitlines():
        if "side: answer 200" in line:
            side_sha = line.split()[0]
            break
    print(f"[git] reflog still knows side tip: {side_sha}")
    if side_sha:
        sh(["git", "branch", "side", side_sha])
        print("[git] side branch restored from reflog")

    print("\n[git] lab done. Real repo rule: commit per module level; .venv/.env ignored from day one.")


if __name__ == "__main__":
    main()
