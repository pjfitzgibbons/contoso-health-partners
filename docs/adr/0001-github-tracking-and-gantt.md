# ADR 0001 — GitHub issues, milestones, and Gantt rendering

**Status:** superseded by [ADR 0003](0003-jira-tracking.md) · **Supersedes:** the checkbox lists in `PLAN.md` and
`.claude/TODO.md` as the working tracker

## Context

`PLAN.md` carries nine Acts and two Interludes with 50 numbered items, plus roughly 20 open defects
in `.claude/TODO.md`. Checkbox lists in Markdown cannot express dependency, size, or progress over
time, and the project needs a Gantt projection — both to run the work and because the schedule is
itself subject matter for the blog.

## Decision

### 1. Issues live centrally now, and migrate at Act 1

All issues are filed in **`pjfitzgibbons/contoso-health-partners`**, labelled with their eventual
target repo. When `caretasks`, `patient-directory` and `referral-intake` are created in Act 1, the
app-specific issues move to them.

**The cost is known and accepted:** GitHub **milestones do not span repositories.** After the
migration each app repo needs its own copy of every Act milestone it participates in, kept in sync
by hand. Projects v2 *does* span repos, so the project board and the Gantt survive the move intact
— only milestones fragment. The `transfer` operation preserves the issue body, comments and number
reference but **drops the milestone and the project field values**, so a migration script must
re-apply both.

### 2. Milestones are Acts

Eleven milestones, one per Act plus the two Interludes, named to sort lexically:

`Act 0 — The workbench` · `Interlude I — The framework with no instructions` ·
`Act 1 — Get one thing on the internet` · `Act 2 — Three apps, three logins` ·
`Act 3 — The reckoning` · `Interlude II — What a "citation" actually is` ·
`Act 4 — Buy vs build the identity layer` · `Act 5 — Strangle the auth` ·
`Act 6 — Audit, evidence, and data integrity` · `Act 7 — Platform hardening` ·
`Act 8 — Validation and the evidence pack`

A milestone's description is one line plus its ⏸ checkpoint exit criterion. **An Act closes when
its checkpoint is met, not when its issues are all shut** — the checkpoint is the gate, and it is
sometimes stricter than the issue list.

`PLAN.md` keeps the narrative, the 🏛 rationale, and the ⏸ checkpoints. It stops being a task list.

### 3. Custom fields are on the Project, not on the issue

**Correcting the framing in the request:** GitHub issues have no user-defined fields. Projects v2
custom fields are properties of the *project item*, which is the issue's membership in the project.
Consequences we have to live with:

- An issue not added to the project has no points and no dates. Adding to the project is part of
  triage, not optional.
- Field values are invisible in the issue view and in the API's issue payload. They are only
  reachable through the Projects GraphQL API.
- Field values are lost on repo transfer. See §1.

Fields to create on the project:

| Field | Type | Purpose |
|---|---|---|
| `Story Points` | Number | Fibonacci, 1–13. See §4 |
| `Baseline Start` | Date | **Computed by the generator, written back once, then frozen** at the Act's ⏸ checkpoint. Never hand-edited |
| `Baseline Finish` | Date | Computed and frozen with Baseline Start |
| `Actual Start` | Date | Derived from the **first commit on the issue's branch**. Not hand-maintained |
| *(no `Actual Finish` field)* | — | Read straight from the issue's `closedAt`. **No custom field exists**, so there is nothing to drift |
| `Depends On` | Text | Comma-separated issue numbers. **Text, because GitHub has no dependency field at all** — see below |
| `Priority` | Single select | `P0`–`P3`. The ordering tiebreak within an Act. Unset sorts as `P2` |
| `Status` | Single select | Built-in, extended to `Todo` / `In Progress` / `Blocked` / `Icebox` / `Done`. See §7 |

**GitHub has no native issue-dependency relationship.** Sub-issues give parent/child hierarchy
and linked PRs give code association, but there is no blocks / blocked-by, and Projects v2 custom
fields offer only `TEXT`, `NUMBER`, `DATE` and `SINGLE_SELECT` — no relation type. So `Depends On`
is our own text field holding issue numbers, with the consequences that follow: no validation, no
UI, no cycle detection, and GitHub will never warn us about any of it. **The generator must
validate it** — unresolvable numbers, self-references, and above all cycles, since a cycle makes the
topological sort that now drives both ordering and baseline computation undefined. `extract.py`
fails loudly on a cycle rather than emitting a chart that silently picks an arbitrary order.

