# 42 notes

Rules that apply to 42 subjects. study-coach reads this file on the 42 path, in set up and in finish mode.
Always check the subject itself. When the subject says something different, the subject wins.

## Reading a subject

- Recent subjects have chapters such as: Foreword or Introduction, Common Instructions, AI Instructions, Mandatory part, README requirements, Bonus part, Submission and peer-evaluation. Turn every rule in all of them into checklist items, not only the mandatory chapter.
- Common Instructions usually set rules that are easy to forget: the norm, Makefile rules (`$(NAME)`, `all`, `clean`, `fclean`, `re`, and `bonus` for bonus work), `_bonus` file names, no crash and no leak, how to include a libft.
- Note the subject's version number in `checklist.md`.
- Read the PDF with the Read tool's `pages` option, or with `pdftotext -layout` when it is installed.

## Bonus

- Bonus work is evaluated only if the mandatory part is perfect: complete, and impossible to make fail. If the mandatory part misses any point, the bonus is ignored.
- `checklist.md` lists bonus items in their own `## Bonus` section (IDs `B1`, `B2`, ...), with that rule.
- `plan.md` puts the bonus days after the mandatory checkpoint. Bonus items are the first entries of the cut list.
- **No bonus part** (the subject says so, for example Cloud-1: "It does not include a bonus part"): no bonus section, no bonus days, no bonus rows in the cut list.

## AI chapter

Recent subjects have an "AI Instructions" chapter. It usually requires:

- The README says how AI was used: for which tasks, and which parts are AI-generated.
- The student can explain every line at the defense, AI-generated or not. A student who cannot explain AI-written code fails.

The student writes code together with the agent, so the plan guards understanding instead:

- Each day's Learn part comes before its Build part.
- Each session ends with 3 defense questions about that day's code. The next morning's brief asks them again.
- Each session adds one line to the AI-usage notes in the README.
- The rehearsal includes explaining a file the evaluator picks at random, and a small live change.
- The heaviest cut ("The agent writes the rest alone; ...") turns the remaining days into study days for the agent's files.

## Grading: only the vogsphere repo counts

- The evaluator grades only the content of the vogsphere repo (the assigned Git repository). The GitHub code repo is the work repo.
- Keep every study file out of the vogsphere repo: `subject.pdf`, `checklist.md`, `design.md`, `plan.md`, `evaluation.md` and `CLAUDE.local.md`.
- The subject PDF lives only in the private study repo.
- Double-check file and folder names against the subject before the hand-off.

### Vogsphere hand-off with git archive

Finish mode prints these commands. The student runs them.
`git archive` exports only the tracked files of a commit, so `CLAUDE.local.md` (untracked, listed in `.git/info/exclude`) and other untracked files stay out.
The vogsphere repo is cloned first, so the push works whether it is empty or already holds commits, and it keeps the remote's branch.

```bash
cd {{CODE_REPO_PATH}}
git status --short
git log -1 --oneline
git clone {{VOGSPHERE_URL}} {{HANDOFF_DIR}}
git archive --format=tar HEAD | tar -x -C {{HANDOFF_DIR}}
cd {{HANDOFF_DIR}}
ls -la
git add -A
git status --short
git commit -m "{{PROJECT}}"
git push origin HEAD
```

- The first `git status --short` (in the code repo) must print nothing. Otherwise, commit or drop the changes first: `git archive HEAD` exports only committed work.
- `git log -1 --oneline` must show the last commit. A repo with no commits has nothing to hand off.
- `{{HANDOFF_DIR}}` is a folder that does not exist yet, outside the code repo, for example `~/vogsphere/{{PROJECT}}`. `git clone` creates it.
- `ls -la` must show no study files and no `CLAUDE.local.md`, and names that match the subject.
- The second `git status --short` shows what the commit will change. If the vogsphere repo held an earlier push, files deleted since then are still in the clone: remove them with `git rm` before the commit.
- `git push origin HEAD` pushes the current branch: the remote's branch for a non-empty repo, the local default branch for an empty one.
- `git archive` does not include the content of submodules, and it skips files marked `export-ignore` in `.gitattributes`.
- After the push, clone the vogsphere repo into another temporary folder and run the fresh-clone steps of `evaluation.md` on it.

## Peer evaluation

- The defense is a peer evaluation: another student grades the project with the evaluation sheet.
- The evaluator may ask for a small live change to the project, to check real understanding.
- The subject may set special rules for the defense. Example: Cloud-1 requires the student to log into the cloud account as owner, "Otherwise, the case should be considered as a cheating attempt and the defense will stop."
- study-coach surfaces such rules on Day 1: as a front-loaded blocker in `plan.md`, as a checklist item, and as a step in `evaluation.md`.

## Defense questions

- They come from the checklist's `Verify:` lines. Each Verify line suggests a "show me" question and a "why" question.
- Each day block has 3, about the code written that day. The morning brief asks the previous day's 3 again.
- The rehearsal day asks them again, without notes.
