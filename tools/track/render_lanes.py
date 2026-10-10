#!/usr/bin/env python3
"""Lane chart: what can be worked in parallel, and what cannot.

This replaces the Gantt. A bar chart answers "when will it be done", which for a
side project worked a few hours at a time is a number nobody should trust. The
question that actually comes up is "I have a session free - what can I pick up
without colliding with the other session?" That is a contention question, so the
chart shows contention domains, not dates.

Lanes are serial internally (they share files); lanes are parallel to each other.
"""
import json
from pathlib import Path
from collections import defaultdict

HERE = Path(__file__).parent
SNAP = json.loads((HERE.parent / "gantt" / "gantt-snapshot.json").read_text())
OUT = HERE.parent.parent / "docs" / "schedule.md"

DONE = {"Done"}
ICED = {"Icebox"}


def esc(s, n=34):
    import re
    s = re.sub(r"^\[\d+\]\s*", "", s)      # points are already on the node
    s = s.replace('"', "'").replace("[", "(").replace("]", ")")
    return (s[:n].rstrip() + "...") if len(s) > n else s


def main():
    items = [i for i in SNAP["items"] if i["status"] not in ICED]
    lanes = defaultdict(list)
    for i in items:
        lanes[i["lane"] or "(unassigned)"].append(i)

    dep = {i["number"]: i["dependsOn"] for i in items}
    nums = {i["number"] for i in items}
    lane_of = {i["number"]: (i["lane"] or "(unassigned)") for i in items}

    def chain_of(lane):
        """Topological within the lane, then by issue number. Sorting by number
        alone can put an item before something it depends on - lane E did
        exactly that (#20 needs #21)."""
        pool = {i["number"]: i for i in lanes[lane]}
        done, seq = set(), []
        while len(seq) < len(pool):
            ok = [n for n, i in pool.items() if n not in done
                  and all(d in done or d not in pool for d in i["dependsOn"])]
            n = min(ok or [n for n in pool if n not in done])
            done.add(n); seq.append(pool[n])
        return seq

    L = ["```mermaid", "flowchart LR"]
    for lane in sorted(lanes):
        L.append(f'  subgraph {lane.replace(" ", "_")}["{lane}"]')
        L.append("    direction TB")
        chain = chain_of(lane)
        for i in chain:
            pts = f"{i['points']}" if i["points"] else "-"
            pri = f" {i['priority']}" if i.get("priority") else ""
            L.append(f'    n{i["number"]}["#{i["number"]}{pri} · {pts}sp<br/>{esc(i["title"])}"]')
        # serial within the lane: same files, so one at a time
        for a, b in zip(chain, chain[1:]):
            L.append(f"    n{a['number']} -.-> n{b['number']}")
        L.append("  end")

    # real cross-lane dependencies
    for n, ds in dep.items():
        for d in ds:
            if d in nums:
                L.append(f"  n{d} ==> n{n}")

    # the sweep: depends on the truth settling, not on a file
    sweeps = [i["number"] for i in items if (i["lane"] or "") == "Z sweep"]
    for sn in sweeps:
        for lane in ("A enforcement", "F mcp config"):
            tail = sorted(lanes.get(lane, []), key=lambda i: i["number"])
            if tail:
                L.append(f"  n{tail[-1]['number']} -.->|truth settles| n{sn}")

    L += [
        "  classDef p0 stroke:#d33,stroke-width:3px;",
        "  classDef blocked stroke-dasharray: 4 3;",
    ]
    p0 = [f"n{i['number']}" for i in items if i.get("priority") == "P0"]
    if p0:
        L.append(f"  class {','.join(p0)} p0;")
    L.append("```")

    # Startable = the HEAD of each lane whose dependencies are met. Anything
    # behind a lane head is blocked by file contention even with no Depends On
    # edge, which is exactly the constraint a dependency graph cannot express.
    ready = []
    for lane in sorted(lanes):
        chain = [i for i in chain_of(lane) if i["status"] not in DONE]
        if not chain:
            continue
        head = chain[0]
        unmet = [d for d in head["dependsOn"] if d in nums]
        # The sweep lane carries an advisory blocker: it documents config
        # reality, so running it before those lanes drain documents state that
        # is about to change. Not a Depends On edge, but it does gate the work.
        if lane == "Z sweep":
            unmet += [i["number"] for L2 in ("A enforcement", "F mcp config")
                      for i in lanes.get(L2, []) if i["status"] not in DONE]
        ready.append((lane, head["number"], sorted(set(unmet))))
    legend = (
        f"# Schedule — lanes, not dates\n\n"
        f"Generated {SNAP['generated']}. **Do not edit** — run `tools/track/render_lanes.py`.\n\n"
        f"A lane is a **contention domain**: its issues touch the same files, so they run "
        f"one at a time. Different lanes touch different files, so they run in parallel — "
        f"one session, or one git worktree, per lane.\n\n"
        f"- **dotted arrow** inside a lane — serial because of shared files, not logic\n"
        f"- **thick arrow** across lanes — a real `Depends On` edge\n"
        f"- **red outline** — `P0`\n"
        f"- **`Z sweep`** — #{sweeps[0] if sweeps else '?'} documents config reality, so it goes "
        f"*after* the lanes that change it. A truth dependency, not a file one\n\n"
        f"**{len(lanes)} lanes, so at most {len(lanes)} concurrent sessions** — and exactly "
        f"**one issue per lane at a time**. Anything behind a lane head is blocked by file "
        f"contention even with no `Depends On` edge, which is the constraint a dependency "
        f"graph cannot express.\n\n"
        f"## Startable right now\n\n"
        f"| Lane | Take | Blocked by |\n|---|---|---|\n"
        + "".join(f"| {lane} | #{n} | "
                  + (", ".join("#" + str(u) for u in unmet) if unmet else "—")
                  + " |\n"
                  for lane, n, unmet in ready) + "\n"
    )
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(legend + "\n".join(L) + "\n")
    print(f"wrote {OUT.relative_to(Path.cwd())}: {len(lanes)} lanes, {len(items)} items")


if __name__ == "__main__":
    main()