**`Depends On` is for intra-Act edges only.** The obvious objection is that everything depends on
something — every Act depends on the one before it. True, and that is exactly why it must not be
written down: **milestone order already encodes it.** Acts are sequential by construction, the
renderer sorts by milestone first, and restating that as explicit edges would produce a dense,
cycle-prone list that adds no information and has to be maintained forever.

So the rule is narrow. Record an edge only when **both** hold:

1. Both issues are in the **same Act**, and
2. the order is **not** already implied by milestone order plus issue number

Everything else is inferred. In practice this is rare — of the 22 issues migrated from `TODO.md`,
three edges qualified. If an issue in Act 5 genuinely cannot start until something in Act 3 closes,
that is not a dependency to record, it is a sign the issue is in the wrong Act.

**Three fields are maintained by hand: `Story Points`, `Priority` and `Depends On`** — plus
`Actual Start` temporarily, until its derivation lands. Everything else is
computed or derived. This is deliberate and it is the main lesson taken from the tooling review in
*Alternatives considered*: a schedule baseline is not a feature, it is the discipline of not editing
two columns. Four date fields across fifty items, hand-kept, rot inside a month — so the design
removes the opportunity rather than relying on restraint.

The baseline pair is **stored, not recomputed on render.** A baseline that moves when the estimate
changes is not a baseline. Slip is the gap between the frozen pair and the actual pair, and it means
nothing unless the frozen pair cannot move. So the dates are computed once, written back to the
project, and thereafter treated as read-only by every stage.

**The freeze is an event, not a setting.** It happens per-Act at that Act's ⏸ checkpoint, which
answers a question earlier drafts left open. Before the checkpoint an Act's items have no baseline
and appear on the chart as planned-only; after it, they are committed and every subsequent chart
shows variance against them. Re-freezing an Act is a deliberate re-baseline, recorded in the Act's
milestone description with the reason.

### 4. Fibonacci story points, 1–13 — with 8 and 13 as rejection codes

Scale: **1, 2, 3, 5, 8, 13.** 1 is smallest.

**Anything above 5 must be split.** The consequence, stated plainly because it is easy to miss:
**8 and 13 are therefore never valid sizes for work that gets done.** They exist only as transient
markers meaning *"this has been looked at and is too big to start."* An issue sitting at 8 is not
estimated, it is queued for decomposition. A sprint containing an 8 is a planning error, not an
ambitious sprint.

So the scale has two halves with different meanings:

- **1, 2, 3, 5 — committable.** A real estimate. Work may start.
- **8, 13 — refusal.** Decompose before starting. 13 means *"I cannot yet see the shape of this"*
  and often means the issue is really an Act sub-item that needs its own breakdown.

**Points are shown in the issue title as `[N]`.** One visible place, chosen because a title appears
in every list view, search result, board card and notification, where a line in the body only
appears once you open the issue. The project field stays **authoritative** — the chart needs a
number, and a field is queryable where a title is a string to parse. The title is a mirror of it,
and the lint asserts the two agree, so a points change that skips the retitle fails loudly instead
of quietly disagreeing. The `<!-- sp: N -->` body marker used during the `TODO.md` migration was a
stopgap and has been removed from all issues: two written copies of the same number is one too many.

A split parent carries no `[N]`, because it carries no points.

**Sub-tasks are GitHub native sub-issues**, not Markdown checkboxes. Sub-issues appear as real
items in Projects, so they get their own points and dates and show up in the Gantt; a checkbox does
not. The parent's `Story Points` is left **empty** once it has children — a parent that also
carries points double-counts. Roll-up is the renderer's job.

**And the body still names them.** Every issue body carries a `## Sub-tasks` section listing its
children, as required. This is deliberate redundancy: the sub-issue graph is API-only and invisible
in a plain-text read of the repo, and the body is what survives a transfer, a clone, and a reader
with no GitHub account.

