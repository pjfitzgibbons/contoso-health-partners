# Schedule — lanes, not dates

Generated 2026-10-10T16:05:44Z. **Do not edit** — run `tools/track/render_lanes.py`.

A lane is a **contention domain**: its issues touch the same files, so they run one at a time. Different lanes touch different files, so they run in parallel — one session, or one git worktree, per lane.

- **dotted arrow** inside a lane — serial because of shared files, not logic
- **thick arrow** across lanes — a real `Depends On` edge
- **red outline** — `P0`
- **`Z sweep`** — #6 documents config reality, so it goes *after* the lanes that change it. A truth dependency, not a file one

**8 lanes, so at most 8 concurrent sessions** — and exactly **one issue per lane at a time**. Anything behind a lane head is blocked by file contention even with no `Depends On` edge, which is the constraint a dependency graph cannot express.

## Startable right now

| Lane | Take | Blocked by |
|---|---|---|
| A enforcement | #1 | — |
| B wp-publish | #7 | — |
| C workspace docs | #4 | — |
| D agents | #9 | — |
| E writing | #19 | — |
| F mcp config | #17 | — |
| G standalone | #10 | — |
| Z sweep | #6 | #1, #2, #3, #14, #16, #17 |

```mermaid
flowchart LR
  subgraph A_enforcement["A enforcement"]
    direction TB
    n1["#1 · 3sp<br/>Attribution hook has five bypasses"]
    n2["#2 · 3sp<br/>deny does not protect the enforcem..."]
    n3["#3 · 1sp<br/>deny does not cover history rewrit..."]
    n14["#14 · 2sp<br/>Port the SessionStart TODO hook"]
    n16["#16 · 3sp<br/>Evaluate managed-settings.json"]
    n1 -.-> n2
    n2 -.-> n3
    n3 -.-> n14
    n14 -.-> n16
  end
  subgraph B_wp-publish["B wp-publish"]
    direction TB
    n7["#7 · 2sp<br/>palette.py is unreferenced and vio..."]
    n8["#8 · 1sp<br/>wp-publish dependency count is wro..."]
    n11["#11 · 1sp<br/>Rewrite wp-publish description to..."]
    n7 -.-> n8
    n8 -.-> n11
  end
  subgraph C_workspace_docs["C workspace docs"]
    direction TB
    n4["#4 · 1sp<br/>CLAUDE.workspace.md names the wron..."]
    n5["#5 · 1sp<br/>CLAUDE.workspace.md references a f..."]
    n4 -.-> n5
  end
  subgraph D_agents["D agents"]
    direction TB
    n9["#9 · 3sp<br/>Write the azure-architect agent"]
    n18["#18 · 3sp<br/>Bring subagent cost under control"]
    n9 -.-> n18
  end
  subgraph E_writing["E writing"]
    direction TB
    n19["#19 · 5sp<br/>Post: multi-repo harness configura..."]
    n21["#21 · 1sp<br/>Check whether W1 has had any traff..."]
    n20["#20 · 5sp<br/>Revise W1 for the config and permi..."]
    n22["#22 · 3sp<br/>Notebook: verifying harness resolu..."]
    n19 -.-> n21
    n21 -.-> n20
    n20 -.-> n22
  end
  subgraph F_mcp_config["F mcp config"]
    direction TB
    n17["#17 · 2sp<br/>Use ${VAR} expansion in .mcp.json"]
  end
  subgraph G_standalone["G standalone"]
    direction TB
    n10["#10 · -sp<br/>Remaining skills (parent — split r..."]
    n12["#12 · 2sp<br/>R1 — Azure SQL serverless auto-pau..."]
    n13["#13 · 5sp<br/>Decide the shape of workspace-leve..."]
    n15["#15 · 3sp<br/>Adopt agnix for config linting"]
    n23["#23 P0 · 2sp<br/>Verify actions/add-to-project work..."]
    n10 -.-> n12
    n12 -.-> n13
    n13 -.-> n15
    n15 -.-> n23
  end
  subgraph Z_sweep["Z sweep"]
    direction TB
    n6["#6 · 3sp<br/>Reconcile PLAN.md with verified co..."]
  end
  n9 ==> n18
  n1 ==> n20
  n21 ==> n20
  n16 -.->|truth settles| n6
  n17 -.->|truth settles| n6
  classDef p0 stroke:#d33,stroke-width:3px;
  classDef blocked stroke-dasharray: 4 3;
  class n23 p0;
```
