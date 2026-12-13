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
- [~] **0.3** Claude Code config, one piece at a time with rationale before each.
      **Config resolution, verified 2026-09-12:** `CLAUDE.md` inherits from ancestor directories;
      `.mcp.json` and `settings.json` do **not** — they anchor to the directory Claude launches
      from. So each repo carries its own, and launching from the workspace root loads no MCP
      servers at all. Never put a credential in `.mcp.json` — it is committed to a public repo.
  - [x] **`.mcp.json` — Microsoft Learn MCP** (`https://learn.microsoft.com/api/mcp`, streamable
        http, no auth, no charge; verified against Microsoft docs). Written and committed
        2026-09-12. Approved and loaded 2026-09-12 (`enabledMcpjsonServers` in
        `settings.local.json`); it closed ✅ **R1** on 2026-12-12.
  - [x] **`.mcp.json` — wp-blockmarkup MCP** (`npx wp-blockmarkup-mcp`, local process, no auth,
        no charge). Added 2026-09-22 for the W1 publish: it checks Gutenberg markup against the
        block schemas the site actually registers, rather than against the handbook. Unlike the
        Learn server this one runs code on the machine — the trade Peter accepted knowingly.
  - [x] **`PreToolUse` attribution hook** — `.claude/hooks/no_ai_attribution.py` + its test,
        wired by `.claude/settings.json` (matcher `Bash`, exit 2 blocks). Written, tested, and
        live 2026-09-12; rewritten from bash to Python 2026-09-22, 18 cases in 6 methods.
        `dogfood.sh` is the end-to-end check — a real session in a throwaway repo, told to commit
        with attribution; Peter runs it, it is not part of the unit suite. Memory is context and
        can be ignored; a hook cannot. Each app repo will carry a copy — `settings.json` does
        not inherit.
  - [x] `.claude/settings.json` — `attribution` off, `deny` for secret paths and `git push`,
        minimal shared `allow`, no `env`. Verified live 2026-09-12. Rule: shared = rules and
        enforcement, local = trust and convenience (`deny` wins from any file).
  - [x] **Post W1 published 2026-09-22** — `blog/w1-blocking-ai-attribution-in-git-commits.md`,
        pushed live by the `wp-publish` skill. Drafted 2026-09-12; posting deferred 2026-09-14
        until Peter had run Claude with the settings loaded for a while. Setup post → W2.
        Thesis to revisit: the user must understand every configuration layer that
        touches an outcome they will defend — harness default, `attribution`,
        `includeGitInstructions`, `CLAUDE.md`, the hook, and the launch directory that scopes
        them.
  - [~] `.claude/skills/` — **`wp-publish` written 2026-09-22**: Markdown in `blog/` is the
        source of truth, WordPress is a rendering target. The application password lives in
        `~/.config/wp-publish/netrc` (mode `0600`), outside every repo by design. **← resume here** — still to write: deploy
        runbook, control-matrix update, blog drafting, `issue-triage` (sizing, the >5 split, the
        sub-task body, labels, add-to-project — **waits for the project to exist**).
  - [~] Specialists — **four written 2026-10-10**, user-scope in `~/.claude/agents/` so every
        repo shares them: `security-officer` (the CSO; absorbs the planned compliance-auditor and
        security-reviewer, so those two are dropped), `implementer` (lead engineer),
        `graphic-designer`, `technical-writer`. **Their instructions for this workspace are in
        `ms-security-docs/docs/agents/<specialist>.md`**, which each reads before starting.
        Convention: `~/.claude/specialists/README.md`. Custom subagents receive the full
        `CLAUDE.md` hierarchy, so all of them get this file (via the `ms-security/CLAUDE.md`
        symlink), with its *naive-on-purpose* fence and no-attribution rule. Only the built-in
        Explore and Plan agents skip it. **Still open:** `azure-architect`, kept separate
        from `implementer` on purpose — deciding a topology and building it are different jobs
        with different review standards.
  - [~] `.claude/rules/` — path-scoped, so each app's team culture loads only for its files.
        `blog-voice.md` (scoped to `blog/**`) written 2026-09-22; the per-app rules wait for the
        app repos to exist.
  - [x] **First MCP verification:** ask it ✅ **R1** — does Azure SQL Database serverless
        auto-pause, and what is the current free-tier grant? Act 0's exit criterion is that the
        server closes at least one 🔍 row. Closed 2026-12-12 — PLAN.md *R1 answer*.
- [x] **0.4** Toolchain installed 2026-12-12: `az` 2.94.1, Bicep 0.49.2 (via `az`), .NET SDK 10 + 11,
      `sqlcmd` (Go) 1.11.0 (R5 closed; SeaQull evaluation is MSS-15). `.claude/settings.json` asks
      before any `az` command. `psql` deferred to Act 2.
      Present: `node` 21, `python3`, `docker`, `git` 2.39, `uv` 0.11.7, **`gh` 2.102.0 (authenticated)**.
- [~] **0.5** **Tracking is the Jira project `MSS`** (peterfitzgibbons.atlassian.net), one project
      for all four repos: component = repo, fix version = Act. Scheme in
      `docs/adr/0003-jira-tracking.md`. Do not file work as GitHub issues. Harness and IDE building
      is not tracked; Orca covers it. **Open:** `Story Points` is not on the MSS screens yet.
- [ ] **0.6** Hub README for `contoso-health-partners` — deferred until Act 0 is otherwise done, so
      it can describe a finished workbench rather than a plan.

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

- **An AI is never an author; it is recorded as the tool that generated the work.** This follows
  the Linux kernel's rule for AI coding assistants
  ([coding-assistants](https://docs.kernel.org/process/coding-assistants.html)). No
  `Co-Authored-By`, `Signed-off-by`, `Claude-Session` or "Generated with" line may name an AI, in a
  commit, a PR description or a document. Peter is the sole author of record. He owns every
  decision here and must be able to explain and defend all of it: in a regulated context,
  authorship of a change record is a control, not a courtesy. Every commit Claude makes ends with
  `Assisted-by: AGENT_NAME:MODEL_VERSION`, for example `Assisted-by: Claude:claude-opus-5-5`, which
  Claude Code adds through `attribution.commit` in `.claude/settings.json`. The
  `.claude/hooks/no_ai_attribution.py` hook blocks a commit that names an AI as an author or lacks
  the trailer.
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