🔧 **Retracted 2026-10-10 — this was wrong.** `gh` **does** wrap sub-issues, verified on the
installed **2.102.0**: `gh issue create --parent <n|url>`, and on `gh issue edit`
`--add-sub-issue`, `--remove-sub-issue`, `--parent`, `--remove-parent`. GraphQL also exposes
`addSubIssue` / `removeSubIssue` / `reprioritizeSubIssue` and `Issue.parent` /
`Issue.subIssues` / `Issue.subIssuesSummary`, so reads are a single query. **No preview header, no
raw GraphQL required.** Limits: **100 sub-issues per parent, 8 levels of nesting.**

### 5. Labels

Milestones carry the Act; labels carry everything orthogonal to it.

- `repo:docs` · `repo:caretasks` · `repo:patient-directory` · `repo:referral-intake` — drives the
  Act 1 migration, and makes the lopsidedness of Acts 0–3 visible
- `kind:defect` · `kind:research` · `kind:build` · `kind:writing` · `kind:config`
- `blocked` — paired with a `Depends On` value, because a label is greppable and a project field is
  not
- `by-design` — **a weakness recorded, not to be fixed.** This is the load-bearing label of the
  whole project. Acts 1–3 produce findings that must survive untouched until Act 5, and an issue
  carrying `by-design` is closed by *documenting* it in the control matrix, never by repairing it
- `verification` — the open verification queue, so `PLAN.md`'s R-rows get real issues (plain ASCII; an emoji in a label name fights every CLI invocation)

### 6. Gantt: three stages, swappable renderer

Mermaid first, and the design assumes it will be replaced. The seam is a **normalised JSON
snapshot** between extraction and rendering:

```
tools/gantt/extract.py        → gantt-snapshot.json  (GraphQL → normalised. Reads only)
tools/gantt/freeze.py         → GitHub project       (snapshot → baseline dates → write-back)
tools/gantt/render_mermaid.py → docs/gantt/*.md      (snapshot → mermaid. No network)
```

Three stages, and the middle one is the only thing in the toolchain that **writes** to GitHub.
Keeping it separate means rendering a chart can never mutate a baseline — a renderer bug cannot
corrupt the record, and `freeze.py` is the single place to audit for "what moved a date." It runs at
a checkpoint, by hand, against one Act at a time.

`freeze.py` computes the baseline from inputs we already keep: milestone order, `Depends On` to
topologically sort within an Act, and `Story Points` ÷ `pointsPerWeek` for duration. It refuses to
write over a non-empty baseline field unless explicitly told to re-baseline.

**Both actual dates are derived, so neither is ever typed.** `Actual Finish` comes from the issue's
`closedAt` — read from the issue itself, with **no custom field at all**, since a field that mirrors
an authoritative value is just a second place for it to be wrong. `Actual Start` comes from the
**first commit on the issue's branch**.

⚠️ **The project's native `Created` / `Updated` / `Closed` fields do not help.** They were announced
as addable project fields and they render in the project UI, but they are **display-only**: absent
from `gh project item-list`, and GraphQL returns no field value for them either — verified 2026-10-10
with `Created` non-null on every issue and still yielding nothing. Read `closedAt` from the issue
instead. Adding them to a view is harmless and makes the board more informative; relying on them
from a script does not work.

🔧 **Implementation status, recorded because the gap was real:** `Actual Finish` derives correctly as
of 2026-10-10. `Actual Start` does **not** — `extract.py` still reads the manual field, so no chart
shows an actual bar yet. Tracked as its own issue; the manual field stays as a fallback until the
branch lookup lands, so it is a stand-in rather than a lie. That makes the
branch-naming convention load-bearing rather than cosmetic: a branch must carry its issue number
(`<kind>/<issue>-<slug>`, e.g. `fix/42-attribution-hook-verbs`) or the item has no start date and
renders with no actual bar. A missing actual bar on the chart is therefore a *naming* defect, which
is a usefully visible failure mode — the chart reports its own data quality.

Branch-first also means the start date is **evidence rather than assertion**: it is a commit
timestamp in git history, not a value someone set. Given where Act 6 is going, preferring a derived
fact over a typed one is the right instinct to practise on our own tooling.

Swapping renderer means writing a second consumer of the snapshot. Nothing in `extract.py` knows
what a bar looks like; nothing in the renderer knows GitHub exists. The snapshot is committed, so
a chart is reproducible from history and diffs are reviewable.

Snapshot contract:

