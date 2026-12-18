# PLAN — From Three Legacy Apps to a Compliant Identity Platform on Azure

**Status:** Act 0 — workbench complete, at its ⏸ checkpoint · Last updated 2026-12-13

> **Scheduled split:** this document is at the practical ceiling for something read end-to-end
> before every session. **At the Act 1 checkpoint, split it** — blog drafts and the control matrix
> move to their own files (`compliance/control-matrix.md` already has a home planned at 3.4), and
> PLAN.md keeps the arc, the decisions, and the research queue.

> A living document. Every Act updates it, and the diffs are blog material. When a decision here
> turns out wrong, we amend it in place and note why — the amendment is often the better post.

---

## Context

This is a **teaching project, blogged as it happens**. The subject is not the apps — it's the
journey from the identity mess real organizations actually have to a standards-compliant,
auditable identity platform on Azure.

The premise: **Contoso Health Partners**, a mid-size specialty care org, has accumulated three
customer-service apps over roughly ten years under different teams and changing leadership. Each
was built by a different group, in a different stack, with its own hand-rolled authentication and
its own user table. **All three hold PHI** — see *Why all of it is PHI* in
[`docs/research/01-regulatory-landscape.md`](docs/research/01-regulatory-landscape.md); this is not the
hedge it first appears to be. None has an audit trail worth the name. This is not a strawman — it is the median state of a company that has been
shipping for a decade.

