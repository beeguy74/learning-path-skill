# design.md template

study-coach set up (Mode 1) uses this file to write `design.md` in the study repo: the learner profile and the learning design.
The structure comes from the Cloud-1 learning design. The content is new for each project.

## How to use this template

- Copy everything below the `TEMPLATE START` line into `design.md`.
- Replace every `{{UPPER_SNAKE}}` placeholder. Delete every `<!-- guide: ... -->` comment.
- The learner profile comes from the student's answers in set up step 1. Ask for a level per area; never guess one.
- Depth follows the level. A "new" area gets the deepest modules and the most Learn time. A "comfortable" area gets a short refresher on the parts the subject needs.
- Every module lists the checklist item IDs it covers. Every mandatory item is covered by at least one module.
- Decisions are the choices that save time later: stack, structure, tools, what is tried locally first. Each one has a reason.
- Anti-goals are failures even if the project works.
- Keep the file short: about one page, plus the module table.
- **No bonus part:** write no bonus text at all.
- **Free topic:** see `free-topic.md` for what to drop.

Example rows (Cloud-1):

| Area | Level | Depth in the plan |
|---|---|---|
| Docker | Comfortable | Short refresher, Compose specifics only |
| Ansible | New | Deepest: from zero to roles, vault and idempotency |

<!-- TEMPLATE START -->
# {{PROJECT}} learning design

Date: {{WRITTEN_DATE}}. Requirements: [`checklist.md`](checklist.md). Day plan: [`plan.md`](plan.md).

## Intent

Learn everything {{PROJECT}} needs while building it, so the student can explain and defend every line at the evaluation.
<!-- guide: one or two sentences on why this matters for this subject, for example its AI chapter. -->

## Learner profile

| Area | Level | Depth in the plan |
|---|---|---|
| {{AREA}} | {{LEVEL}} | {{DEPTH}} |

<!-- guide: Level is the student's own word (new, some practice, comfortable). Depth says how far the plan goes: "deep, from first principles", "short refresher", "only <specific part>". -->

## Goals

- Pass every mandatory item in `checklist.md`, and explain each one at the defense.
- {{LEARNING_GOAL}}
<!-- guide: 2 to 4 goals. With a bonus part, add: "Bonus items after the mandatory checkpoint; they count only if the mandatory part is perfect." -->

## Non-goals

- {{NON_GOAL}}
<!-- guide: what is deliberately not learned or built: topics the student already knows, tools outside the subject. -->

## Anti-goals

Failure even if the project works:

- Code in the repository that the student cannot explain.
- Study files (`subject.pdf`, `plan.md`, `CLAUDE.local.md`) in the graded repository.
- {{PROJECT_SPECIFIC_ANTI_GOAL}}
<!-- guide: for example secrets in a public repo, a forgotten cloud instance, a forbidden function. -->

## Working mode

- The student writes the code together with the agent, in the code repo.
- Each day's Learn part comes before its Build part.
- Every session ends with that day's 3 defense questions about the code written that day. The next morning's brief asks them again.
- Each session adds one line to the AI-usage notes in the README.

## Decisions

| Topic | Decision | Why |
|---|---|---|
| {{TOPIC}} | {{DECISION}} | {{REASON}} |

## Guardrails
<!-- guide: optional. Keep it for projects with cost or safety risks (cloud resources, shared accounts, real data). Delete the section otherwise. -->

- {{GUARDRAIL}}

## Module outline

Each module has: concepts with official doc links, a small exercise when useful, a milestone in the code repo, the checklist items it covers, and defense questions.

| # | Module | Key concepts | Milestone | Checklist items |
|---|---|---|---|---|
| 1 | {{MODULE}} | {{KEY_CONCEPTS}} | {{MILESTONE}} | {{ITEM_IDS}} |

## Left open

- {{OPEN_QUESTION}} (decided on Day {{N}})