```json
{
  "generated": "2026-10-10T12:00:00Z",
  "pointsPerWeek": 5.0,
  "milestones": [
    { "key": "act-0", "title": "Act 0 — The workbench", "due": null, "order": 0 }
  ],
  "items": [
    {
      "number": 12, "repo": "contoso-health-partners", "title": "Wire the attribution hook",
      "milestone": "act-0", "points": 3, "status": "Done",
      "baselineStart": "2026-10-13", "baselineFinish": "2026-10-15",
      "actualStart": "2026-10-13", "actualFinish": "2026-10-14",
      "dependsOn": [9, 11], "parent": null, "labels": ["repo:docs", "kind:config"]
    }
  ]
}
```

**`pointsPerWeek` is the thing that makes a Gantt possible at all, and it is not in GitHub.** Story
points are a size, not a duration; a chart needs dates. The conversion rate lives in the generator
config, not in a project field, because it is a property of how fast Peter works and not of the
issue. **Peter must set it before the first chart renders** — the value above is a placeholder.

**Per week, not per day, and deliberately so.** This is a side project worked a few hours at a time
and not every day. A daily rate would be a fiction that then needs a second fiction — a working
calendar — to correct it. A weekly rate absorbs the duty cycle into one honest number: *points I
actually complete in a calendar week, including the weeks I don't touch it.*

Duration is therefore **elapsed calendar time**:

```
durationDays = max(1, ceil(points / pointsPerWeek * 7))
```

⚠️ **The renderer must NOT use Mermaid's `excludes weekends`.** With an elapsed-time rate the idle
days are already inside `pointsPerWeek`; excluding weekends on top of that double-counts the
idleness and inflates every bar. The one-day floor exists so a 1-point item still renders as a
visible bar rather than a sliver.

**What this does to the baseline comparison, stated so it is not misread:** slip measured against an
elapsed-time baseline is *calendar* slip. It includes travel, work, and life — not just estimation
error. That is the right measure for "when will this be done," and the wrong one for "how good are
my estimates." If the second question ever matters, it needs recorded effort, which this project
does not collect and should not start collecting.

Two charts, not one. Eleven milestones and ~50 items will not fit a legible single view:

- `docs/gantt/overview.md` — milestones only, one bar per Act
- `docs/gantt/act-N.md` — items within one Act

🔍 **Mermaid `gantt` limitations, to confirm against the current renderer before relying on them:**
it sequences with `after <taskId>` but **draws no dependency arrows**, so `Depends On` affects
*position only* and the reader cannot see why. There is no critical path and no baseline-vs-actual
pairing — showing both means emitting two tasks per issue. If the dependency structure turns out to
be the interesting part, that is the trigger for the second renderer, not a reason to redesign the
fields.

### 7. Icebox means "not scheduled into any Act"

**An issue that is not on the project is a defect, not a backlog state.** Because custom fields live
on the project item (§3), an un-projected issue has no points, no dates and no dependencies — it is
invisible to `extract.py` and absent from every chart. If absence meant "icebox," then deferred work
and accidentally-dropped work would look identical, and you could not tell a decision from a
mistake.

So the project holds **everything**, and deferral is a `Status`:

| `Status` | Meaning |
|---|---|
| `Icebox` | **No milestone.** Not scheduled into any Act or Interlude |
| `Todo` | Scheduled into an Act, sized, not started |
| `In Progress` | `Actual Start` derived from first commit on branch |
| `Blocked` | Flow interrupted; paired with a `Depends On` value |
| `Done` | Closed; `Actual Finish` derived from `closedAt` |

**`Icebox` names a fact rather than asserting a second truth.** It is defined as *milestone is
absent* — which the renderer already filters on structurally, since an item with no milestone has no
section to sit in. Defining it this way means it is **derivable**, consistent with the rule in §3
that facts are derived and not typed. The consequence is the useful part: *"ice this"* now means
*"take it out of the Act,"* a visible action with a visible effect, rather than a quiet flag that
leaves the schedule claiming work nobody intends to do.

The lint therefore checks the **biconditional**, not one direction: a `Status` that disagrees with
milestone absence is a lie either way round, and which way it lies does not matter.

**Option order is the workflow progression**, and it is load-bearing in the UI: option order sets
dropdown order and the left-to-right column order of a board grouped by `Status`. So the list reads
*not scheduled → scheduled → working → stuck → finished*, with `Blocked` before `Done` because flow
is interrupted mid-flight, not after it. An earlier revision of this document appended `Blocked` and
`Icebox` after `Done`, which read as a progression ending in deferral — wrong, and only wrong
because the order carries meaning.

