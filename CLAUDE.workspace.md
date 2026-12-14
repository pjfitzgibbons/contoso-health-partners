# Contoso Health Partners — workspace instructions

Applies to all five repos under `~/programming/ms-security/`. Repo-specific conventions live in
each repo's own `CLAUDE.md`.

## What this is

A **teaching project, blogged as it happens**: three legacy apps with three separate hand-rolled
auth systems, consolidated onto a compliant identity platform on Azure. Roadmap and regulatory
analysis in `ms-security-docs/PLAN.md` — read it before proposing work.

## Where we are

**Act 0 — workbench.** Nothing deployed. No Azure account exists yet. Of the five repos,
`ms-security-docs` is published and `contoso-base-infra` exists locally (2026-12-12).

- [x] **0.1** Speculative scaffold removed; workspace emptied.
- [x] **0.2** `ms-security-docs` created. `PLAN.md`, `CLAUDE.workspace.md`, `.gitignore` committed.
      `~/programming/ms-security/CLAUDE.md` symlinked to `CLAUDE.workspace.md` so all five repos
      inherit it by ancestor lookup.
      Published 2026-09-11 as **`pjfitzgibbons/contoso-health-partners`** (public). Local directory
      names serve the fiction, GitHub names serve discovery — see PLAN.md *Repo naming*.
- [x] **0.3** Claude Code config, one piece at a time with rationale before each.
      **Config resolution** (observed on v2.1.289; table in PLAN.md Act 0.3): `CLAUDE.md` and
      `.mcp.json` inherit from ancestor directories; `settings.json` is read from the launch
      directory only. So each repo carries its own `settings.json`, and no `.mcp.json` goes at the
      workspace root, where it would reach every repo. Never put a credential in `.mcp.json` — it
      is committed to a public repo.
  - [x] **`.mcp.json` — Microsoft Learn MCP**, approved in `settings.local.json`
        (`enabledMcpjsonServers`). Detail in PLAN.md 0.3.
  - [x] **`.mcp.json` — wp-blockmarkup MCP** (`npx wp-blockmarkup-mcp`, local process, no auth,
        no charge). Added 2026-09-22 for the W1 publish: it checks Gutenberg markup against the
        block schemas the site actually registers, rather than against the handbook. Unlike the
        Learn server this one runs code on the machine — the trade Peter accepted knowingly.
  - [x] **`PreToolUse` attribution hook** — `.claude/hooks/no_ai_attribution.py` + its test,
        wired by `.claude/settings.json` (matcher `Bash`, exit 2 blocks). `dogfood.sh` is the
        end-to-end check; Peter runs it, it is not part of the unit suite. Detail in PLAN.md 0.3.
  - [x] `.claude/settings.json` — shared = rules and enforcement, local = trust and convenience
        (`deny` wins from any file). Detail in PLAN.md 0.3.
  - [x] **Post W1 published 2026-09-22** — `blog/w1-blocking-ai-attribution-in-git-commits.md`,
        pushed live by the `wp-publish` skill. Drafted 2026-09-12; posting deferred 2026-09-14
        until Peter had run Claude with the settings loaded for a while. Setup post → W2.
        Thesis to revisit: the user must understand every configuration layer that
        touches an outcome they will defend — harness default, `attribution`,
        `includeGitInstructions`, `CLAUDE.md`, the hook, and the launch directory that scopes
        them.
  - [x] `.claude/skills/` — **`wp-publish` written 2026-09-22**: Markdown in `blog/` is the
        source of truth, WordPress is a rendering target. The application password lives in
        `~/.config/wp-publish/netrc` (mode `0600`), outside every repo by design. Deferred skills:
        PLAN.md 0.3. `issue-triage` dropped: Orca and Jira `MSS` cover triage.
  - [x] Specialists — user-scope in `~/.claude/agents/` so every repo shares them (list and
        roles in PLAN.md 0.3). **Their instructions for this workspace are in
        `ms-security-docs/docs/agents/<specialist>.md`**, which each reads before starting.
        Convention: `~/.claude/specialists/README.md`. Custom subagents receive the full
        `CLAUDE.md` hierarchy, so all of them get this file (via the `ms-security/CLAUDE.md`
        symlink), with its *naive-on-purpose* fence and no-attribution rule. Only the built-in
        Explore and Plan agents skip it.
  - [x] `.claude/rules/` — path-scoped; `blog-voice.md` (scoped to `blog/**`). Per-app rules and
        where workspace-wide rules live: deferred to Act 1 (PLAN.md 0.3).
  - [x] **First MCP verification:** ✅ **R1** closed 2026-12-12 — PLAN.md *R1 answer*.
