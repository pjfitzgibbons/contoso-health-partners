#!/usr/bin/env python3
"""Stage 3 of 3: snapshot -> mermaid. No network; never writes to GitHub.

Swapping renderer means writing another consumer of gantt-snapshot.json.
Nothing here knows GitHub exists.

Note: no `excludes weekends`. Duration is elapsed calendar time and the idle
days are already inside pointsPerWeek - excluding weekends would double-count.
"""
import json, math, re, sys
from pathlib import Path
from datetime import date, timedelta

HERE = Path(__file__).parent
OUT = HERE.parent.parent / "docs" / "gantt"
SNAP = json.loads((HERE / "gantt-snapshot.json").read_text())
PPW = SNAP["pointsPerWeek"]
EXCLUDE = set(json.loads((HERE / "config.json").read_text()).get("excludeStatus", []))


def duration(points):
    """Elapsed calendar days. One-day floor so a 1-pointer is a visible bar."""
    return max(1, math.ceil((points or 1) / PPW * 7))


def slug(s, n=46):
    """Mermaid uses ':' to separate a task name from its metadata, and ',' to
    separate the metadata fields - strip only those. Dots, dashes and slashes
    are legal and carry meaning in filenames, so they stay."""
    s = re.sub(r"^\[\d+\]\s*", "", s)   # points live in the title for humans;
                                        # on a chart the bar length says it
    s = re.sub(r"[:,;]+", " ", s)
    s = re.sub(r"\s+", " ", s).strip()
    return (s[:n].rstrip() + "...") if len(s) > n else s


PRIORITY = {"P0": 0, "P1": 1, "P2": 2, "P3": 3}
UNSET = PRIORITY["P2"]   # unprioritised work sorts mid-band, not first or last


def priority_of(i):
    """Primary tiebreak. Priority carries intent and reads on the board, which an
    opaque rank integer does not. It is coarse on purpose - several items share a
    band and issue number orders within it. A newly filed urgent issue can still
    outrank everything already there, which issue number alone cannot do."""
    return (PRIORITY.get(i.get("priority"), UNSET), i["number"])


def schedule(items):
    """Serial, topologically ordered, rank-broken. One person cannot work 23
    items at once, so planned dates lay end to end rather than in parallel."""
    by_ms = {}
    for i in items:
        by_ms.setdefault(i["milestone"], []).append(i)

    order = {m["key"]: m["order"] for m in SNAP["milestones"]}
    cursor = date.fromisoformat(SNAP["projectStart"])
    plan = {}

    for key in sorted(by_ms, key=lambda k: order.get(k, 999)):
        pool = {i["number"]: i for i in by_ms[key]}
        done, seq = set(), []
        while len(seq) < len(pool):
            ready = [n for n, i in pool.items()
                     if n not in done
                     and all(d in done or d not in pool for d in i["dependsOn"])]
            if not ready:                      # extract.py should have caught this
                ready = [n for n in pool if n not in done]
            n = min(ready, key=lambda x: priority_of(pool[x]))
            done.add(n); seq.append(pool[n])
        for i in seq:
            d = duration(i["points"])
            plan[i["number"]] = (cursor, cursor + timedelta(days=d - 1), d)
            cursor += timedelta(days=d)
    return plan


def tag(i):
    return {"Done": "done", "In Progress": "active", "Blocked": "crit"}.get(i["status"], "")


def task_line(i, plan):
    """One line per item, or two when a frozen baseline exists - mermaid has no
    native baseline, so variance is shown as a second bar above the actual."""
    n = i["number"]
    start, _, d = plan[n]
    bits = [x for x in (tag(i), f"i{n}") if x]
    pri = f"[{i['priority']}] " if i.get("priority") and i["priority"] != "P2" else ""
    label = f"#{n} {pri}{slug(i['title'])}"
    planned = f"    {label} :{', '.join(bits)}, {start.isoformat()}, {d}d"

    if i["baselineStart"] and i["baselineFinish"]:
        bl_days = (date.fromisoformat(i["baselineFinish"])
                   - date.fromisoformat(i["baselineStart"])).days + 1
        baseline = (f"    {label} (baseline) :b{n}, "
                    f"{i['baselineStart']}, {max(1, bl_days)}d")
        return baseline + "\n" + planned
    return planned


def header(title):
    return ("```mermaid\ngantt\n"
            f"    title {title}\n"
            "    dateFormat YYYY-MM-DD\n"
            "    axisFormat %b %d\n")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    items = [i for i in SNAP["items"] if i["milestone"] and i["status"] not in EXCLUDE]
    plan = schedule(items)
    ms_by_key = {m["key"]: m for m in SNAP["milestones"]}
    written = []

    # ---- overview: one bar per Act
    lines = [header("Contoso Health Partners - Acts")]
    lines.append("    section Milestones")
    for m in SNAP["milestones"]:
        mine = [i for i in items if i["milestone"] == m["key"]]
        if not mine:
            continue
        starts = [plan[i["number"]][0] for i in mine]
        ends = [plan[i["number"]][1] for i in mine]
        d = (max(ends) - min(starts)).days + 1
        pts = sum(i["points"] or 0 for i in mine)
        lines.append(f"    {m['title']} ({pts} pts) :{m['key']}, "
                     f"{min(starts).isoformat()}, {d}d")
    lines.append("```")
    body = (f"# Gantt - Acts overview\n\n"
            f"Generated {SNAP['generated']} from `tools/gantt/gantt-snapshot.json`. "
            f"**Do not edit** - run `tools/gantt/render_mermaid.py`.\n\n"
            f"`pointsPerWeek` = {PPW:g}, so one point is "
            f"{7 / PPW:.1f} elapsed calendar days.\n\n" + "\n".join(lines) + "\n")
    (OUT / "overview.md").write_text(body)
    written.append("overview.md")

    # ---- one file per Act
    for m in SNAP["milestones"]:
        mine = sorted([i for i in items if i["milestone"] == m["key"]],
                      key=lambda i: plan[i["number"]][0])
        if not mine:
            continue
        lines = [header(m["title"]), f"    section {m['key']}"]
        lines += [task_line(i, plan) for i in mine]
        lines.append("```")
        unsized = [i["number"] for i in mine if not i["points"]]
        note = (f"\n> Unsized, charted as 1 point: "
                f"{', '.join('#' + str(n) for n in unsized)}\n" if unsized else "")
        (OUT / f"{m['key']}.md").write_text(
            f"# {m['title']}\n\nGenerated {SNAP['generated']}. **Do not edit.**\n"
            f"{note}\n" + "\n".join(lines) + "\n")
        written.append(f"{m['key']}.md")

    print("wrote " + ", ".join(f"docs/gantt/{w}" for w in written))


if __name__ == "__main__":
    main()