🔍 **Unverified:** that board column order follows option order is corroborated by third-party
sources and matches observed behaviour, but was not confirmed against GitHub's own documentation.
It affects presentation only.

⚠️ **Reordering is a replace, not a move.** `updateProjectV2Field`'s `singleSelectOptions` replaces
the entire option list, and `gh project` has no `field-edit`, so this needs GraphQL. **Existing
options must be passed back with their ids** or they are recreated and every stored value is
orphaned. Verified on 2026-10-10: passing the five ids in a new order preserved all ids and all 23
item values. Do it while few values exist regardless.

### 8. Membership is enforced by a lint, not by automation

§7 says the project holds everything, which is only true if membership is guaranteed. Three
mechanisms were available. **We chose the third, alone.**

**A Claude Code hook is the wrong layer.** A hook governs only the client it is installed in. It
would catch `gh issue create` from a Bash tool call in this repo and miss an issue opened in the web
UI, from a phone, by a bot, from another machine, or from a session whose `settings.json` did not
load. The W1 thesis — *memory is context and can be ignored; a hook is enforcement* — needs a
corollary: **a hook enforces at its own boundary and nowhere else.**

**The server-side options were rejected on cost, not capability.** Both work; both are more
expensive than they look:

- **The built-in auto-add workflow** targets exactly one repository, and **GitHub Free allows one**
  (Pro and Team 5, Enterprise 20). It covers the hub repo today and **breaks at Act 1**, when four
  repos need four workflows against a cap of one.
- **`actions/add-to-project`** scales to four repos, but `GITHUB_TOKEN` is repo-scoped and **cannot
  touch projects at all**. It needs a PAT with project write as a repo secret — a credential with
  access to every project on the account, in a public repo's settings, in a project whose subject
  matter is credential handling. It also may not support user-owned projects at all (see below).

**The decision: `tools/track/lint.py`, fired regularly, and nothing else.** What that buys:

- **No PAT, no repo secret, no credential at all.** Local `gh` is already authenticated, so the
  check needs nothing new. In a project about credential hygiene, the control that introduces no
  credential is worth a lot.
- **No per-repo workflow files**, so the Act 1 migration gets simpler rather than harder.
- **The org-versus-user project question never arises.**
- **One mechanism to understand** instead of three that overlap and can disagree.

**The honest cost, stated once:** a lint *detects*, it does not *prevent*. Between filing an issue
and the next lint run there is a window in which that issue has no points and no dates. For a
solo project filing a few issues a week that window is harmless. It would not be at team scale.

**Where it fires:**

1. **Before every freeze and every render** — non-negotiable. A chart that silently omits an issue
   is worse than no chart.
2. **At `SessionStart`**, so the gap closes at the start of each working session rather than
   whenever someone remembers. Folded into the existing SessionStart-hook issue.

A scheduled GitHub Action was considered and does not work: reading project fields needs a PAT,
which is the cost we just declined.

It checks three things and fails on any of them:

1. every open issue is on the project
2. no issue is sized 8 or 13 (§4 — those are refusal codes)
3. `Icebox` and milestone absence agree, in both directions (§7)
4. the title's `[N]` prefix agrees with the `Story Points` field (§4)

It reads issues via `gh issue list`, which excludes pull requests — correctly, since a PR is not
scheduled work and has no business carrying points or a baseline.

Unsized items are reported as a note rather than a failure, since split parents legitimately carry
no points.

📝 The general shape is the attribution hook's lesson in a different key: *the control that matters
is the one that fails loudly.* And its corollary, which is the less obvious half — **automation
makes the check more necessary, not less**, because the better the automation, the less anyone
thinks to verify it. Choosing the loud check over the silent automation is the same call, made
earlier.

**Still enabled and still useful:** `Auto-add sub-issues to project`, which GitHub turns on by
default. Sub-issues join automatically, so §4's choice of native sub-issues over checkboxes pays
off twice — they are schedulable *and* they arrive without ceremony.

## Consequences

- `PLAN.md` becomes narrative-only. Its numbered items become issue titles and the numbering stays
  as a cross-reference (`Act 5.7` → issue title prefix), so existing in-text references keep working.
