# ADR 0003 — Jira project MSS is the tracker

**Status:** accepted 2026-12-08 · **Supersedes:**
[ADR 0001](0001-github-tracking-and-gantt.md)

## Context

The project spans four repos: `ms-security-docs`, `caretasks`, `patient-directory` and
`referral-intake`. It needs one issue list across all of them, with each issue belonging to one
repo. Under ADR 0001 §1, GitHub milestones do not span repositories, so each Act milestone would be
copied into every app repo and kept in sync by hand.

## Decision

Work is tracked in the Jira project
[**MSS**](https://peterfitzgibbons.atlassian.net/browse/MSS), "Contoso Health Partners", a
team-managed Kanban project. GitHub Issues and Projects v2 are not used for tracking.

| What | In MSS |
|---|---|
| The repo an issue belongs to | Component, exactly one per issue, named after the repo |
| Act or Interlude | Fix version, named as in `PLAN.md` |
| Size | `Story point estimate` (`customfield_10016`), on Task, Story, Bug and Sub-task |
| An issue split into parts | Epic, with the parts as its child issues |
| Dependency | "Blocks" issue link |

MSS holds work on the ms-security project itself. Harness and IDE building is not tracked there,
because Orca covers those needs.

## Alternatives considered

- **GitHub Issues with Projects v2** (ADR 0001). Milestones fragment across the four repos.
- **GH Lanes**, the planning layer over GitHub Issues in
  [`gh-lanes`](https://github.com/pjfitzgibbons/gh-lanes). Building a tracker is harness work, which
  this project does not carry.

## Consequences

- An Act is one fix version across all four repos, with nothing to keep in sync.
- `tools/gantt/`, `tools/track/`, `docs/gantt/`, `docs/schedule.md` and `.tracker/` describe the
  GitHub issues, not MSS. They are not a source for current work.

## Not decided here

- Whether the project still needs a Gantt chart, and what would render it from MSS.
- Whether the GitHub-era tools and data listed above are deleted.
