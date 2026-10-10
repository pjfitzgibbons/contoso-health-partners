#!/usr/bin/env python3
"""Stage 1 of 3: GitHub -> normalised snapshot. Reads only; never writes.

Emits gantt-snapshot.json. Fails loudly on a Depends On cycle, because the
topological sort drives both ordering and baseline computation - a cycle would
otherwise yield a chart that silently picked an arbitrary order.
"""
import json, re, subprocess, sys
from pathlib import Path
from datetime import datetime, timezone

HERE = Path(__file__).parent
CFG = json.loads((HERE / "config.json").read_text())


def gh(*args):
    r = subprocess.run(["gh", *args], capture_output=True, text=True)
    if r.returncode:
        sys.exit(f"gh {' '.join(args)} failed:\n{r.stderr.strip()}")
    return r.stdout


def milestone_order():
    """Milestone numbers are creation order, which is Act order."""
    ms = json.loads(gh("api", f"repos/{CFG['repo']}/milestones?state=all&per_page=100"))
    return {m["title"]: {"number": m["number"], "due": m.get("due_on") or None} for m in ms}


def key_for(title):
    """Stable slug used as the snapshot's milestone key and mermaid section id."""
    m = re.match(r"(Act \d+|Interlude I{1,2})", title)
    return (m.group(1) if m else title).lower().replace(" ", "-")


def parse_deps(raw):
    if not raw:
        return []
    return [int(n) for n in re.findall(r"\d+", raw)]


def validate(items):
    """Unknown refs, self-refs, and cycles. Exit non-zero on any of them."""
    known = {i["number"] for i in items}
    errs = []
    for i in items:
        for d in i["dependsOn"]:
            if d == i["number"]:
                errs.append(f"#{i['number']} depends on itself")
            elif d not in known:
                errs.append(f"#{i['number']} depends on #{d}, which is not an open issue")

    graph = {i["number"]: [d for d in i["dependsOn"] if d in known] for i in items}
    WHITE, GREY, BLACK = 0, 1, 2
    colour = dict.fromkeys(graph, WHITE)

    def walk(n, path):
        colour[n] = GREY
        for d in graph[n]:
            if colour[d] == GREY:
                errs.append("cycle: " + " -> ".join(f"#{x}" for x in path + [n, d]))
            elif colour[d] == WHITE:
                walk(d, path + [n])
        colour[n] = BLACK

    for n in graph:
        if colour[n] == WHITE:
            walk(n, [])

    if errs:
        sys.exit("Depends On is invalid - refusing to emit a snapshot:\n  " + "\n  ".join(errs))


def closed_dates():
    """Actual Finish comes from the issue's own closedAt, not a project field.

    The project's native Created / Updated / Closed fields are display-only:
    they render in the project UI but are returned neither by
    `gh project item-list` nor as GraphQL field values. The issue is the source
    of truth, so read it there - and there is no custom field to drift from.
    """
    rows = json.loads(gh("issue", "list", "--repo", CFG["repo"], "--state", "all",
                         "--limit", "500", "--json", "number,closedAt"))
    return {r["number"]: (r["closedAt"] or "")[:10] or None for r in rows}


def main():
    order = milestone_order()
    closed = closed_dates()
    raw = json.loads(gh("project", "item-list", str(CFG["projectNumber"]),
                        "--owner", CFG["projectOwner"], "--limit", "500",
                        "--format", "json"))["items"]

    items, seen_ms = [], {}
    for it in raw:
        c = it.get("content", {})
        if c.get("type") != "Issue":
            continue
        ms_title = (it.get("milestone") or {}).get("title")
        ms_key = key_for(ms_title) if ms_title else None
        if ms_title and ms_key not in seen_ms:
            meta = order.get(ms_title, {"number": 999, "due": None})
            seen_ms[ms_key] = {"key": ms_key, "title": ms_title,
                               "due": meta["due"], "order": meta["number"]}
        items.append({
            "number": c["number"],
            "repo": c.get("repository", CFG["repo"]).split("/")[-1],
            "title": c["title"],
            "milestone": ms_key,
            "points": it.get("story Points"),
            "priority": it.get("priority") or None,
            "lane": it.get("lane") or None,
            "status": it.get("status") or "Todo",
            "baselineStart": it.get("baseline Start") or None,
            "baselineFinish": it.get("baseline Finish") or None,
            # Actual Start should derive from the first commit on the issue's
            # branch; that is not implemented yet, so the manual field stands in.
            "actualStart": it.get("actual Start") or None,
            "actualFinish": closed.get(c["number"]),
            "dependsOn": parse_deps(it.get("depends On")),
            "parent": None,
            "labels": it.get("labels") or [],
        })

    validate(items)
    snap = {
        "generated": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "pointsPerWeek": CFG["pointsPerWeek"],
        "projectStart": CFG["projectStart"],
        "milestones": sorted(seen_ms.values(), key=lambda m: m["order"]),
        "items": sorted(items, key=lambda i: i["number"]),
    }
    out = HERE / "gantt-snapshot.json"
    out.write_text(json.dumps(snap, indent=2) + "\n")
    sized = [i for i in items if i["points"]]
    print(f"{out.relative_to(Path.cwd())}: {len(items)} items, "
          f"{len(snap['milestones'])} milestones, {sum(i['points'] for i in sized)} points")


if __name__ == "__main__":
    main()