- `.claude/TODO.md` is migrated and deleted. It is a staging area, not a tracker.
- The ⏸ checkpoint discipline moves to milestone descriptions and stays authoritative over issue
  state.
- Adding an issue to the project becomes mandatory triage, since fields live there.
- 📝 The 8-and-13-as-refusal rule is worth a post on its own: a Fibonacci scale whose top two values
  are not estimates but error codes, and what that does to a backlog.

## Alternatives considered

Surveyed 2026-10-10. The requirement was all four of: multi-repo GitHub issue sync · Fibonacci story
points · Gantt · schedule baselines. **No free tool does all four.** Baselines are the scarce
feature, and wherever they exist they are either paid or disconnected from GitHub.

| Tool | License | GitHub issue sync | Multi-repo | Points | Gantt | Baselines |
|---|---|---|---|---|---|---|
| **GitHub Projects v2** *(chosen)* | n/a, free | native | yes, spans repos | custom field | roadmap view only | custom fields, frozen by us |
| **Huly** | EPL-2.0 | **two-way**, documented | yes, but **1 repo → 1 project** | yes | yes | no |
| **Plane** | AGPL core | two-way | yes, 1 org per workspace | yes | yes | no |
| **OpenProject** | GPLv3 | **PR linking only — no issue sync** | webhook per repo | yes | strong | **Enterprise add-on** |
| **Taiga** | MPL/AGPL (sources disagree) | **one-way, GitHub → Taiga** | webhook per repo | best in class | none native | no |
| **Redmine** | GPLv2 | plugins / webhooks | per-project | plugin | yes | **none native** |
| **Vikunja** | AGPL/GPL | none found | — | no | yes | no |
| **Kaneo** | MIT | two-way GitHub/Gitea | unconfirmed | unconfirmed | yes | no |
| **ProjectLibre** | open source, desktop | **none** | — | no | yes | **real** — shadow bars, up to 10 |

### Why each one failed

**OpenProject** — the strongest Gantt in the field, and it fails twice. Its GitHub integration links
pull requests to work packages and **does not sync issues at all**, so the backlog would be
maintained twice by hand. And its "Baseline" is not a schedule baseline: it is a work-package
*table* diff showing added / removed / modified since a point in time, with old values struck
through. Not planned-versus-actual bars. It is also an **Enterprise add-on** — Community gets only
"changes since yesterday." The one tool that appeared to have the feature does not have it, and
would not have it even if we paid.

**Plane** — bidirectional sync, repository mapping, points, Gantt. The official integration page
carries a **"Pro" badge**, so it fails the free requirement. Also one GitHub organization per
workspace, and unidirectional mode silently overwrites Plane-side content.

**Huly** — the closest integrated option, and genuinely good: EPL-2.0, free self-hosted, documented
two-way sync on issues, comments and pull requests, actively maintained. It fails on **topology**:
each repository maps to one Huly project, which fragments a four-repo portfolio exactly the way
GitHub milestones do, putting the single cross-repo chart back to being a stitching problem.
Milestone, label and assignee sync are not documented. It also wants 8–16GB RAM.

**Taiga** — the best story-point and sprint model in the list, and its official integration is
**one-way, GitHub → Taiga**. Nothing pushes back, so there would be two truths about issue state.
(That doc page is ~920 days old; the limitation may have changed, but we did not verify it.)

**Redmine** — no native baseline. Asked for one, its own community's answer is *add custom fields
for the original dates and compare against them.* That is §3 of this document. The plugin that adds
real baselines is Easy Gantt. 🔧 **Correction 2026-10-10:** the redmine.org listing (v6.0, GPL-2)
says that plugin is **free to download**, so calling it paid was wrong. Vendor terms unconfirmed.

**ProjectLibre** — the only free tool in the survey with true Gantt baselines: saved snapshots
rendered as shadow bars under each task, up to ten per project. It is a desktop application with no
GitHub integration whatsoever.

