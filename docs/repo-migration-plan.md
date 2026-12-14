# Repo migration plan: umbrella repo `ms-security` (MSS-16, Act 1.0)

Decided 2026-12-14: a **new umbrella repo `ms-security`** holds the workspace folder
`~/programming/ms-security/`. The docs repo stays a separate repo and becomes one of its
submodules. Each step names who runs it: **P** = Peter (push, merge, commit via Orca), **C** = Claude.

## Target

```
GitHub                                      Local: ~/programming/ms-security/  (git repo = umbrella)
pjfitzgibbons/ms-security      umbrella     ├── README.md            hub README (moves here from docs repo)
pjfitzgibbons/contoso-health-partners       ├── CLAUDE.md            real file, was a symlink
                               docs repo    ├── .claude/rules/       workspace-wide rules, real files
pjfitzgibbons/contoso-base-infra            ├── ms-security-docs/    submodule → contoso-health-partners
pjfitzgibbons/contoso-patient-directory     ├── contoso-base-infra/  submodule
  (Act 1, later submodule)                  └── patient-directory/   submodule, added when it exists
```

- `docs/` stays inside the docs repo (`ms-security-docs/docs/`). It does not move.
- The umbrella root carries **no `.mcp.json`**: it would reach every repo below it (PLAN.md 0.3,
  config-resolution table). Each repo keeps its own `.claude/settings.json`; `settings.json` is read
  from the launch directory only.
- The umbrella pins each submodule at a commit; a tag per Act records the five-repo state.

## Open decisions

| # | Decision | Default if unanswered |
|---|---|---|
| D1 | Does the docs repo keep the GitHub name `contoso-health-partners`? | Keep; the hub README moves to the umbrella, so the name stops meaning "hub". |
| D2 | Umbrella visibility | Public, same as the docs repo. |

## Steps

### 1. Undo the single-repo wording (C, this worktree)
`PLAN.md`, `CLAUDE.workspace.md` and `README.md` currently say the docs repo *is* the umbrella.
Rewrite to: umbrella = new repo `ms-security`; docs repo = submodule; D1 recorded as open.
Remove the *Repos* table from this repo's `README.md` (it moves to the umbrella).
**Done when:** `grep -n "umbrella" PLAN.md CLAUDE.workspace.md README.md` shows no "umbrella is the docs repo".

### 2. Config in `contoso-base-infra` (P)
Branch `pjfitzgibbons/mss-16-claude-config` holds `.claude/settings.json`, the hook, its test and
`.gitignore`; the hook test passes (6 tests).
Commit via Orca, push, open PR, merge to `main`.
**Done when:** `contoso-base-infra` `main` contains `.claude/hooks/test_no_ai_attribution.py`.

### 3. Merge this worktree (P)
Commit step 1 and the `docs/repo-migration-plan.md` through Orca; PR; merge to `main` of the docs repo.

### 4. Create the umbrella (P, then C)
1. P: `gh repo create pjfitzgibbons/ms-security --public` (D2).
2. C: prepare, in a scratch copy, the umbrella's first commit: `README.md` (hub README with the
   repo table and `git clone --recurse-submodules` line), `CLAUDE.md` (content of
   `CLAUDE.workspace.md`), `.claude/rules/` (workspace-wide rules only; `blog-voice.md` stays in the
   docs repo), `.gitignore`, an *AI use* section. No `.mcp.json`.
3. P: `cd ~/programming/ms-security && git init -b main`.
   Remove the three symlinks (`CLAUDE.md`, `.claude`, `.mcp.json`) first: the real files replace them.
   Add the files from 2, commit via Orca, add `origin`, push.

### 5. Add the submodules (P)
The existing clones are already valid git repos, so `git submodule add` stages them without cloning:
```
cd ~/programming/ms-security
git submodule add https://github.com/pjfitzgibbons/contoso-health-partners.git ms-security-docs
git submodule add https://github.com/pjfitzgibbons/contoso-base-infra.git contoso-base-infra
```
Commit via Orca, push. (`patient-directory` joins in Act 1 when its repo exists.)
**Done when:** a fresh `git clone --recurse-submodules git@github.com:pjfitzgibbons/ms-security.git`
in a scratch directory shows both folders populated.

### 6. Verify Claude config resolution (P runs, C reads)
Launch Claude in `~/programming/ms-security/ms-security-docs` and in
`~/programming/ms-security/contoso-base-infra`; in each, confirm the attribution hook blocks a
commit with a `Co-Authored-By` trailer and the `Edit(./.claude/settings.json)` deny holds.
Confirm `CLAUDE.md` loads from the umbrella root by ancestor lookup.

### 7. Record and close (C)
- PLAN.md 0.3 (*where shared rules live*), 0.6 and 1.0: mark decided and done; naming table gets
  the `ms-security` row; D1 answered.
- `CLAUDE.workspace.md` is superseded by the umbrella's `CLAUDE.md`: delete it from the docs repo
  after checking referrers (`grep -rn CLAUDE.workspace`) and every open branch/PR.
- Jira MSS-16: transition to Done (the transition may require a Resolution; Peter chooses it).
  MSS-5 is unblocked.

## Rollback
Steps 1 to 3 are ordinary PRs. To undo steps 4 and 5: delete the GitHub repo and `rm -rf ~/programming/ms-security/.git`,
then recreate the three symlinks (`CLAUDE.md`, `.claude`, `.mcp.json` → `ms-security-docs/…`).
Nothing in the app repos changes.