- [x] **0.4** Toolchain installed 2026-12-12: `az` 2.94.1, Bicep 0.49.2 (via `az`), .NET SDK 10 + 11,
      `sqlcmd` (Go) 1.11.0 (R5 closed; SeaQull evaluation is MSS-15). `.claude/settings.json` asks
      before any `az` command. `psql` deferred to Act 2.
- [x] **0.5** **Tracking is the Jira project `MSS`** (peterfitzgibbons.atlassian.net), one project
      for every repo: component = repo, fix version = Act. Scheme in
      `docs/adr/0003-jira-tracking.md`. Do not file work as GitHub issues. Harness and IDE building
      is not tracked; Orca covers it. Size is `Story point estimate`, on every work type (2026-12-13).
- [x] **0.6** Moved to Act 1 (2026-12-13), decided 2026-12-14: a **new umbrella repo
      `ms-security`** at `~/programming/ms-security/` holds the docs repo and each app repo as
      submodules, plus the workspace `CLAUDE.md`, shared `.claude/rules/` and the hub README.
      Steps: `docs/repo-migration-plan.md`; PLAN.md *0.6*, *1.0*.

Update this section at every ⏸ checkpoint. Keep it to a resume point — narrative, decisions and
detail belong in `ms-security-docs/PLAN.md`.

## Acts 1–3 are naive on purpose

The three apps start insecure and inconsistent *by design*. That is the subject matter, not a
defect. Until Act 5, do **not**:

- add MFA, SSO, or centralized auth to the legacy apps
- unify the three user tables, session models, or password policies
- "clean up" divergent conventions between repos

Weaknesses found in Acts 1–3 get **recorded in the control matrix**, not fixed. If something
looks badly wrong, say so and add a row — don't repair it.

## Working agreement

- **Explain before doing.** State why a step exists before giving the command.
- **Peter runs the commands.** Hand him the command rather than executing it — except for reads,
  inspections, and cleaning up your own mess.
- **No speculative files.** Never create a directory or file until something goes in it.
- **All scratch and proposal files go in `.tmp/`.** `.tmp/` is gitignored; use it for all scratch, draft, and proposal files rather than other temp locations.
- **Stop at checkpoints.** Don't chain multiple Acts in one turn.
- **Cite or flag.** Regulatory and Azure claims get a source, or get marked as unverified.
- Mark Azure design rationale with 🏛 and blog-worthy moments with 📝.

## Hard rules

- **An AI is never an author and never signs.** No `Co-Authored-By`, `Signed-off-by`,
  `Assisted-by`, `Claude-Session` or "Generated with" line may name an AI, in a commit, a squash
  commit, a PR description or a document. Peter is the sole author of record. He owns every
  decision here and must be able to explain and defend all of it: in a regulated context,
  authorship of a change record is a control, not a courtesy. AI use is disclosed once, in each
  repo's README, not per commit. This follows the Linux kernel: "AI agents MUST NOT add
  Signed-off-by tags"
  ([coding-assistants](https://docs.kernel.org/process/coding-assistants.html#signed-off-by-and-developer-certificate-of-origin)),
  and its `Assisted-by` tag was dropped in commit `1e035297ffda` (2026-10-14) because it carried
  no signal. `attribution` in `.claude/settings.json` is empty, and the
  `.claude/hooks/no_ai_attribution.py` hook blocks a commit or PR description that names an AI.
- **Never use real PHI or PII.** Synthetic data only, everywhere, including local dev.
- **Never commit secrets.** No connection strings, keys, or tokens in any repo.
- **Never create a billable Azure resource without asking first**, and always state the expected
  cost. No budget is approved yet.
- **Never put PHI in the identity provider.** Auth0 holds identifiers and authorization facts;
  PHI stays in the app databases.
- Prefer the Microsoft Learn MCP server over recalled knowledge for Azure specifics.

## Layout

`~/programming/ms-security/` is a workspace, not a repo. It holds five independent repos:

| Repo | Contents |
|---|---|
| `ms-security-docs` | Plan, blog drafts, ADRs, compliance matrix, runbooks |
| `contoso-base-infra` | Bicep — subscription-wide guardrails and, from Act 7, the platform layer |
| `caretasks` | TypeScript / Next.js — care-coordinator task tracker |
| `patient-directory` | C# / ASP.NET Core — the Rolodex |
| `referral-intake` | Python / FastAPI — intake forms |

<!-- This file is the symlink target for ~/programming/ms-security/CLAUDE.md.
     Keep it under ~200 lines; it loads into every session in every repo. -->