**Vikunja** — no GitHub issue integration found. **Kaneo** — MIT with two-way GitHub and Gitea
sync, but young (~2.9k stars against Plane's ~48.7k) and its multi-repo and story-point support is
unconfirmed. A bet rather than a choice.

### The finding that made the decision easy

**A schedule baseline is two frozen date fields.** It is not a feature to be bought; it is the
discipline of not editing two columns. The single requirement that disqualified every free tool is
the one thing a pair of custom fields already satisfies — which is why it is cheaper to build the
renderer than to adopt a tool that still would not do it.

### Project-specific reasons that outweigh the feature comparison

These matter more here than the table does:

- **Data in a self-hosted database is not evidence.** This project is public, blogged as it happens,
  and ends in an Act 8 evidence pack. A committed `gantt-snapshot.json` plus generated Mermaid is
  diffable, reproducible from git history, and readable by someone with no account. A Huly or Plane
  database is none of those, and it becomes another system that itself needs validating.
- **A self-hosted tracker is new attack surface and new secrets.** A GitHub App, OAuth credentials,
  a container to patch — in a project whose subject is credential handling and whose hard rules
  forbid a secret landing in any repo.
- **Sync drift is the failure mode this project is about.** Two systems holding two truths about the
  same fact is precisely the Act 2 pathology. Adopting it as our own infrastructure would undercut
  the argument.

### Revisit trigger

⚠️ **Amended 2026-10-10 — the Huly fallback is void.** A fuller survey
([`gh-lanes/docs/alternatives-survey.md`](https://github.com/pjfitzgibbons/gh-lanes/blob/main/docs/alternatives-survey.md)) found
`hcengineering/platform` **frozen** and Huly's hosted service **discontinued**; the active fork has
no releases. The replacement candidates are **Backlog.md** (markdown in the repo — satisfies the
evidence and credential constraints natively, but has no estimate field) and **Redmine** (native
dependencies *with cycle detection*, cross-project versions, and possibly free baselines via Easy
Gantt). Also corrected: this document's claim that Easy Gantt is paid is **not safe** — the
redmine.org listing says the Pro plugin is free to download. Re-verify before relying on either
statement.

~~**Huly is the named fallback.**~~ Re-evaluate at the **Act 3 checkpoint**, when the issue count is
real and the generator has either proved itself or become a chore. Nothing before then — the cost of
this decision is one Python script, and the cost of being wrong is running `extract.py` once more
against a different target.

## Sources

Tool survey of 2026-10-10. Primary vendor documentation where cited; the comparison listicles that
surfaced these candidates are not relied on for any feature claim.

- [Plane — GitHub integration](https://docs.plane.so/integrations/github) — the "Pro" badge, sync
  modes, and the one-org-per-workspace limit
- [Huly — GitHub integration](https://docs.huly.io/integrations/github/) — two-way sync scope, the
  repo-to-project mapping
- [OpenProject — Baseline comparison](https://www.openproject.org/docs/user-guide/work-packages/baseline-comparison/)
  — Enterprise gating, and what it actually compares
- [OpenProject — GitHub integration](https://www.openproject.org/docs/system-admin-guide/integrations/github-integration/)
  — PR linking only, no issue sync
- [Taiga — GitHub integration](https://docs.taiga.io/integrations-github.html) — one-way,
  GitHub → Taiga. **Page is ~920 days old; limitation not independently re-verified**
- [Redmine forum — planned vs actual dates](https://www.redmine.org/boards/1/topics/35027) — the
  custom-fields answer
- [ProjectLibre baseline tutorial](https://project-management.com/projectlibre-tutorial-projectbaseline-calendar/)
  — shadow bars, up to ten baselines

🔍 **Unverified, and flagged rather than assumed:**

- Whether Plane's GitHub integration is excluded from the free self-hosted Community edition
  specifically. The "Pro" badge implies it; no page states it outright
- Kaneo's multi-repo and story-point support. Nothing authoritative found
- Huly maintenance figures (~1,400 commits in twelve months, last release 2026-07-05) come from a
  third-party aggregator, not GitHub directly
- Reports that Huly's hosted cloud service shut down could not be confirmed from an official
  source. Irrelevant to a self-host decision, but relevant to project health
- `gh` CLI has no sub-issue commands at 2.100.0; the `addSubIssue` GraphQL mutation name and whether
  it still needs a preview header are unconfirmed. Same row as §4

## Not decided here

- `pointsPerWeek` — Peter's call, blocks the first render and the first freeze
- Sprint or iteration cadence, if any. The project has checkpoints, which may be enough
- Nothing outstanding on the field schema