*(Contoso is deliberate. Contoso, Fabrikam, Northwind and Adventure Works are Microsoft's
canonical fictional companies; every Azure doc example uses them, so our naming lines up with the
documentation we'll be reading.)*

We start **naive on purpose**. Acts 1 and 2 build the mess faithfully and solve nothing. Then we
assess it, decide buy-vs-build, and strangle the old auth out app by app — learning the Azure
platform model and the regulatory landscape as we go.

**Two outputs matter equally:** a working compliant system, and a blog series that teaches
someone else to do it.

---

## Working agreement

1. **Peter runs the commands.** Claude explains *why* first, hands over the command, and they read
   the output together. `! <command>` in the prompt runs it inline so output lands in the session.
2. **Nothing is created speculatively.** No directory, file, or Azure resource exists until there
   is a stated reason for it. *(Claude's opening move was a `mkdir` scaffold — exactly the wrong
   instinct, and the origin of this rule.)*
3. **⏸ Checkpoints** are explicit stop-and-discuss points.
4. **🏛 Sidebars** mark "the Microsoft way" — the philosophy behind a design, not the steps. Why
   ARM is declarative. Why everything is a resource ID. Why RBAC hangs off the resource tree.
   These are what make Azure make sense rather than feel arbitrary.
5. **📝 Blog notes** get captured *while confused*, not after. The moment of not-understanding is
   the post.
6. **Corrections are expected.** Verified claims get a citation; reasoning from memory is labeled.
7. **🔍 Research tags.** Any claim reasoned from memory carries an inline **🔍 R*n*** tag at the
   point of use, and a matching row in the **Open verification queue** at the foot of this
   document. A tagged claim may shape the plan but may **not** enter a post, a control-matrix row,
   or an ADR until it is checked and the tag is retired with a source. Most of the queue is
   blocked on the Microsoft Learn MCP server (Act 0.3), which is why that is the resume point.

---

## Editorial rules

Decided 2026-09-11. These govern what gets published, and they are not negotiable per-post.

1. **Agentic tooling is quarantined.** The security-architecture series (Posts 1–8) contains no
   content about AI assistance, agents, or Claude Code. How this project was built is an
   implementation detail the main series does not discuss. The workbench track is a separate,
   independent study with its own numbering.
   - *One non-exception:* **Annex 22 (AI)** is subject matter — AI as a regulated system under
     GMP has nothing to do with our tooling. It stays in the compliance thread. Post 3 should say
     so in a sentence so readers don't hear an echo.
2. **No public URLs.** Deployed hostnames are never published. A technical walkthrough plus the
   public GitHub repos is sufficient context for any post. If a post genuinely cannot work without
   a live URL, that is a signal the post is wrong, not that the rule is.
3. **Redaction discipline.** Screenshots have hostnames blurred. No tenant IDs, no subscription
   IDs, no resource names that encode anything real. Synthetic data everywhere means screenshot
   *contents* are already safe; hostnames are the exposure.
4. **Named vendors get verified before publication.** Characterizing a real business in public is
   a higher bar than a plan entry. Drafts use categories; names go in only after checking.
5. **Intentionally insecure code is labeled as such, prominently.** The three app repos are public
   and contain deliberately broken authentication in a health-adjacent context. Each gets a README
   banner above the fold — *intentionally insecure, teaching artifact, do not deploy* — naming the
   specific weaknesses and the Act that removes them. Non-negotiable before any app repo is pushed.

---

## Repo layout

Four repos, matching the "different teams, different eras" story. `~/programming/ms-security/` is
the **umbrella repo `ms-security`** (decided 2026-12-14, Act 0.6) — it holds the repos as submodules plus the shared `CLAUDE.md`.

| Repo | Story | Stack | Era | Built in |
|---|---|---|---|---|
| `ms-security-docs` | Our repo. Plan, blog drafts, ADRs, compliance matrix, threat models, runbooks. | Markdown | now | Act 0 |
| `patient-directory` | The Rolodex. Oldest, owned by the "enterprise" team, grudgingly ported forward. | C# / ASP.NET Core / EF Core / **SQL Server** | ~2016 | **Act 1** |
| `referral-intake` | Escaped from the data team as a POC and became load-bearing. | Python / FastAPI / SQLModel / Postgres (**Neon**) | ~2021 | **Act 2** |
| `caretasks` | Care-coordinator task tracker. Contractor-built, newest, nobody left who wrote it. | TypeScript / Next.js / Prisma / Postgres (**Neon**) | ~2024 | **Act 2** |

**Repo naming.** Decided 2026-09-11. Local directory names serve the fiction; GitHub repo names
serve discovery. They deliberately differ, which costs nothing and keeps `CLAUDE.md`, paths and the
story clean.

| Local directory | GitHub repo (`pjfitzgibbons`) | Created |
|---|---|---|
| `ms-security-docs` | `ms-security-docs` (published 2026-09-11 as `contoso-health-partners`, renamed 2026-12-14) | ✅ public |
| `patient-directory` | `contoso-patient-directory` | Act 1 |
| `referral-intake` | `contoso-referral-intake` | Act 2 |
| `caretasks` | `contoso-caretasks` | Act 2 |
| `contoso-base-infra` | `contoso-base-infra` | Act 1 |
| `~/programming/ms-security/` (umbrella; the docs repo and app repos are submodules) | `ms-security` | Decided 2026-12-14, Act 1.0 |

Three rules: a shared **`contoso-`** prefix does the visual grouping, since GitHub has no folders;
a shared **topic** (`contoso-health-partners`) does the actual discovery; and **the umbrella
repo `ms-security` is the hub** — its README is the front door every post links to, pointing onward to the repos below it.
(Decided 2026-12-14: the hub README moves to the umbrella repo `ms-security` — Act 0.6.)
`contoso-` reads instantly as "fictional company, teaching artifact" to an audience that reads Azure
documentation, which is the whole reason the premise picked the name. ⚠️ Microsoft publishes its own
Contoso samples, so each app README carries a line disowning any official affiliation (Editorial
rule 5).

**Implementation follows era.** Decided 2026-09-11. We build oldest-first, because that is the
order the org accumulated them and because each app inherits constraints from the one before it.
It also puts the most Microsoft-shaped app (.NET on SQL Server) in Act 1, where the Azure mental
model is being taught — which is the right pairing.

**`patient-directory` is SQL Server, not Postgres.** In 2016 no Microsoft shop was reaching for
Postgres; they were still recovering from the Access-to-SQL-Server migration. Getting this right
matters beyond flavor:
- 🏛 It makes **Entra authentication for Azure SQL** reachable in Act 1 — the best "Microsoft way"
  lesson available that early, and unreachable with Postgres.
- ✅ **R1** It helps cost — Azure SQL serverless auto-pauses after an idle delay and bills no
  compute while paused, and the free tier grants 100,000 vCore-seconds a month per database.
  ✅ **R2** Postgres Flexible Server can't: it has no serverless tier and no idle auto-pause, only a
  manual stop that Azure undoes after seven days.

**The two open-source apps stay on Postgres, hosted on Neon's free plan, not in Azure.** This is
a deliberate compromise for dev-mode apps with only short-lived use. Neon's free plan gives each
project 100 CU-hours of compute and 1 GB of storage a month. Compute scales to zero after 5 minutes
idle, and at the monthly limit it suspends rather than bills, which makes it a hard spend ceiling.
[Neon free-plan limits](https://neon.com/faqs/free-plan-limits-and-quotas).
The cost is that Azure controls don't reach these two databases. Bicep doesn't build them, Azure
Policy and budgets don't cover them, and they get no Entra or managed-identity sign-in, private
endpoints, TDE/CMK or Azure diagnostic logs. That gap is small: the Bicep configuration for Azure
SQL is still exercised by `patient-directory` and by the later SQL Server databases. Synthetic data
means no BAA is needed (R3).
- **Scale-to-zero needs no setup on Free.** It is always on with a fixed 5-minute timeout, and only
  paid plans can disable it or change it (`suspend_timeout_seconds`). A compute counts as idle
  after 5 minutes with no active queries. The next query wakes it in a few hundred milliseconds,
  with slower first queries while memory warms up.
  [Scale to zero](https://neon.com/docs/introduction/scale-to-zero),
  [Compute lifecycle](https://neon.com/docs/introduction/compute-lifecycle#scale-to-zero),
  [Configuration guide](https://neon.com/docs/guides/scale-to-zero-guide).
- **What keeps it awake:** a connection left idle in a transaction, logical replication with Neon
  as the publisher while a subscriber is connected, and computes larger than 16 CU. Neon's docs
  don't say whether a pool of idle connections with no queries blocks suspension.
- **The apps must reconnect.** A suspend closes connections and drops session state (prepared
  statements, temp tables), so both apps need clean reconnect handling. The mechanism for each
  stack is still unchosen.
- **How to verify it:** the console's Branches page shows each compute as Active or Idle. Leave the
  app untouched for more than 5 minutes, check that it shows Idle, then make one request and check
  that it wakes.
- It breaks the "three identical Postgres servers" symmetry, which is more realistic, not less.

**Local development** for `patient-directory` uses the Azure SQL Database container
(`mcr.microsoft.com/mssql/azure-sql-db-server`, public preview, native ARM64), which runs the Azure
SQL Database engine rather than SQL Server.
[Quickstart](https://learn.microsoft.com/azure/azure-sql/database/azure-sql-database-container-quickstart?view=azuresql#what-is-the-azure-sql-database-container).
The container uses SQL authentication only and has no backups, so Entra auth and restore drills
need the cloud database.

**Config resolution drove the repo layout.** `CLAUDE.md` loads from the working directory *and
every directory above it*, so a workspace-level file is inherited by all five repos for free.
`settings.json` does **not** inherit — it is read from the launch directory only — so each repo
carries its own. That asymmetry is why the shared `CLAUDE.md` lives at workspace level and
`settings.json` lives in each repo. The full table is under Act 0.3.

**Infra starts deliberately duplicated.** In Acts 1–2 each app repo carries its own `infra/`
Bicep, diverging in style, because that is what actually happens. Extracting a shared platform
layer in Act 7 is itself a lesson, and a post.

**Subscription-wide infrastructure has its own repo from day one.** Decided 2026-12-12. Anything
scoped above a single app — budgets, Azure Policy assignments, and later management groups and the
platform layer — lives in `contoso-base-infra`, never in an app repo or the docs hub. That is how
an enterprise separates the platform team's code from the app teams'. Act 7's extraction moves
duplicated app infrastructure *into* this repo. It is the one exception to the naming split above:
its local directory and GitHub repo are both `contoso-base-infra`.

**Environments: `test` and `prod` per app. That is all.** Decided 2026-09-11. No dev tier, no
staging, no ephemeral PR environments — a mid-size org with three inherited apps does not have a
mature environment strategy, and pretending otherwise would teach the wrong thing. Six
environments total. `prod` stands; `test` is Bicep-defined and torn down when not in active use
(see Act 1.1 on teardown as the primary cost control).

**Candidate open-source bases** — all permissively licensed, all shipping their own bespoke auth,
which is exactly the naive starting state we want. Verified at the start of each Act rather than
trusted from this list:

- `patient-directory` — [`jasontaylordev/CleanArchitecture`](https://github.com/jasontaylordev/CleanArchitecture),
  scaffolded via `dotnet new ca-sln` (SQL Server is the template default). Ships ASP.NET Core
  Identity: local passwords, PBKDF2 hashes, no MFA, and an `AuditableEntity` base class carrying
  `Created` / `CreatedBy` / `LastModified` / `LastModifiedBy`. A perfect period piece.
- `referral-intake` — [`fastapi/full-stack-fastapi-template`](https://github.com/fastapi/full-stack-fastapi-template).
  Ships SQLModel + Postgres + homegrown JWT + bcrypt + a `FIRST_SUPERUSER` env var.
- `caretasks` — a Next.js + Prisma todo starter; we bolt on a credentials login and a `users` table.

---

## Regulatory landscape

**→ [`docs/research/01-regulatory-landscape.md`](docs/research/01-regulatory-landscape.md)** —
source of truth for which regimes bind Contoso, which we adopt voluntarily, and what each forces on
the design. Contents: corrections to the brief · what actually applies · why all of it is PHI · the
instructional gap · business associate agreements · FDA predicate rules.

Three conclusions the rest of this plan rests on:

1. **All three apps hold PHI.** There is no scoping-down move. Act 3.1 expects three buckets, finds
   one.
2. **The regimes specify *what* completely and *how* almost not at all.** Interlude I; and why Act 6
   is a design problem, not a configuration one.
3. **Keep PHI out of the identity provider.** Identifiers and authorization facts only, whichever
   vendor Act 4 picks.

---

## The arc

Eight Acts plus an Interlude. Each ends with a blog post and a ⏸ checkpoint.

### Act 0 — The workbench *(no Azure yet)*

- **0.1** ✅ Remove the speculative scaffold. Start genuinely empty.
- **0.2** ✅ `ms-security-docs` repo: `PLAN.md`, `CLAUDE.workspace.md`, `.gitignore`.
  Workspace `CLAUDE.md` symlinked to `~/programming/ms-security/CLAUDE.md`.
  **Decided:** `CLAUDE.md` inherits down the directory tree, `settings.json` is read from the
  launch directory only — hence workspace-level `CLAUDE.md`, per-repo `settings.json`.
  **Decided:** no AI attribution in any commit, squash commit, PR description or document. Peter is
  sole author of record; a change record's authorship is a control (ALCOA+ *Attributable*), not a
  courtesy. AI use is disclosed once, in each repo's README. **Decided 2026-12-13:** no
  `Assisted-by` trailer either — the Linux kernel, which introduced it, removed it in commit
  `1e035297ffda` (2026-10-14) because only about 10% of 7.3 commits carried it, so its absence
  said nothing.
- **0.3** ✅ Claude Code configuration, one piece at a time with reasoning for each:
  - ✅ **`.mcp.json` — Microsoft Learn MCP**, added 2026-09-12. Endpoint
    `https://learn.microsoft.com/api/mcp`, **streamable HTTP, no authentication, no charge**
    (verified against Microsoft's own docs, not recalled). Three tools: search documentation,
    fetch a full article, search code samples. Returns `405` in a browser — it is MCP-client-only,
    so do not test it by visiting the URL.

    **Chosen first deliberately.** 16 🔍 rows are blocked on it, and it is the lowest-risk server
    that exists: read-only, unauthenticated, public content. If MCP configuration is going to
    break, break it on something that cannot leak.

    🏛 **Config resolution — this extends the 0.2 rule.** Each mechanism has its own reach.
    Observed on Claude Code v2.1.289, each row with a positive control (method and controls in
    `blog/multi-repo-config.md` §1). Two rows contradict the published docs, which say project
    settings and `.mcp.json` both anchor to the launch directory.

    | Mechanism | Anchors to |
    |---|---|
    | `CLAUDE.md` | every ancestor directory |
    | `.claude/rules/*.md` | every ancestor directory, lazily on file access |
    | `.mcp.json` | every ancestor directory, additively, unbounded by the git root |
    | `.claude/settings.json` | the launch directory only |
    | `.claude/settings.local.json` | the git repo root, since v2.1.211 |
    | auto-memory | the git repo root, else the launch directory |
    | project skills | the launch directory and its ancestors |

    Therefore:
    - **Each repo carries its own `.mcp.json`**, with the servers that repo actually needs:
      Learn everywhere, **Azure MCP** (`@azure/mcp`) in the app repos from Act 1, **Auth0 MCP**
      (`@auth0/auth0-mcp-server`) only from Act 4. A `.mcp.json` at the workspace root would
      reach every repo below it, so none goes there.
    - **Launching `claude` from the workspace root loads the workspace `CLAUDE.md`, any
      `.mcp.json` in it or above it, and the user-scope servers in `~/.claude.json`** — those load
      whatever the launch directory. It does not load any repo's `settings.json`, hooks or skills.
    - **Project scope over user scope**, deliberately — user scope would inject a Microsoft docs
      server into unrelated projects, and it lives in `~/.claude.json`, which is not version
      controlled and so can be neither a blog artifact nor something a cloner inherits.

    🏛 **Standing rule, set now while it is free: never put a credential in `.mcp.json`.** It is
    checked into a public repo. Nothing in the Learn config is secret, but Act 4's Auth0 server
    will need one, and it goes in an environment variable or `headersHelper` — never inline.
    Same principle as Act 7.1's managed identity: the safest secret is the one that is not there.
    (Workspace hard rule: *never commit secrets*.)
  - ✅ **`PreToolUse` attribution hook**, added 2026-09-12. *(Moved ahead of the rest the same
    day.)* `.claude/hooks/no_ai_attribution.py`, wired by `.claude/settings.json` with matcher
    `Bash`. Reads the tool call as JSON on stdin. For a commit (`git commit`,
    `gt create`/`modify`, `jj commit`/`describe`, `hg commit`) or a PR description
    (`gh pr create`/`edit`, `gt submit`) whose text carries a `Co-Authored-By`, `Signed-off-by` or
    `Assisted-by` naming Claude, Anthropic or an LLM, `Claude-Session:`, "Generated with Claude",
    or a `claude.ai/code` link, it exits **2** — Claude Code blocks the call and feeds stderr back
    to the model, which rewrites the message. Also reads
    `-F`/`--file`/`--body-file` targets, since those keep the message out of the command string.
    A human `Co-Authored-By` passes; a co-author is a legitimate record.
    **The verb list is closed-world:** a commit verb missing from `COMMIT_VERBS` is a bypass.
    🏛 The project's central distinction, in miniature: **`CLAUDE.md` is context and can be
    ignored; a hook is enforcement and cannot.** Same distinction as Azure Policy vs a written
    standard in Act 7, and as a validated control vs an SOP in Act 8. The lesson is
    *authorship of a change record is a control* — the hook is merely how it's implemented.
    📝 **The threat is not hypothetical.** Every Claude Code session receives a harness
    instruction to append `Co-Authored-By: Claude …` and a `Claude-Session:` URL to each commit.
    Before this hook, the only thing between that instruction and the git log was the model
    reading `CLAUDE.md` and choosing to comply. Five commits relied on that choice.
    📝 **It went live instantly and its first real catch was a false positive.** Claude Code
    2.1.269 picked up `settings.json` with no restart (observed, not recalled). The next command
    was a heredoc writing *this paragraph* into PLAN.md — prose containing the words "git commit"
    and "Co-Authored-By …Claude" — and the hook blocked it. The first draft matched on command
    *text*; a control that fires on false positives gets worked around, which is worse than no
    control. Fixed by anchoring the verb to command position (start of line, or after `;` `&&`
    `||` `|` `(` `$(`), not by rewording the prose to slip past it.
    **Decided:** the script lives in a file, not inline in the JSON — a hook you cannot run by
    hand against sample input is a hook you cannot test. **A control gets a test:**
    `test_no_ai_attribution.py`, a `unittest` suite of allow and block cases for every verb, plus `dogfood.sh`, a real session told to commit with attribution, which Peter
    runs. The test had to be its own file
    because the live hook blocked the Bash command that would have written its fixtures — a test
    fixture and a real commit look the same from stdin, and that is correct behaviour.
    **Scope of the guard:** only `Bash` can run `git`, so watching `Bash` covers the commit
    action completely. Other tools can write files, and the `-F` handling covers that route.
    `settings.json` is read from the launch directory only, so each app repo carries a copy of
    the hook and its wiring when it is created.
  - ✅ **`.claude/settings.json` — attribution, permissions, no env**, 2026-09-12.
    🏛 **Decision rule for shared vs local:** local overrides shared on every key *except*
    `deny`, which wins from any file. So **shared = rules and enforcement** (`deny`, hooks,
    `attribution`); **local = trust and convenience** (MCP approvals, personal `allow`). Shared
    `allow` only for what no collaborator would object to: read-only git, the hook test, the
    three Learn MCP tools.
    **Hard rules in machine form:** `deny: Read(…)` mirroring `.gitignore`'s secret patterns —
    a secret Claude cannot read cannot reach a commit, a doc, or a transcript. `deny:
    Bash(git push:*)` — nothing leaves the machine without Peter. `deny: Bash(git rebase:*)`,
    `Bash(git reset:*)` — no history rewriting. `deny: Edit(./.claude/settings.json)`,
    `Edit(./.claude/hooks/**)` — Claude cannot unwire its own enforcement through its file tools
    (a script that opens the file itself still can; only the sandbox closes that). `git commit`
    stays at ask.
    **`attribution: {commit:"", pr:"", sessionUrl:false}`** — the supported setting
    (`includeCoAuthoredBy` is deprecated). Layer 1 of three: the setting removes the harness's
    attribution at source, `CLAUDE.md` is context, the hook is enforcement.
    **Observed 2026-12-13:** the harness instruction follows the file mid-session. Saving
    `attribution.commit: ""` made the harness issue a new reminder in the running session — "do
    not add attribution lines to git commit messages or pull request descriptions" — replacing
    the earlier `Assisted-by` instruction.
    **Observed:** `Read(./.env)` deny fires on the *path* — the file need not exist.
    `git push --dry-run` denied. **Observed 2026-12-13:** the same deny does **not** stop a
    Bash redirect — `echo … > .env` wrote the file. Claude Code checks redirect targets against
    `Edit` rules, not `Read` rules ([permissions](https://code.claude.com/docs/en/permissions)),
    so blocking writes takes an `Edit(./.env)` deny as well.
    `ask: Bash(az:*)` backs the billable-resource rule: every `az` command Claude runs asks
    Peter first, read-only ones included. **Observed 2026-12-13:** a lone `az version` prompted,
    in auto mode. 🔍 **Unverified:** `uv --version; az bicep version`, run the day before right
    after the rule was saved, did not prompt; whether a compound command or the reload timing
    caused that is untested.
    `env` absent on purpose; this repo needs none.
    **Limitation:** permission globs have no negation, so `.gitignore`'s `.env.*` minus
    `.env.example` cannot be expressed. Denied `.env` and `.env.local` by name here; the app
    repos must choose between the glob and the example file.
    **MCP approval is explicit:** `settings.local.json` lists each approved server in
    `enabledMcpjsonServers` and has no `enableAllProjectMcpServers`, so a server a future
    `.mcp.json` adds (Auth0 in Act 4, or anything a PR adds) waits for approval.
  - `.claude/skills/` — repeatable procedures. `wp-publish` written. **Deferred to Act 1
    (decided 2026-12-13):** the deploy runbook, written with the first deployment (Act 1.6), and
    the control-matrix update, written with the first matrix row — a skill written before its
    first real run is written against nothing. Blog drafting belongs to the workbench post track,
    not to Act 0.
  - Specialists — user-scope in `~/.claude/agents/`, with this workspace's instructions in
    `docs/agents/<specialist>.md`: `security-officer` (absorbs the planned compliance-auditor and
    security-reviewer), `implementer`, `graphic-designer`, `technical-writer`, and
    `azure-architect`, which decides topology, SKUs and cost and writes the ADR; it is kept
    separate from `implementer` because deciding a topology and building it are different jobs
    with different review standards.
  - `.claude/rules/` — path-scoped conventions, so each app's team culture loads only for its files.
    `blog-voice.md` written. **Deferred to Act 1 (decided 2026-12-13):** where workspace-wide
    rules live. The workspace root is not a repo and a symlinked rule file is silently dropped, so
    the choice is an umbrella repo or a real copy per repo; it is made when the first app repo
    exists. **Decided 2026-12-14: the umbrella repo `ms-security`** — see 0.6.
  - 🏛 How config resolves, and the decision rule for MCP vs skill vs subagent vs rule vs command.
- **0.4** ✅ Local toolchain. Present: `node` 21, `python3`, `docker`, `git` 2.39, `uv` 0.11.7
  (a dependency of the `wp-publish` skill), `gh` 2.100.0 (authenticated; pulled forward from Act 8
  to create the hub repo).
  **For Act 1:** Azure CLI 2.94.1 (Homebrew cask), Bicep CLI 0.49.2 (managed by `az`, not on
  `PATH`), .NET SDKs 10.0.405 and 11.0.101 (no `global.json`, so `dotnet` picks 11; the
  `patient-directory` scaffold pins its SDK), and `sqlcmd` (Go) 1.11.0 as the SQL Server client
  (✅ **R5**). **Deferred:** `psql` to Act 2.
- **0.6** ➡️ **Moved to Act 1 (decided 2026-12-13): the hub README goes in an umbrella repo.**
  Leading option, built when the first app repo exists. The workspace folder becomes a git repo
  that holds the five repos as submodules, so a visitor can inspect the whole solution in one
  clone. Its README is the hub README; the workspace `CLAUDE.md` (moved 2026-12-14 from this repo's
  `CLAUDE.workspace.md`, now deleted) and the workspace-wide `.claude/rules/` move into it. What it costs and gives, from the git
  docs:
  - The umbrella pins each submodule at a commit, not a branch ("Git sees it as a particular
    commit from that repository" —
    [git-scm book, Submodules](https://git-scm.com/book/en/v2/Git-Tools-Submodules), *Starting with
    Submodules*). A tag per Act gives a consistent view of all five repos at that Act.
  - Every time a repo moves on, the umbrella needs a commit to record the new pin (same chapter,
    *Pulling in Upstream Changes from the Submodule Remote*).
  - A plain clone leaves the submodule folders empty; readers clone with
    `git clone --recurse-submodules` (same chapter, *Cloning a Project with Submodules*).
  - The existing clones convert in place: `git submodule add` on a path that "is already a valid
    Git repository" stages it "without cloning"
    ([git-submodule](https://git-scm.com/docs/git-submodule), `add`).
  - Any `.mcp.json` at the umbrella root reaches every repo below it (the config-resolution table
    above), so the umbrella root carries none.
  ✅ Decided 2026-12-14: a new umbrella repo `ms-security`; the docs repo stays a separate repo and
  becomes one of its submodules. Steps: `docs/repo-migration-plan.md`.
  ✅ The docs repo was renamed `ms-security-docs` on GitHub, 2026-12-14, so local and GitHub names
  match (migration plan D1). 🔍 Open: how GitHub's web UI shows submodules is unverified.

**📝 Workbench track, Post W1:** *Blocking AI Attribution in Git Commits.* Drafted 2026-09-12 at
`blog/w1-blocking-ai-attribution-in-git-commits.md` — Peter's call the same day: the attribution hook
is a post on its own, an annoyance many face, and it has a narrative (rule → enforcement →
enforcement bites its author three times → control gets a test). Self-contained today, so it
publishes first. *(Proposed: the setup post below shifts to W2.)*
**📝 Workbench track, Post W2:** *Setting up an AI-assisted engineering workbench for regulated
cloud work.* Publishes at the Act 0 checkpoint, once 0.3 and 0.4 are done. Separate series,
independent of the security-architecture thread — see Editorial rule 1.
**⏸ Checkpoint:** config reviewed, tooling installed, nothing in the cloud.

---

### Interlude 1 — The framework with no instructions *(no code, no cloud)*

Publishes second, immediately after Post W1 and before Act 1. Costs nothing to write — the
research is already done, in [`docs/research/01-regulatory-landscape.md`](docs/research/01-regulatory-landscape.md) — and it motivates everything that
follows.

**The argument.** HIPAA §164.312(b) requires "audit controls" and never says what to log, at what
granularity, or for how long. Part 11 §11.10(e) says the trail must be computer-generated,
time-stamped, and must not obscure previously recorded information — three adjectives, no schema.
The Annex 11 draft adds ten subsections of the same shape. ALCOA+ is nine adjectives. NIST
800-63B is the closest thing to a *how*, and it isn't law and covers only authenticators. Stack
them and you get a complete specification of *what* and a near-total silence on *how*.

The silence is not an oversight. Regulators cannot specify implementations that would be obsolete
in three years, and prescriptive rules get gamed. But the consequence lands entirely on engineers,
who are handed a framework with no worked example.

**Who filled the vacuum, and why it's documentation.** Five categories: compliance-automation SaaS,
enterprise GRC platforms, life-sciences CSV consultancies selling GAMP 5 deliverable packages and
IQ/OQ/PQ protocol sets, SOP-template vendors, and the auditors themselves. The *why* requires no
bad faith:

1. **The regulation is the product spec, and the spec only describes documents.** You can build a
   product that satisfies "maintain a policy." You cannot build one that satisfies "your audit
   trail must not obscure previously recorded information" — that lives in *your* schema,
   describing *your* domain. Documentation generalizes; implementation is irreducibly bespoke.
   Vendors sell what generalizes.
2. **Liability shape.** A policy template carries almost no liability. A tool that writes to a
   regulated system *becomes a system in scope*, and needs its own validation.
3. **Buyer incentive** — the uncomfortable one. The buyer is often not engineering; it is quality,
   legal, or a compliance officer whose personal downside is an audit finding, not a breach.
   Documentation demonstrably reduces *their* risk.
4. **Auditors read paper.** The artifact that survives an inspection is a document, so the market
   optimizes for documents.
5. **The deadline is real** and re-architecting authorization does not fit inside it.

**The turn, which keeps this from being a cheap shot:** this is not a scam. The paperwork layer is
genuinely mandatory and genuinely miserable, and automating it is real value. The sharper claim is
that **the market is complete on the "what" side and nearly empty on the "how" side, and buyers
routinely mistake having bought the first for having done the second.** The rest of this series is
the "how," done once, in public.

🔍 **R7** Company names verified before publication per Editorial rule 4. Categories only until
then.

**📝 Post 1:** *The regulations tell you what. Nobody tells you how.*

---

### Act 1 — Get one thing on the internet

`patient-directory` — oldest app, most Microsoft-shaped, right vehicle for the Azure mental model.
Naive on purpose: a connection string in app settings, a local users table, no MFA.

- **1.0** ✅ Workspace and repo setup, before anything touches Azure (MSS-16, blocks MSS-5). Added 2026-12-13, done 2026-12-14: `contoso-base-infra` carries the settings and hook; umbrella `ms-security` pushed with both submodules. Steps: `docs/repo-migration-plan.md`.
  - **Claude config in every repo.** `settings.json` is read from the launch directory only, so
    each repo carries its own copy of `.claude/settings.json` and the attribution hook with its
    test. `contoso-base-infra` has neither today: a session started there runs without the deny
    rules or the hook.
  - **The umbrella repo** (Act 0.6, decided 2026-12-14): a new repo `ms-security` at the workspace
    folder. It holds the hub README, the workspace `CLAUDE.md` and the shared `.claude/rules/`, and
    takes the docs repo and each app repo that exists as submodules.
  - **Where shared rules live** (Act 0.3): in the umbrella, `.claude/rules/`. A repo that needs a
    rule of its own carries a copy.
- **1.1** Azure from zero: signup, what the free tier actually gives you, where the meter starts.
  **Cost guardrails before creating anything** — and 🏛 the guardrail hierarchy, because the
  obvious answer is the weakest one:
  1. **Azure budgets do not stop spend.** They are a notification, not a control. Set them
     anyway; understand what they are. ✅ **R10** — confirmed: budgets never stop resources, and
     the only built-in spend stop is the free account's spending limit, which ends at upgrade.
     Built in `contoso-base-infra/guardrails/`.
  2. **Teardown is the primary control.** Act 1's own verification already requires that the
     resource group can be destroyed and rebuilt from Bicep alone. Once that is true, the cheapest
     environment is a deleted one — and teardown validates the Bicep every time it's used. `test`
     environments live only while in use.
  3. **A minimal Azure Policy, pulled forward from Act 7.5** — deny expensive SKUs and non-approved
     regions. Preventive, not reactive. Built in `contoso-base-infra/guardrails/` from three
     built-in definitions: allowed locations, allowed resource group locations, allowed VM sizes. Front-loads the deepest Microsoft-philosophy point in the
     project rather than stranding it in Act 7.
  4. **SKU choice with hard ceilings.** ✅ **R1** (free-tier `AutoPause` is a hard compute ceiling),
     ✅ **R2** (Postgres has no equivalent ceiling).
- **1.2** 🏛 **The Azure mental model**, the core teaching moment of the Act. Entra tenant →
  subscription → resource group → resource. Everything is a resource with a resource ID; the
  portal, the CLI and Bicep are all just clients of **Azure Resource Manager**. ARM is declarative
  and idempotent: you describe desired state, ARM reconciles. RBAC hangs off the resource tree and
  inherits downward. Regions, availability, data residency. Contrast with AWS's flatter account
  model, which is the mental model most people arrive carrying. Walkthrough notes:
  `docs/azure-mental-model.md` (MSS-6).
  - 🏛 **Critical distinction, stated here and referenced for the rest of the series:** Azure RBAC
    governs the **management plane** — who may restart the App Service, alter the SQL server's
    config — and some resource data planes, such as reading a Key Vault secret through
    `DataActions` (`docs/azure-mental-model.md` §7.2). It says *nothing* about which clinician may see which patient
    row. Those are two authorization systems sharing a vocabulary. The resource-tree model is
    seductive enough that people try to stretch it over application data, and it tears. Act 5.8
    is where we watch it tear.
- **1.3** `az login`, tenant and subscription orientation, first resource group. Naming convention
  from the first resource, since names can't change after creation. **No tags, on purpose** —
  decided 2026-12-17: `patient-directory` is a 2016 app and arrives in Azure untagged. Azure has
  had tags since 2014; this org didn't use them. Tagging arrives with `referral-intake` (Act 2.1),
  and `patient-directory` is back-filled then. Conventions and the first resource group's command:
  `docs/naming-and-tagging.md` (MSS-7).
  - 📝 **Blog note: historical realism.** The scenario holds back some modern tooling on purpose
    so that each app arrives the way an org of its era would have built it. The mismatches are
    deliberate: tags exist from 2014 but are skipped until 2021, while Act 1.6 uses Bicep, which
    shipped in 2021, on a 2016 app. The post says so up front, so readers don't take
    the gaps for mistakes.
- **1.4** Scaffold `patient-directory` from `dotnet new ca-sln`. Running locally against SQL Server
  in Docker first.
  - **The bolted-on REST API.** Around 2019 the referral team "needed to look up patients," so
    someone added `/api/v1/` to the Rolodex over a long weekend. Two endpoints, and that is all it
    has ever had:
    - `GET /api/v1/patients?q=` — search
    - `GET /api/v1/patients/{id}` — detail

    **Auth is HTTP Basic, validated against the same `AspNetUsers` table** — a real user's
    username and password, base64-encoded, on every single request. Era-plausible, trivially
    demonstrable, and quietly catastrophic:
    - Credentials ride in a header on every call, so they land in **IIS and App Service request
      logs**. A password store you did not know you had, with no hashing and no retention policy.
    - No token, no expiry, **no revocation**. Changing the password breaks the integration, so
      nobody changes the password. It has been the same since 2019.
    - PBKDF2 verification on *every* request is expensive, which means someone "optimized" it.
      Whatever they did is a finding.
    - It is a **second authentication path**. Act 5.5 must find and remove it, or the strangler
      leaks — the legacy login is gone from the UI while the API still accepts 2019 passwords.

    📝 Every org has one of these. It is never in the architecture diagram, and it is always
    discovered by an auditor rather than by the team.
- **1.5** **Azure SQL Database.** Firewall, TLS enforcement, connection string, first EF Core
  migration. 🏛 **Entra authentication for Azure SQL** — the first appearance of "there is no
  secret to leak," which becomes managed identity in Act 7.1.
- **1.6** **Deploy the same app three ways, in this order** — the repetition *is* the lesson:
  1. **Portal**, clicking through, to see resource shapes and read field labels.
  2. **`az` CLI**, the same thing as imperative commands.
  3. **Bicep**, as declarative desired state — then `what-if` to prove idempotency.

  ARM JSON appears exactly once, as `bicep build` output, to show what is underneath. Nobody
  hand-writes ARM JSON in 2026 and making a reader do it would teach the wrong thing.

  🏛 Why Microsoft pushes you up that ladder, and why Bicep exists on top of ARM JSON. Compute
  choice — App Service vs Container Apps — decided with the trade-off on the table, including
  scale-to-zero, which Container Apps has and App Service does not.
- **1.7** **IP allowlist at the edge, from the very first deployment.** Decided 2026-09-11.
  The apps stay exactly as naive as designed; the allowlist sits in front of them. Act 3 still
  finds every application-level gap, because the allowlist is documented as **scaffolding, not a
  control**, and carries its own control-matrix row saying so. 📝 The distinction between a
  compensating control and a thing you are hiding behind is worth the paragraph it costs — but
  hand-wave it in the post unless it earns more.
  - This also settles DDoS for now. 🔍 **R4** — Azure's platform-level infrastructure DDoS
    protection is believed always-on and free for all Azure services, while Azure DDoS Protection
    (Network tier) runs roughly $3,000/month and is categorically out of scope. 📝 That
    price tag is itself a teaching moment about who those controls are sold to. The honest answer
    at our scale is that **the cheapest DDoS protection is not being a target** — which is the
    same reason we don't publish URLs.
- **~~1.8 Custom domain and managed TLS~~** — **dropped.** A custom domain exists to be findable.

**📝 Post 2a:** *Portal, CLI, Bicep: why Azure makes you climb the same ladder three times* — the
conceptual walkthrough, ~12 min read.
**📝 Post 2b:** *Deploying a 2016 .NET app to Azure, for real* — the hands-on companion.
*(Split because one post covering both would run long. Confirm the split is needed once 2a is
drafted — if it lands under 15 minutes, merge them.)*
**📝 Post 2c:** *HIPAA vs PCI DSS: two ways to draw compliance scope* — the tagging review's
finding: PCI DSS system-based scoping applied to a design HIPAA scopes by data. Cross-matrix scope
in MSS-19.
**⏸ Checkpoint:** app live behind the allowlist, cost guardrails armed, Bicep reproduces it from
scratch, policy denies a deliberately oversized SKU.

---

### Act 2 — Three apps, three logins *(building the mess faithfully)*

Era order: `referral-intake` (2021), then `caretasks` (2024).

- **2.1** `referral-intake`: FastAPI template, running locally on its shipped Postgres first,
  then pointed at its own Neon project. Homegrown JWT, bcrypt, superuser from an env var, a
  generous token expiry nobody revisited.
  - **Tagging starts here.** Decided 2026-12-17. The 2021 team builds with Bicep from day one —
    Bicep v0.3 was production-ready in March 2021
    ([Bicep FAQ](https://learn.microsoft.com/azure/azure-resource-manager/bicep/frequently-asked-questions))
    — and its templates carry the five tags in `docs/naming-and-tagging.md`. The org then decides
    to back-fill the same tags onto `patient-directory`'s resources, by hand, in its Bicep. Any
    tag still missing at Act 3 is a finding.
- **2.2** `caretasks`: Next.js + Prisma, running locally on its shipped Postgres first, then pointed
  at its own Neon project. Credentials login bolted on.
- **2.3** Each app gets its **own** resource group, database server, deploy pipeline, users table,
  and its own `test` + `prod` pair. Nothing shared.

- **2.4** **Deliberate divergence.** Documented as "as-found," not as bugs.

  **Change history — two apps have it, in incompatible and differently-broken ways.** Decided
  2026-09-11. Both are **application-level**, so any direct SQL write bypasses them entirely —
  that is a finding for Act 3, not a defect to design around.

  | App | Pattern | How it fails |
  |---|---|---|
  | `patient-directory` | **Proposed:** SQL Server **temporal tables** (system-versioned) on `Patient` and `Insurance` only — added by one keen developer who has since left — plus `created_by`/`modified_by` stamps everywhere else | Era-exact: temporal tables shipped in SQL Server 2016. The history is genuinely un-tamperable by the app and captures **what changed and when, perfectly** — and records **no actor at all**. The `who` exists only where the app happened to stamp `modified_by` into the row. Sophisticated-looking, covers 2 tables of 9, fails ALCOA+ *Attributable* |
  | `referral-intake` | Side table `referral_status_history`, append-only-ish, JSON payload | Captures only the fields someone thought of, **and the actor is almost always `FIRST_SUPERUSER`**. Fails ALCOA+ *Attributable* and *Complete* |
  | `caretasks` | `updatedAt` and nothing else | No history. The honest baseline |

  📝 The newest app has the worst audit story while the 2016 app has the most sophisticated one.
  That inversion is true to life and is a post by itself. Two apps, two different routes to the
  same non-attributable dead end.

  **Login experience — three genuinely different flows, three routes to the same bug class.**

  | | `patient-directory` (2016) | `referral-intake` (2021) | `caretasks` (2024) |
  |---|---|---|---|
  | Flow | Full-page server-rendered POST. Username is `jsmith`, not email — AD habit. A vestigial **"Domain" dropdown** that no longer does anything | JSON API, email + password, token in `localStorage`, no page transition | **Identifier-first**: email → Continue → password on a second screen. Looks modern, looks like Auth0 |
  | Enumeration via | Distinct copy: *"User not found"* vs *"Incorrect password."* Plus a timing side channel — PBKDF2 runs only on a found user | UI shows a generic 400, but the **FastAPI error detail leaks in the response body**. `/docs` publicly exposed | On-screen copy is careful and generic — **the Continue step itself is the oracle**: known email advances, unknown errors |
  | Lockout | Untuned ASP.NET Identity default | None | None |

  📝 The newest, most thoughtfully-designed app has the same bug as the nine-year-old one, reached
  from the opposite direction, and **invisible to anyone auditing error strings** — which is how
  most people audit for this.

  Plus divergent password policies, session lengths, secret handling, and log formats.

- **2.5** **Data handling as-found: the team slings prod data.** Replaces the original
  synthetic-seeding plan. Prod is backed up nightly on cron — the team has *some* discipline —
  and those backups are **restored into `test` and onto developer workbenches**. Given *Why all of
  it is PHI*, this is a top-three finding in all three apps, not just the Rolodex: PHI crossing an
  environment boundary on a schedule, PHI at rest on unmanaged endpoints, and a backup path nobody
  ever classified as a data flow.

  **📝 Deferred post — *Obfuscation won't cut it*.** Scoped in a later discussion; registering the
  thesis so it doesn't get lost. Masking prod data for non-prod is the standard enterprise answer
  and it fails structurally, not occasionally: re-identification through linkage survives masked
  demographics (🔍 **R16**); Safe Harbor's 18 identifiers are hard to fully strip and free text
  defeats the attempt; the masking pipeline itself must read and hold prod data in the clear, so
  it is in scope; masking **fails silently**, producing data that looks masked and isn't; and
  preserving referential integrity so the app still works preserves exactly the linking structure
  that enables re-identification. Expert Determination (§164.514(b)(1)) is the only rigorous
  alternative and carries a recurring qualified-statistician cost per dataset (🔍 **R15**).
  🏛 **Masking is a process that must not fail. Synthetic generation is a structure that cannot.**
  That distinction — preventive control vs. careful procedure — is the same one that runs through
  hooks vs. `CLAUDE.md` in Act 0 and Azure Policy vs. written standards in Act 7.

  🛑 **Non-negotiable:** the *fiction* is prod data. **Every byte we generate is synthetic.** The
  practice is what's being modeled, not the payload. 📝 That even a teaching project doesn't get
  to touch the real thing is the paragraph that makes the point land.

- **2.6** **As-found architecture: three confidently-wrong documents.** Each team's legacy includes
  someone's attempt to explain the system, and the *genre* encodes the culture:
  - `patient-directory` — a Visio diagram exported to PNG, dated 2019, one box labeled
    `TODO: document this`. Describes a component removed in 2021.
  - `referral-intake` — a Jupyter notebook with a dataflow markdown cell and exploratory SQL.
    Accurate the day it was written; missing three tables now.
  - `caretasks` — an excellent README describing the *intended* architecture, roughly 70% of which
    was built, with nothing marking which 70%.

  📝 This makes 2.6 an **evidence** exercise rather than a drawing exercise: the deliverable is the
  *diff* between what three documents claim and what the code does. That is what "as-found"
  actually means, and it is the first time in the series a control gets built out of a
  discrepancy.

- **2.7** **The Coordinator Console** — `caretasks` builds it, last and deliberately. The newest
  team is enterprise-minded and keen to build something impressive on their platform, and by 2024
  the other two apps already exist to read from. A care coordinator's "my day" view joining:
  - open tasks (`caretasks`'s own database)
  - patient demographics (`patient-directory`'s database)
  - pending referrals (`referral-intake`'s database)

  The naive implementation is the one that actually happens — and it is **inconsistent**, because
  the two upstreams offer different affordances:
  - **`patient-directory` → via the Basic-auth REST API** (1.4), because the API exists and using
    it felt like the responsible choice. `caretasks` holds one shared service account's username
    and password in app settings.
  - **`referral-intake` → direct database read** with a shared connection string, because it
    exposes no API anyone asked for.

  Two mechanisms, two *different* attribution failures: every API read is attributed to one
  service user who is not a person, and every direct read is attributed to nobody at all. 📝 The
  team that did the "responsible" thing and the team that did the lazy thing end up in the same
  place, which is the argument for why this is an architecture problem rather than a discipline
  problem. Together they generate, at minimum:
  - cross-app data access with no minimum-necessary enforcement
  - every cross-app read attributed to a service account — so the change history from 2.4 records
    the **wrong actor**, and the two findings compound
  - the stress case for **Act 5.8**: a row-per-patient view where the authorization answer differs
    per row is exactly where role-based collapses
  - a concrete Act 7 test of what changes under managed identity and private endpoints

  Keep it thin: one page, three queries, no pagination, no caching.

  📝 *The dashboard is where your authorization model goes to die.*

**📝 Post 3:** *Three teams, three identity systems: how organizations actually get here*
**⏸ Checkpoint:** three apps live behind the allowlist, three logins, mess documented rather than
fixed.

---

### Act 3 — The reckoning *(assessment; deliberately zero code changes)*

The most valuable Act, and the one most projects skip. 📝 **Frame the post around the persona:**
the enterprise engineer handed this project, assembling the control matrix, discovering the cloud
of regulations they're standing under and exactly how far from compliant they are. Act 3 is the
"oh crap" moment, and it pairs with the Interlude — the Interlude describes the framework, Act 3
is where a real person walks into it.

- **3.1** **Data inventory and classification — two axes, and they answer different questions.**
  Conflating them is the mistake; doing only one of them is worse.

  **Axis 1 — scope, at system and record level.** *Is this in scope?* Binary, and the answer is
  yes, uniformly, for the two reasons in *Why all of it is PHI*
  ([`docs/research/01-regulatory-landscape.md`](docs/research/01-regulatory-landscape.md)). Run it expecting three buckets —
  PII, PHI, neither — and watch them collapse into one. 📝 The post should let the reader make the
  scoping argument first and then take it away; that sequence is the lesson, and skipping to the
  answer wastes it.

  **Axis 2 — exposure, column by column. Still required, and the collapse does not touch it.**
  *Which fields, for which role, in which context?* Not all PHI is equally sensitive: preferred
  name, SSN, diagnosis, and substance-use treatment history are all PHI and are not remotely the
  same thing — the last is not even under the same regime (**42 CFR Part 2** is stricter than
  HIPAA). Six things already in this plan depend on the column-level answer and cannot be decided
  without it:
  - **Minimum necessary** per role — the input to Act 5.8's authorization model
  - **Column-level encryption** choices (7.2)
  - **Which field changes must capture old → new values** (6.1) — not all of them
  - **Log and error-message scrubbing** — which fields must never appear
  - **Accounting of disclosures** — disclosed *what*, which is field-granular
  - **Export and reporting limits** — what may leave the system

  **Employee disclosure, and the ugly case.** In a care organization **staff are frequently also
  patients — of their own employer.** A coordinator viewing a colleague's record, or their own,
  through the normal application UI leaves a trail indistinguishable from legitimate work unless
  field-level classification exists to say otherwise. This is the canonical snooping scenario and
  it is likely what 🔍 **R13** surfaces when it goes hunting for access-control enforcement
  actions — the two threads reinforce each other.

  **Scope honesty:** masking, redaction, and differentiated employee disclosure are **discussed in
  detail, not necessarily demonstrated.** We decide what to build when we reach Act 5.8 and 7.2;
  the analysis is the deliverable here either way.

  Free-text notes get special attention on both axes; they *always* contain identifiers in
  practice, regardless of intent. The 2.5 backup path is a classified data flow here, not an ops
  detail.
- **3.2** **Threat model** (STRIDE) per app, plus the cross-app threats that exist only because
  there are three: credential reuse, orphaned accounts, no central revocation, and the Coordinator
  Console's service credential.
  - 📝 **Sidebar, first person:** the 2008 housing-crash layoff at a residential homebuilder. Ten
    minutes sitting in a vice president's office waiting for the IT lead to arrive — who was, it
    turned out, frantically revoking access across a cloud of non-centralized apps and servers,
    without a list. No central revocation is universally taught as a checkbox; this makes it a
    room with a clock in it. Maps to HIPAA §164.308(a)(3)(ii)(C), termination procedures.

    **The prose has to answer two questions the anecdote raises, or it's just a war story:**

    **How would an auditor ever find out?** Not by hearing the story. By **sampling**. The
    procedure is dull and completely effective: the auditor pulls the **termination list from HR**
    for the audit period, selects a sample, and for each departed person asks for evidence of
    access removal **per system** — a date, and something that proves it. A ticket. A log line. A
    screenshot of a disabled account. Three ways it falls apart, in ascending order of pain:
    1. You cannot produce per-system evidence, because there was never a list of systems.
    2. You produce it, and the revocation timestamps are *after* the termination date.
    3. The auditor runs a current user listing against each system and finds a live account
       belonging to someone who left fourteen months ago.

    The second route in is **access recertification**: if the org claims a quarterly access
    review, the auditor asks for the last four, signed. Missing or unsigned is a finding on its
    own. The third route is the one that actually ruins a year — an incident investigation finds
    the orphaned account in the forensics, at which point it stops being an audit finding and
    becomes a breach report. 🔍 **R9**

    In my case there was no ticket, no list, and no per-system timestamp. An auditor sampling that
    termination would ask when access was removed from each of the several dozen systems, and the
    honest answer was *we don't know, and we don't know what all the systems are.* The finding is
    not "you were slow." It is **"you cannot demonstrate that access was removed"** — which, under
    any evidence-based regime, is treated as equivalent to it not having happened.

    📝 **The first turn:** the cost of that afternoon in 2008 was never the ten minutes. It was
    that the company could not have proved, on any later day, that the access had actually been
    removed. The control is not revocation. The control is *demonstrable* revocation — and that
    distinction is the entire reason Act 6 exists.

    📝 **The second turn, and the reason this sidebar is a setup rather than a conclusion:** every
    instinct that story produces — *get a central directory, write a runbook, keep a list* — is
    aimed at a **process failure**, and it works, because in 2008 the company *had* the
    information and fumbled it. Then look at Contoso's external partner staff, where the departure
    happens inside an organization with no obligation to tell you. That is an **information
    failure**, and none of those instincts touch it. Discipline is not a weaker version of the
    answer; it is the wrong category of answer. The fix is federation, time-bounded access, and
    partner-side recertification — see *Why all of it is PHI* in
    [`docs/research/01-regulatory-landscape.md`](docs/research/01-regulatory-landscape.md), and Acts 5.1, 5.7 and 8.3.

    **And then what?** The consequences deserve more room than a sidebar — they are
    **Interlude II**, below.
  - Also here: **inconsistent email normalization** across the three apps (plus-addressing handled
    three different ways) means one human can silently create duplicate accounts, or two humans
    can collide. A control-matrix row, and a direct input to 5.4.
- **3.3** **Applicability analysis** — which regimes actually bind Contoso, which we adopt
  voluntarily, and why. **The research is already written**, in
  [`docs/research/01-regulatory-landscape.md`](docs/research/01-regulatory-landscape.md); 3.3 is where we *sign* it. The
  distinction matters: that doc assembles the evidence, this step records a decision Peter can
  defend, with the required-versus-voluntary line drawn explicitly. Claiming compliance you do not
  have is its own liability, and so is quietly adopting a control without saying it was optional.
  - **Includes the BAA *why*:** the mechanism by which HIPAA obligations flow downhill to vendors
    and their subcontractors. **This project never needs one** — synthetic data keeps us
    permanently out of scope, which is the clearest demonstration of why that rule is load-bearing
    beyond ethics. 🔍 **R3** is subject-matter research for 3.3 and 4.2, not an operational gate.
  - **Names the FDA predicate rule, or rules it out.** Part 11 does not apply on its own terms —
    **§ 11.1** reaches only records required by some other FDA regulation, which the *Scope and
    Application* guidance calls a *predicate rule*. 3.3 either adopts one or states plainly that
    none applies and Part 11 is therefore wholly voluntary for us. **Recommendation on the table:
    21 CFR Part 606 § 606.160**, with a blood program added to the Contoso fiction, because it is
    the strictest of the six candidates and needs no change to the care-delivery premise. The
    alternative is **§ 312.62** as a trial site, which trades retention severity for the currency
    of FDA's October 2024 clinical-investigations guidance. Constraint: **§ 607.65(f)** exempts
    transfusion-only services, so the fiction must include collection or processing.
  - 🏛 **The finding that makes this step cheap.** **§ 11.10(a)–(k) is predicate-independent** —
    the control list does not vary by which regulation dragged you in. The predicate moves exactly
    two dials: **which records are in scope**, and **how long the audit trail must survive**. So
    3.3's choice does not reshape Acts 5–7; it sizes **6.3's retention policy** and nothing else.
    A 10-year-plus floor under Part 606 against 2 years under Part 312.
  - **Blocked on three 🔍 rows** before it can be signed: **R23** (the enforcement-discretion
    language, verbatim, and whether the 2003 guidance still stands), **R24** (whether Part 606
    recordkeeping binds a transfusion-only service independently of Part 607 registration), and
    **R25** (CLIA as a second records regime if Contoso has a blood program).
  - 📝 Post 4 gets its sharpest paragraph from here: three of the six predicates require the record
    to **identify the person performing the work** — § 606.160(a)(1) and § 1271.270(a) say so in
    the predicate itself, not by inference from ALCOA+. That is the actor column, mandated. It is
    also exactly the field `referral-intake` fills with `FIRST_SUPERUSER`.
- **3.4** **Control matrix.** One row per control, mapped to HIPAA §164.312, Part 11 §11.10 /
  §11.50 / §11.70 / §11.200 / §11.300, Annex 11 draft chapters, ALCOA+ letters, NIST 800-63B AAL.
  Status: met / partial / gap. **Stays live for the rest of the project** as the spine of every
  later decision.
- **3.5** **Risk register** and prioritization.

**📝 Post 4:** *What an auditor would actually find in our three apps*
**⏸ Checkpoint:** `compliance/control-matrix.md` agreed as the project's source of truth.

---

### Interlude II — What a "citation" actually is *(no code, no cloud)*

Publishes as **Post 4.5**, immediately after the reckoning. *(Promoted 2026-09-11 from a sidebar in
Post 4 — it outgrew the slot.)* Interlude I asked *the rules say what, nobody says how*; this asks
*and what happens when you get it wrong*. The reader has just watched a control matrix fill with
gaps and is asking **so what?** — which is the only moment this post lands properly.

**What makes it worth writing:** unlike almost every other compliance topic, this one has
**public primary documents**. We can put real enforcement records on screen and read them, rather
than describing a process abstractly. 🔍 **R11**

**Structure:**

1. **The word is wrong.** Nobody at FDA issues a "citation." The reader arrives with one vague
   term and should leave with four or five precise ones. Opening on the imprecision is the hook.
2. **The ladder, per regulator**, each traced to its primary source: 🔍 **R8**
   - **FDA** — **Form 483** (inspectional observations, not a final determination) → **Warning
     Letter**, *published on FDA's website* → consent decree, injunction, seizure.
   - **HIPAA / OCR** — complaint or breach report → investigation → **civil money penalty** on a
     culpability-tiered structure (did not know / reasonable cause / willful neglect corrected /
     willful neglect uncorrected), or a **Resolution Agreement** with a multi-year **Corrective
     Action Plan** under monitored reporting.
   - **SOC 2 / ISO 27001** — a **qualified opinion** or logged nonconformity. Reaches you
     commercially, as a customer declining to renew.
   - **EU GMP** — **deficiencies** graded critical / major / other; critical can mean a statement
     of non-compliance.
3. **Read one real document, line by line.** A 483 and an OCR resolution agreement. 483 prose has
   a distinctive voice — *"Failure to exercise appropriate controls over computer systems…"* — and
   engineers have never seen what a finding actually looks like. This section is the post.
4. **Filter for our subject.** Find enforcement actions specifically about **access control,
   termination/deprovisioning, and audit trails**, not generic breaches, so the examples connect
   to Acts 5 and 6. Hardest research in the queue and the highest payoff. 🔍 **R13**
5. **What it costs, ultimately.** The headline penalty is rarely the big number. The big numbers
   are the **CAP** — years of mandated process, external monitoring, reporting obligations — plus
   breach-notification costs if it became a breach (individual notice, credit monitoring, media
   notice above 500 individuals, HHS reporting), legal fees, and deals that quietly stop closing.
   🔍 **R12** 🔍 **R14**

   And the tier that hurts is **willful neglect** — precisely where *"we had no way to know"*
   puts you. A documented process that failed sits in a materially better tier than no process at
   all. 📝 That single sentence is the commercial argument for everything in Acts 6 and 8.
6. **The asymmetry, stated honestly.** FDA and OCR publish; SOC 2 qualified opinions and ISO
   nonconformities are private contractual matters that never see daylight. You can study
   healthcare and pharma enforcement in detail and learn almost nothing from commercial audit
   failure — which quietly distorts what the whole industry thinks it knows.

⚠️ **Editorial note.** Editorial rule 4 governs characterizing vendors. Enforcement targets are a
different case — these are public records — but the post **quotes the published document and does
not editorialize beyond it**. Accuracy here matters more than anywhere else in the series.

**📝 Post 4.5:** *What a "citation" actually is, and what it costs*

---

### Act 4 — Buy vs build the identity layer

- **4.1** Requirements derived from Act 3 gaps: SSO, MFA, RBAC, org/tenancy model, audit export and
  retention, **BAA availability and on which tier**, data residency, session policy, step-up auth,
  e-signature support, and a migration path off three password stores. The BAA *how* — the terse
  steps — is a sidebar here: establish covered-entity vs business-associate posture → enumerate
  every vendor that creates, receives, maintains or transmits PHI, *including subcontractors* →
  confirm each offers a BAA and at what tier → execute → record in a vendor register with
  reference and scope → re-review at renewal and on any scope change.

- **4.2** **A brief vendor decision matrix — four entries, chosen for the axes they force:**

  | | Why it's on the list |
  |---|---|
  | **Auth0** | The incumbent by familiarity. The enterprise team knows it well — which is a legitimate operational-risk input, not a bias to apologize for, but is not the same thing as a decision |
  | **Microsoft Entra External ID** | The platform-native answer, which we must argue against **on the record** if we don't pick it |
  | **Keycloak** | Forces the **self-host axis**. Its BAA row reads *"N/A — you are your own business associate,"* converting a contract into an operational burden. The most instructive single cell in the table |
  | **Zitadel** | The SaaS-to-SaaS comparison against Auth0 on features and cost, and it self-hosts too — so it straddles the axis Keycloak anchors |

  **Rows:** **workforce vs. B2B partner identity in one tenant, and delegated administration** —
  internal staff and partner-org staff have different lifecycles and different administrators, and
  this is precisely where Auth0 Organizations, Entra External ID, Keycloak and Zitadel genuinely
  diverge · BAA availability + required tier ·
  PHI boundary · MFA / AAL per 800-63B · audit log
  retention and export path · tenancy and org model · fine-grained authorization story · migration
  path for PBKDF2 and bcrypt · tenant-as-code · Azure integration · cost at our scale ·
  operational burden · exit cost.

  **Plus one row that decides more real procurements than any technical criterion:
  🏛 corporate financial inertia.** We already spend on Azure. Incremental Azure spend flows
  through an existing contract, an existing PO, an existing cost center, and creates work for
  nobody. Opening a new vendor account means procurement, security review, a BAA negotiation,
  a new invoice path, and a new annual renewal to own. That is a real cost, it is rarely written
  down, and it is frequently decisive. 📝 Naming it explicitly — and pricing it — is more honest
  than the feature matrix it usually hides behind, and it is the strongest argument Entra External
  ID has.

- **4.3** Decision plus **ADR-0001**. **The outcome is genuinely open.** *(Amended 2026-09-11 —
  this previously read "Auth0 is pre-selected." It isn't. An ADR that reverse-engineers a
  justification is worse than useless, and Post 5 is only interesting if the decision is real.)*

**📝 Post 5:** *Buy vs build identity in a regulated shop*
**⏸ Checkpoint:** ADR-0001 merged, tenant provisioned with the chosen vendor.

---

### Act 5 — Strangle the auth, one app at a time

The longest Act; likely a four-post series.

- **5.1** Tenant design: **`test` and `prod` tenants** (matching our two-environment reality),
  applications, APIs, connections, Organizations for tenancy, RBAC model, Actions pipeline.
- **5.2** **Tenant-as-code** via the vendor's deploy CLI or Terraform provider. 🏛 Config drift in
  an IdP is an audit finding; clicking in a dashboard is not a control.
- **5.3** **`referral-intake` cuts over first.** *(Amended 2026-09-11 — this previously read
  `caretasks`.)* API-first JWT validation plus machine-to-machine tokens.

  🏛 **Choosing the pilot is a political decision wearing a technical costume**, and the post should
  say so. Engineering wants the **least-friction** app so the proof-of-concept succeeds.
  Leadership wants the **most alarming** app so the budget keeps flowing. Those usually point at
  different apps, and the argument between them is where migrations stall. Here they happen to
  agree, and `referral-intake` wins on both:

  | Least friction | Most alarming |
  |---|---|
  | Smallest codebase, fewest users | **`FIRST_SUPERUSER` from an env var** — a shared god account whose credential sits in config, and to which the audit trail attributes nearly everything |
  | API-first, so there is no session/cookie/SSR login UI to rewrite — you are replacing token *validation*, not a login *experience* | Publicly exposed `/docs`, no lockout at all, a token expiry nobody revisited |
  | Politically unowned: it "escaped from the data team as a POC." Nobody defends it | It is the intake path — the front door for new patient data |

  Two words to an executive — *shared admin account* — fund the rest of Act 5. 📝 We got lucky
  that both criteria agreed; the post should show how you'd argue it when they don't.

  **It also de-risks the longest dependency chain in the plan:** `referral-intake`'s audit-trail
  retrofit (6.1) is meaningless until attribution works, and attribution cannot work until its
  auth is cut over. Doing it first unblocks the most downstream work.
- **5.4** **User migration** — the genuinely hard part. The Users table carries no PHI, so it can
  move to the IdP wholesale; what it *does* carry is two populations with different lifecycles —
  internal staff and external partner staff — which have to land in different organization/tenancy
  structures rather than one flat pool. Then: bulk import vs lazy/trickle migration via a
  custom database connection. ASP.NET Identity's PBKDF2 and FastAPI's bcrypt have different import
  stories; one may force trickle migration. **Account linking**: the same human has three accounts
  across three apps, and reconciling them is a data problem, not an auth problem.

  **Test identities — two tiers, decided 2026-09-11:**

  | Tier | Count | Approach |
  |---|---|---|
  | Bulk synthetic, for the import exercise | dozens–hundreds | **`@example.com`** — RFC 2606 reserved, permanently undeliverable, and self-documenting as fake in any screenshot. Free |
  | Interactive — verification links, MFA enrollment, password reset, step-up | 6–10 | Real, **distinct**, deliverable addresses landing in one inbox. **iCloud+ Hide My Email** recommended (real `@icloud.com` addresses, nothing to normalize together, ~$1/mo). Free alternatives: SimpleLogin, addy.io |

  🛑 **Do not use plus-addressing for the account-linking exercise.** Plus-addresses are
  *normalizable*, the three apps and the IdP may disagree about how, and the exercise becomes a
  debugging session about subaddressing semantics instead of identity reconciliation. The
  disagreement is a **finding** (see 3.2), not a test fixture.

  🔍 **R6** Auth0 free/dev tenants are believed to send through a shared email provider with rate
  limits — fine for 6 accounts, not for bulk, which is another reason the bulk tier is
  undeliverable by design. Confirm at 4.3.

  ❌ HEY is not an option: HEY for You does not support aliases at all; only HEY for Domains does,
  via paid custom-domain "extensions." Plus-addressing on `hey.com` unconfirmed.

- **5.5** `patient-directory`: replace ASP.NET Core Identity with OIDC middleware. The oldest app
  and the hardest cutover — PBKDF2 hashes, the vestigial Domain dropdown, `jsmith`-style usernames
  that must map to email identities.
  - **And remove the Basic-auth API path from 1.4**, converting it to client-credentials. This is
    the single highest-risk step in Act 5: cutting over the *UI* while leaving the API accepting
    2019 passwords means the legacy auth is gone from view and fully alive underneath. 📝 A
    strangler that leaves a second door open hasn't strangled anything.
- **5.6** `caretasks` cuts over last — newest codebase and cleanest OIDC integration, but it owns
  the Coordinator Console and reads two other systems, so it is no longer "least coupled."
  - ⚠️ **Scope fence:** 5.6 cuts over **authentication only**. The Console's *authorization*
    problem is deferred to 5.8, which follows immediately — deliberately, so the ReBAC argument
    lands while the problem is still on screen.
- **5.7** MFA enforcement **differentiated by population** — internal staff and external partner
  staff do not get the same posture — plus **step-up authentication** before PHI access, idle and absolute session
  timeouts — HIPAA §164.312(a)(2)(iii) automatic logoff, Part 11 §11.300.
- **5.8** **Authorization beyond roles**, using the Coordinator Console as the forcing case. RBAC vs
  relationship-based (FGA/ReBAC) for "which clinician may see which patient." This is where the
  management-plane/data-plane distinction from 1.2 pays off: no amount of resource-tree RBAC
  answers a question that differs per row. 🏛 Why "minimum necessary" is an authorization-model
  problem, not a UI problem.

**📝 Posts 6a–6d:** tenant as code · the migration nobody warns you about · step-up auth for PHI ·
the dashboard is where your authorization model goes to die
**⏸ Checkpoints** after each app cuts over.

---

### Act 6 — Audit, evidence, and data integrity

- **6.1** **Application audit trail**: append-only, hash-chained, capturing who / what / when /
  old value → new value. Part 11 §11.10(e) — changes must never obscure prior values. The Annex 11
  draft devotes ~10 subsections to this. Maps directly onto ALCOA+.
  **Two retrofits, not one:**
  - `patient-directory` — temporal tables already give un-tamperable *what and when* on two tables.
    The work is adding the **actor** and extending coverage. A partial asset, not a blank slate.
  - `referral-intake` — the side table has an actor field that is almost always
    `FIRST_SUPERUSER`. The work is making attribution *mean* something, which can't happen until
    5.6 lands.
  - `caretasks` — greenfield, and the Console means its writes span three systems.
- **6.2** **IdP log streams** → Azure Event Hub → Log Analytics. 🔍 **R6** — Auth0 is believed to
  retain logs only ~30 days depending on plan, which would make export mandatory rather than
  optional. Verify per chosen vendor.
- **6.3** **Immutable retention**: Azure Blob immutability policies (WORM), Log Analytics data
  export, retention aligned to the record-retention requirement — and Part 11's rule that audit
  trails are kept at least as long as the records they describe.
- **6.4** Azure Monitor, KQL, workbooks, alerting. Microsoft Sentinel as the SIEM question.
- **6.5** Electronic signatures (Part 11 Subpart C), if Act 3.3 puts them in scope.
- **6.6** **Audit trail *review*.** Annex 11 requires periodic review, not merely capture — an
  unread audit log is a finding. Build the review process and its evidence.

**📝 Post 7:** *An audit trail that would survive an inspection*
**⏸ Checkpoint:** end-to-end evidence chain demonstrable for a single user action.

---

### Act 7 — Platform hardening

Where the duplicated per-app infrastructure becomes a real platform layer.

- **7.1** **Secrets**: Key Vault plus managed identity; eliminate every connection string from app
  settings. 🏛 Managed identity is the biggest philosophical difference in how Azure wants you to
  authenticate workloads — there is no secret to leak. Act 1.5's Entra auth for Azure SQL was the
  first taste; this is the full meal.
  - **The Neon connection strings are the exception.** Neon has no managed-identity sign-in, so
    `referral-intake` and `caretasks` still need a password. Each connection string lives as a Key
    Vault secret. The app's managed identity reads it (**Key Vault Secrets User** role) through a
    Key Vault reference, so no secret value sits in an app setting. Both hosting options support
    this:
    App Service uses `@Microsoft.KeyVault(SecretUri=…)`
    ([App Service](https://learn.microsoft.com/azure/app-service/app-service-key-vault-references#grant-your-app-access-to-a-key-vault)),
    and Container Apps uses a `keyVaultUrl` secret bound with `secretref:`
    ([Container Apps](https://learn.microsoft.com/azure/container-apps/manage-secrets#reference-secret-from-key-vault)).
    The secret still exists and can leak, unlike a managed-identity database login, and the
    control matrix records it that way. The vault lives in the torn-down resource group, so setup
    writes the secret again on every run.
  - **Local development doesn't use Key Vault.** The app reads the same `DATABASE_URL` either way.
    Locally, it comes from a gitignored `.env` that holds either the Docker Postgres string or the
    Neon string. The Neon project survives Azure teardown, so the `.env` string stays valid, and a
    Neon password reset means updating both `.env` and the Key Vault secret.
- **7.2** **Encryption at rest — two different stories.** Azure SQL: TDE on by default, CMK
  optional, what CMK actually buys and what it costs operationally. Neon: whatever the vendor
  provides, recorded as a vendor-managed control (🔍 **R17**). Plus TLS enforcement and
  column-level encryption for the most sensitive PHI.
- **7.3** **Network**: VNet integration, private endpoints, the Azure SQL databases off the public
  internet entirely, Front Door and WAF. The Neon databases sit outside Azure's network, so their
  network restriction is whatever Neon offers (🔍 **R17**). **The Act 1.7 IP allowlist gets replaced by real edge controls
  here** — and the control-matrix row that called it scaffolding gets closed out honestly.
- **7.4** **Workload identity**: GitHub Actions → Azure via OIDC federation. No stored cloud
  credentials anywhere.
- **7.5** **Governance**: Azure Policy as preventive control (expanded from the minimal cost-control
  policy in Act 1.1), Defender for Cloud, management groups, Cloud Adoption Framework landing
  zones. 🏛 Policy-as-preventive-control is how Azure expects compliance to be *enforced* rather
  than *audited after the fact*.
- **7.6** Backup, DR, RPO/RTO, and an actually-tested restore — **including who may restore, and to
  where**, which is the control that Act 2.5's nightly cron so thoroughly lacked.
  - **The Azure SQL restore drill costs money.** A restore always creates a new database, and the
    free tier applies only to new databases created as free, never to a restored one
    ([free tier limitations](https://learn.microsoft.com/azure/azure-sql/database/free-tier?view=azuresql#considerations-and-limitations)).
    The drill falls under the "ask before creating a billable resource" rule: state the expected
    cost, run the drill, verify, then delete the restored database straight away. With
    `AutoPause`, the source database's point-in-time restore window is 7 days
    ([FAQ](https://learn.microsoft.com/azure/azure-sql/database/free-tier-faq?view=azuresql#which-features-and-configurations-aren-t-supported)).

**📝 Post 8:** *From three snowflakes to a platform*
**⏸ Checkpoint:** control matrix re-run; gaps closed or consciously accepted.

---

### Act 8 — Validation and the evidence pack *(depth optional)*

- **8.1** CI/CD with change control: PR gates, environment promotion, signed commits, SBOM.
- **8.2** CSV / CSA: URS, FS, DS, IQ/OQ/PQ, requirements traceability matrix, GAMP 5
  categorization. 🏛 Why FDA's Computer Software Assurance shift matters — risk-based testing
  instead of documentation theater. Closes the loop with the Interlude post.
- **8.3** Access recertification, periodic review cadence, penetration test.
- **8.4** Assemble the inspection-ready evidence pack.

**📝 Post 9:** *What "validated" actually means, and what it costs*

---

## Discovered as we go

Deliberately unplanned; added when a real need appears, each with its own post:

- Caching — Azure Cache for Redis (session store? read-through? both?)
- Search — Azure AI Search, and the problem of indexing PHI
- PII/PHI detection — Azure AI Language / Text Analytics for health, for those free-text notes
- Rate limiting and abuse prevention
- Feature flags and safe rollout during the auth cutover

---

## Buy-vs-build register

One ADR each in `decisions/`, written when we reach it:

| Concern | Leading options |
|---|---|
| Identity provider | Auth0 · Entra External ID · Keycloak · Zitadel |
| Audit log | Hash-chain in-database (build) · OpenTelemetry + Log Analytics · purpose-built ledger |
| Secrets | Azure Key Vault · HashiCorp Vault |
| Authorization | Auth0 FGA · OpenFGA self-hosted · SpiceDB · app-level RBAC |
| Search | Azure AI Search · Postgres FTS · self-hosted OpenSearch |
| SIEM | Microsoft Sentinel · Log Analytics alone · third party |

---

## Verification

How we know each Act actually worked:

- **Act 0** — `claude` starts clean in each repo; `/context` lists the expected memory files;
  `/doctor` reports no config errors; the Microsoft Learn MCP server answers a live Azure question
  and closes at least one 🔍 row from this document.
- **Act 1** — App reachable over HTTPS **from an allowlisted address only**. `az deployment group
  what-if` reports **no changes** against deployed state, proving the Bicep is the source of truth.
  The resource group can be deleted and rebuilt from Bicep alone. A budget alert fires on a test
  threshold. Azure Policy blocks a deliberately oversized SKU.
- **Act 2** — Three apps, three distinct login flows, three databases (one Azure SQL, two
  Postgres on Neon). An account in one app demonstrably cannot authenticate to another. Each app's
  enumeration path is reproducible. The Coordinator Console renders a joined view, and its
  database reads are attributable to nobody.
- **Act 3** — Control matrix reviewed line by line; every "gap" row traceable to a specific
  citation and a risk-register entry. The 2.6 documentation diff is written down.
- **Act 4** — ADR-0001 states the decision, the alternatives, and reasoning a skeptic would need —
  including the financial-inertia row, priced.
- **Act 5** — Per app: login via the IdP succeeds; the legacy login path is *removed*, not hidden;
  **`patient-directory`'s Basic-auth API rejects a valid 2019 username/password pair**;
  a migrated user authenticates with their original password; MFA is enforced; session timeout
  observed empirically. One human's three accounts are linked to one identity.
- **Act 6** — Take one user action and produce the complete evidence chain: app audit row → IdP
  log → Log Analytics → immutable archive. Demonstrate that a prior value cannot be obscured and
  an audit row cannot be deleted.
- **Act 7** — Azure SQL databases unreachable from the public internet (proven). No secret in any app
  setting. The Act 1.7 allowlist is gone, replaced by real controls. An Azure SQL restore from backup
  succeeds, and an unauthorized restore is blocked. Neon restore is a vendor-managed control
  (🔍 **R17**).
- **Act 8** — Traceability matrix links each requirement to a test and to evidence.

---

## Open verification queue

Every 🔍 **R*n*** tag in this document resolves here. A tagged claim may shape the plan; it may not
enter a post, a control-matrix row, or an ADR until the row below is closed with a source. Most are
blocked on the Microsoft Learn MCP server (Act 0.3) — which is the concrete argument for doing that
first, and Act 0's verification criterion is that it closes at least one row.

| # | Question | Blocks | Source |
|---|---|---|---|
| **R1** | Azure SQL serverless auto-pause behavior, and the current free-tier grant | Act 1.1 cost model, Act 1.5 SKU choice | ✅ Closed by Learn MCP — see [R1 answer](#r1-answer) |
| **R2** | Azure Database for PostgreSQL Flexible Server stop/start window | Act 1.1, Act 2 cost model | ✅ Closed by Learn MCP — see [R2 answer](#r2-answer) |
| **R3** | Microsoft BAA coverage and the in-scope Azure service list | Act 3.3, Act 4.2, and service selection in Acts 6–7. **Not a gate on Act 1** — synthetic data means no BAA is ever required here | Learn MCP |
| **R4** | Azure platform-level DDoS protection (always-on, free?) vs DDoS Protection Network tier pricing | Act 1.7, Act 7.3 | Learn MCP |
| **R5** | Current recommended SQL Server client tooling now that Azure Data Studio is retired | Act 0.4 | ✅ Closed by Learn MCP. Azure Data Studio retired 2026-02-28; Microsoft's replacement is VS Code with the MSSQL extension ([ADS retirement](https://learn.microsoft.com/sql/tools/whats-happening-azure-data-studio?view=sql-server-ver17#replacement-options)). This project does not use VS Code, so the client is `sqlcmd` (Go), installed with `brew install sqlcmd` ([install](https://learn.microsoft.com/sql/tools/sqlcmd/sqlcmd-download-install?view=sql-server-ver17#download-and-install-sqlcmd-go)). The Orca plugin SeaQull, which signs in with Entra ID, is evaluated in MSS-15 |
| **R6** | Auth0 dev-tenant email sending limits; log retention by plan | Act 5.4 test identities, Act 6.2 export design | Vendor docs, at 4.3 |
| **R7** | Compliance-vendor characterizations — who sells what, accurately | Interlude post (Editorial rule 4) | Vendor sites, analyst coverage |
| **R8** | The escalation ladder per regulator: FDA 483 → Warning Letter → consent decree; OCR complaint → CMP or Resolution Agreement; EU GMP deficiency grading. What triggers each rung, expected response, timelines | Interlude II §2 | FDA, HHS/OCR, EMA |
| **R11** | Confirm the public primary-document sources exist and are currently accessible: FDA Warning Letter database, OCR enforcement / resolution agreements, the HHS breach portal (500+ individuals), EudraGMDP non-compliance register | Interlude II — the whole post depends on this | Direct |
| **R12** | **Current inflation-adjusted HIPAA civil money penalty tiers.** Adjusted annually — never quote from memory | Interlude II §5 | eCFR / HHS |
| **R13** | Real enforcement actions specifically about **access control, termination/deprovisioning, or audit trails** — not generic breaches. Hardest row in the queue, highest payoff | Interlude II §4, and it validates Acts 5–6 | FDA WL database, OCR actions |
| **R14** | Typical CAP duration and what monitored reporting actually entails in practice | Interlude II §5 | OCR resolution agreements |
| **R15** | The 18 Safe Harbor identifiers verbatim (§164.514(b)(2)), the bar on derived re-identification codes, and what Expert Determination (§164.514(b)(1)) actually requires and costs | *Why all of it is PHI* in `docs/research/01-regulatory-landscape.md`; Act 3.1; the obfuscation post | eCFR, HHS de-identification guidance |
| **R16** | Re-identification-by-linkage evidence. Sweeney's *Simple Demographics Often Identify People Uniquely* claims ~87% of the US population unique on {5-digit ZIP, gender, DOB}; Golle (2006) revised it to ~63% on 2000 census data. **Cite both and the dispute** — do not quote a single figure | The obfuscation post | Primary papers |
| **R23** | *Part 11 Scope and Application* — the enforcement-discretion language **verbatim** (it covers validation, audit trail, record retention and record copying, the four Act 6 is built on), plus confirmation the 2003 guidance is unrevised | Act 3.3's required-vs-voluntary split; Act 6 scope | FDA guidance page |
| **R24** | Whether **21 CFR Part 606 recordkeeping** binds a transfusion-only service independently of Part 607 registration. § 607.65(f) is a *registration* exemption; Part 606 applicability runs through its own scope provisions | Act 3.3; sizes the Contoso blood-program fiction | eCFR Part 606 scope, § 606.3 |
| **R25** | If Contoso has a blood program, **CLIA (42 CFR Part 493)** layers a second records regime on Part 606. Scope and record requirements | Act 3.3; Act 3.4 matrix columns | eCFR 42 CFR 493; CMS |
| **R9** | Standard audit procedure for termination sampling and access recertification — sample sizes, evidence accepted | Act 3.2, Act 8.3 | Audit guidance |
| **R17** | Neon's security controls: encryption at rest, TLS enforcement, network restriction (IP allow-listing on the free plan?), backup/restore, audit or log export | Act 6 evidence chain, Act 7.2, Act 7.3, Act 7 verification | Neon docs |
| **R10** | Confirm Azure budgets alert but do not enforce, and identify what *does* hard-stop spend (if anything) | Act 1.1 — the whole cost strategy | ✅ Closed by Learn MCP — see [R10 answer](#r10-answer) |

### R1 answer

Closed by the Microsoft Learn MCP server, the first row it closed.

- **Auto-pause.** A General Purpose serverless database pauses when it has zero sessions and zero
  user CPU for the whole auto-pause delay. The delay defaults to 60 minutes, its minimum is 15,
  its maximum is 10,080 (7 days), and `-1` disables it. While paused, compute costs nothing and
  only storage is billed. Resume takes about a minute. Sources:
  [serverless overview](https://learn.microsoft.com/azure/azure-sql/database/serverless-tier-overview?view=azuresql#overview),
  [auto-pause](https://learn.microsoft.com/azure/azure-sql/database/serverless-tier-auto-pause-resume?view=azuresql#auto-pause),
  [latency](https://learn.microsoft.com/azure/azure-sql/database/serverless-tier-auto-pause-resume?view=azuresql#latency).
- **What stops it pausing.** Any open connection, including an idle SSMS or VS Code session or an
  app connection pool. Also geo-replication, failover groups, long-term backup retention and DNS
  aliases. Act 1 must not enable LTR on this database.
  [Features that prevent auto-pause](https://learn.microsoft.com/azure/azure-sql/database/serverless-tier-auto-pause-resume?view=azuresql#auto-pause).
- **Free-tier grant.** Each free database gets 100,000 vCore-seconds of compute, 32 GB of data and
  32 GB of backup storage every month for the lifetime of the subscription. The allowance resets
  on the first of each calendar month and unused seconds don't carry over. A subscription can have
  up to 10 free databases. It is General Purpose serverless with no SLA.
  [Free tier](https://learn.microsoft.com/azure/azure-sql/database/free-tier?view=azuresql),
  [FAQ](https://learn.microsoft.com/azure/azure-sql/database/free-tier-faq?view=azuresql#free-tier-and-eligibility).
- **The hard ceiling for Act 1.1 item 4.** Created with `--use-free-limit true
  --free-limit-exhaustion-behavior AutoPause`, the database pauses until next month once the grant
  runs out, so it can't bill compute. This is a real spend stop at the SKU level, unlike budgets
  (✅ **R10**). Switching to `BillOverUsage` can't be undone. Leaving out `--use-free-limit`
  creates a billable database. On free databases the idle delay is fixed at 15 minutes.
  [Considerations and limitations](https://learn.microsoft.com/azure/azure-sql/database/free-tier?view=azuresql#considerations-and-limitations),
  [Create a database](https://learn.microsoft.com/azure/azure-sql/database/free-tier?view=azuresql#create-a-database).
- **Constraints on the teardown model.** The free tier applies only to a new database, so a
  restored or converted database can't use it. After you delete a free database, its slot can take
  up to an hour to become free again. With `AutoPause`, a free database is capped at 4 vCores and
  32 GB, keeps point-in-time restore for 7 days, uses locally redundant backups only, and can't
  join an elastic pool or failover group. This matters for Act 7's restore drill.
  [FAQ — unsupported features](https://learn.microsoft.com/azure/azure-sql/database/free-tier-faq?view=azuresql#which-features-and-configurations-aren-t-supported).

### R2 answer

Closed by the Microsoft Learn MCP server. Azure Database for PostgreSQL Flexible Server has
**no auto-pause.** The **General Purpose** that R1 refers to is an Azure SQL Database service tier.
Postgres also has a tier called General Purpose, but it is a different product with no serverless
option.

- **No serverless tier.** Flexible Server offers three provisioned tiers: Burstable, General
  Purpose and Memory Optimized. None of them scales or pauses on idle.
  [Compute options](https://learn.microsoft.com/azure/postgresql/compute-storage/concepts-compute).
- **Manual stop only.** Stopping the server ends compute billing immediately; storage is still
  billed. Azure starts the server again automatically after seven days, and it can also start a
  stopped server briefly for monthly maintenance.
  [Overview — stop and start](https://learn.microsoft.com/azure/postgresql/overview#stop-and-start-server-to-lower-tco),
  [Limits — stop/start](https://learn.microsoft.com/azure/postgresql/configure-maintain/concepts-limits#stopstart-operations),
  [Stop a server](https://learn.microsoft.com/azure/postgresql/configure-maintain/how-to-stop-server#steps-to-stop-a-server).
- **Scheduled stop/start** uses automation tasks, which are Logic Apps workflows billed on the
  Consumption plan.
  [Automation tasks](https://learn.microsoft.com/azure/postgresql/integration/create-automation-tasks).
- **Free grant.** The free account includes 750 hours a month of Burstable B1MS, 32 GB of storage
  and 32 GB of backup storage for 12 months. Unlike the Azure SQL grant, it doesn't last for the
  lifetime of the subscription. Learn names no setting that stops billing at the limit.
  [Free account](https://learn.microsoft.com/azure/postgresql/configure-maintain/how-to-deploy-on-azure-free-account).
- **Consequence for Act 2.** The two Postgres apps don't use Azure Database for PostgreSQL; they
  run on Neon's free plan, which has a hard ceiling (see the Neon paragraph under *`patient-directory` is SQL Server, not Postgres*).

### R10 answer

Closed by the Microsoft Learn MCP server. Budgets notify and never stop spend. The free account's
spending limit is the only account-level stop, and it ends when the account is upgraded.

- **Budgets don't enforce.** "Resources aren't affected, and your consumption isn't stopped."
  Cost data arrives 8–24 hours late, budgets are evaluated every 24 hours, and email goes out
  within an hour of evaluation, so an alert can trail the spend by more than a day. A new
  subscription can wait up to 48 hours before budgets work at all.
  [Create and manage budgets](https://learn.microsoft.com/azure/cost-management-billing/costs/tutorial-acm-create-budgets).
- **A budget can trigger an action group** at subscription or resource group scope, which can run
  automation to stop resources. That is a reactive stop with the same day-or-more lag.
  [Trigger an action group](https://learn.microsoft.com/azure/cost-management-billing/costs/tutorial-acm-create-budgets#trigger-an-action-group).
- **The spending limit is the only account-level stop.** It is on by default for the free account,
  equals the credit (USD 200), and can't be changed, only removed. When the credit runs out,
  deployed services are disabled for the rest of the billing period: VMs are stopped and
  deallocated and storage becomes read-only. Pay-as-you-go subscriptions can't have one.
  [Azure spending limit](https://learn.microsoft.com/azure/cost-management-billing/manage/spending-limit).
- **The free account's stop expires at 30 days.** The credit lasts 30 days, after which Azure
  disables the subscription. Continuing means upgrading to pay-as-you-go, which removes the
  spending limit. Resources that were disabled for running out of credit come back on upgrade and
  start billing.
  [Reactivate a disabled subscription](https://learn.microsoft.com/azure/cost-management-billing/manage/subscription-disabled#your-credit-is-expired),
  [Upgrade](https://learn.microsoft.com/azure/cost-management-billing/manage/upgrade-azure-subscription).
- **What hard-stops spend after the upgrade.** Nothing at the account level. Three controls remain:
  Azure Policy `deny`, which rejects a non-compliant request with `403` before it reaches the
  resource provider; SKU-level ceilings such as Azure SQL's free-tier `AutoPause` (R1); and
  teardown.
  [Deny effect](https://learn.microsoft.com/azure/governance/policy/concepts/effect-deny).
- **Free-tier boundaries.** USD 200 credit for 30 days, any service except third-party Marketplace
  purchases. Then 12 months of limited quantities of some services, such as 750 hours a month of
  B1s, B2pts v2 or B2ats v2 VMs, plus always-free services. Free quantities reset monthly and don't
  roll over; usage beyond them bills at pay-as-you-go rates. The Azure SQL grant (R1) lasts the
  life of the subscription; the Postgres grant (R2) lasts 12 months.
  [Create free services](https://learn.microsoft.com/azure/cost-management-billing/manage/create-free-services),
  [Avoid charges](https://learn.microsoft.com/azure/cost-management-billing/manage/avoid-charges-free-account).
- **Consequence for Act 1.1.** The guardrail hierarchy stands as written: budgets for notice,
  Policy and SKU ceilings for prevention, teardown as the primary control. The VM-size allow-list
  in `contoso-base-infra/guardrails/` is the three free-account sizes above.

## Sources

- [HIPAA Security Rule update delayed until 2027 — Clark Hill](https://www.clarkhill.com/news-events/news/hipaa-security-rule-update-delayed-until-2027/)
- [Proposed HIPAA Security Rule update — Compliancy Group](https://compliancy-group.com/proposed-hipaa-security-rule-update-2026/)
- [Audit trails for 21 CFR Part 11 & Annex 11 — IntuitionLabs](https://intuitionlabs.ai/articles/audit-trails-21-cfr-part-11-annex-11-compliance)
- [ALCOA & ALCOA+ principles — TotalLab](https://totallab.com/resources/alcoa-principles/)
- [EU GMP Annex 11 (Draft 2025) — ECA Academy](https://www.gmp-compliance.org/guidelines/gmp-guideline/eu-gmp-annex-11-draft-2025-computerised-systems)
- [Annex 11 revision: computerised systems, data integrity and AI — MFLRC](https://mflrc.com/article/eu-gmp-annex-11-revision-2026)
- [Auth0 HIPAA compliance: BAA, PHI, configuration — Accountable](https://www.accountablehq.com/post/auth0-hipaa-compliance-baa-phi-and-configuration-guide)
- [Can I create email aliases? — HEY Help](https://help.hey.com/article/928-can-i-create-email-aliases)
- [Claude Code — memory and CLAUDE.md resolution](https://code.claude.com/docs/en/memory)
- [Claude Code — settings files and precedence](https://code.claude.com/docs/en/settings)
- [Microsoft Learn MCP Server developer reference](https://learn.microsoft.com/en-us/training/support/mcp-developer-reference)
- [Auth0 MCP Server](https://github.com/auth0/auth0-mcp-server)
- [Azure MCP Server — get started](https://learn.microsoft.com/en-us/azure/developer/azure-mcp-server/get-started)
- [jasontaylordev/CleanArchitecture](https://github.com/jasontaylordev/CleanArchitecture)
- [fastapi/full-stack-fastapi-template](https://github.com/fastapi/full-stack-fastapi-template)
