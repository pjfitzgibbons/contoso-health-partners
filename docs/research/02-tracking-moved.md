# Tracking requirements, options survey, and the tracker design → `gh-lanes`

**Moved 2026-10-10** to **<https://github.com/pjfitzgibbons/gh-lanes>**, which is where the tool and
its design now live.

| Was here | Now |
|---|---|
| `docs/research/02-tracking-requirements.md` | [`gh-lanes/docs/requirements.md`](https://github.com/pjfitzgibbons/gh-lanes/blob/main/docs/requirements.md) |
| `docs/research/03-tracking-options-matrix.md` | [`gh-lanes/docs/alternatives-survey.md`](https://github.com/pjfitzgibbons/gh-lanes/blob/main/docs/alternatives-survey.md) |
| `docs/adr/0002-bespoke-tracker-architecture.md` | [`gh-lanes/docs/adr/0001-architecture.md`](https://github.com/pjfitzgibbons/gh-lanes/blob/main/docs/adr/0001-architecture.md) |
| `docs/design/0001-tracker-phase-1.md` | [`gh-lanes/docs/design/0001-phase-1.md`](https://github.com/pjfitzgibbons/gh-lanes/blob/main/docs/design/0001-phase-1.md) |

**Why the split:** GH Lanes is a general-purpose planning layer over GitHub Issues with no Contoso
content, so it has its own repo, its own tests and its own release cycle.

**This project does not use it.** Work is tracked in the Jira project MSS, as
[ADR 0003](../adr/0003-jira-tracking.md) decides. `.tracker/` here holds GH Lanes data for the
GitHub issues and is not the planning record.
