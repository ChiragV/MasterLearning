# Git — detailed lab: what `.git` contains at every step

**Plain words:** Git stores content-addressed objects (blob/tree/commit/tag) and moves
branch pointers (refs) between them. Everything else is procedure.

**Behind the scenes, the four commands you asked about:**

| Command | What changes inside `.git` | Inspect with |
|---|---|---|
| `git add f` | hashes `f` → new **blob** in `objects/xx/…`; row added to **index** | `git ls-files -s`, `git hash-object f` |
| `git commit` | **tree** objects built from index; **commit** object (tree+parent+message); branch ref file moves; reflog appended | `git cat-file -p HEAD`, `git ls-tree -r HEAD` |
| `git branch x` | one small file `refs/heads/x` containing a SHA — branches are pointers, not copies | `ls .git/refs/heads` |
| `git push` | missing objects sent as one **packfile**; remote ref + local `refs/remotes/origin/…` updated | `git push -v`, `git ls-remote` |

**Worktree (the tree concept):** `git worktree add ../test-wt feature` checks out a
branch into a second folder sharing the same `objects/`, with its own index/HEAD under
`.git/worktrees/`. Run tests there; your main folder never changes. Remove with
`git worktree remove`. Tree objects are the snapshot structure a worktree checks out.

## Files

| File | What |
|---|---|
| `git_lab.py` | Self-running lab in `lab_repo/`: init → add → commit → branch → worktree test → fast-forward merge → conflicted merge → push to bare remote → secret-commit mess + amend → deleted-branch reflog recovery. Prints `.git` snapshots throughout |
| `01_git.ipynb` | Notebook twin of the lab for stepping through interactively |

Run: `.venv/bin/python Git/git_lab.py` (resets `lab_repo/` every run; it is git-ignored).
Full command→`.git`-change table and mess list: `plan.md` Git section.
