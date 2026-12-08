# evaluation.md template

study-coach uses this file to write `evaluation.md` in the study repo: the runbook for evaluation day.
It is written on the rehearsal day, or refreshed in finish mode (Mode 3). The structure comes from the Cloud-1 evaluation runbook.

## How to use this template

- Copy everything below the `TEMPLATE START` line into `evaluation.md`.
- Replace every `{{UPPER_SNAKE}}` placeholder. Delete every `<!-- guide: ... -->` comment.
- Every verify step names the checklist item IDs it proves. Together, the steps cover every mandatory item, plus every bonus item that is done.
- Commands are exact and copy-pasteable. Use angle-bracket values such as `<host>` only for values that change on the day, and say where they come from.
- Start long checks first (a full port scan, a long build), then do the short ones while they run.
- **42 path:** the evaluator grades the vogsphere repo, so the fresh clone is of the vogsphere repo, not of the GitHub code repo. Do the hand-off from `42-notes.md` before the evaluation.
- **Free topic:** this file becomes the done-criteria check. See `free-topic.md`.
- No secrets, real IP addresses or account IDs in this file.

<!-- TEMPLATE START -->
# {{PROJECT}} evaluation day

Runbook for running {{PROJECT}} from scratch in front of the evaluator.
Full requirement checks: [`checklist.md`](checklist.md). Defense questions: the day blocks in [`plan.md`](plan.md).

## Before the evaluation

- [ ] The vogsphere repo holds the final code. Clone it into a temporary folder and check the file list: names match the subject, and there are no study files and no `CLAUDE.local.md`.
- [ ] {{PREPARATION_STEP}}
<!-- guide: logins and passwords at hand (password manager), tools installed, a fallback prepared in advance, devices charged. -->
- [ ] Re-read the README, its AI-usage part, and the defense questions in `plan.md`.

## Live run

1. [ ] **{{EVALUATOR_RULE}}**
   <!-- guide: the subject's special rule for the defense, for example an owner login to a cloud account. Delete this step when there is none. -->
2. [ ] **Fresh clone** of the graded repo, to prove that everything is in it:
   ```bash
   git clone {{VOGSPHERE_URL}} {{PROJECT}}-eval
   cd {{PROJECT}}-eval
   ```
3. [ ] **Build or deploy** from the clone, with nothing done by hand:
   ```bash
   {{BUILD_OR_DEPLOY_COMMAND}}
   ```
4. [ ] **Verify** each checklist item:
   - [ ] {{CHECK_COMMAND}}: {{EXPECTED_RESULT}} ({{ITEM_IDS}})
   <!-- guide: one line per check, taken from the Verify lines of checklist.md. Group close checks on one line. -->
5. [ ] **Defense:** explain any file the evaluator picks, make the small live change they may ask for, and show the README's AI-usage part ({{ITEM_IDS}}).

## Bonus

<!-- guide: only the bonus items that are done. Shown only after every mandatory step has passed. Delete this section when there is no bonus part or no bonus item is done. -->

- [ ] {{BONUS_CHECK}}: {{EXPECTED_RESULT}} ({{BONUS_ITEM_IDS}})

## Cleanup

- [ ] {{CLEANUP_STEP}}
<!-- guide: stop or delete what the run created (containers, cloud instances, temporary folders, test accounts), and confirm it with a command, for example `docker ps -a` shows nothing. -->

## If the evaluator provides {{THING}}

<!-- guide: optional. What changes when the evaluator brings their own machine, server or input files. Delete otherwise. -->

Same steps from step {{N}} on, with this change: {{DIFFERENCE}}.
