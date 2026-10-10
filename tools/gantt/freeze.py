#!/usr/bin/env python3
"""Stage 2 of 3: the ONLY stage that writes to GitHub.

Freezes Baseline Start / Baseline Finish for one Act, at that Act's checkpoint.
Kept separate from the renderer so a rendering bug can never move a baseline,
and so there is exactly one place to audit for "what changed a date".

  freeze.py act-0            # dry run
  freeze.py act-0 --go
  freeze.py act-0 --go --rebaseline   # deliberate, and say why in the milestone
"""
import json, subprocess, sys
from pathlib import Path

HERE = Path(__file__).parent
CFG = json.loads((HERE / "config.json").read_text())
SNAP_PATH = HERE / "gantt-snapshot.json"

sys.path.insert(0, str(HERE))
from render_mermaid import schedule, SNAP  # same planner, so plan == baseline


def gh(*args):
    r = subprocess.run(["gh", *args], capture_output=True, text=True)
    if r.returncode:
        sys.exit(f"gh {' '.join(args)} failed:\n{r.stderr.strip()}")
    return r.stdout


def main():
    args = sys.argv[1:]
    if not args:
        sys.exit(__doc__)
    act = args[0]
    go, rebase = "--go" in args, "--rebaseline" in args

    keys = {m["key"] for m in SNAP["milestones"]}
    if act not in keys:
        sys.exit(f"unknown milestone '{act}'. Known: {', '.join(sorted(keys))}")

    exclude = set(CFG.get("excludeStatus", []))
    scoped = [i for i in SNAP["items"]
              if i["milestone"] == act and i["status"] not in exclude]
    if not scoped:
        sys.exit(f"no items in {act}")

    # Plan across the whole project so an Act's start respects the Acts before it.
    plan = schedule([i for i in SNAP["items"]
                     if i["milestone"] and i["status"] not in exclude])

    already = [i["number"] for i in scoped if i["baselineStart"]]
    if already and not rebase:
        sys.exit(f"{len(already)} item(s) in {act} already have a baseline "
                 f"({', '.join('#' + str(n) for n in already)}).\n"
                 f"A baseline that moves is not a baseline. Pass --rebaseline "
                 f"to override, and record why in the milestone description.")

    repo = CFG["repo"]
    for i in sorted(scoped, key=lambda x: plan[x["number"]][0]):
        n = i["number"]
        start, finish, _ = plan[n]
        if not go:
            print(f"[dry] #{n:<3} {start} -> {finish}  {i['title'][:50]}")
            continue
        url = f"https://github.com/{repo}/issues/{n}"
        for name, val in (("Baseline Start", start), ("Baseline Finish", finish)):
            gh("project", "item-edit", str(CFG["projectNumber"]),
               "--owner", CFG["projectOwner"], "--url", url,
               "--field", name, "--value", val.isoformat())
        print(f"  + #{n:<3} {start} -> {finish}")

    print(f"\n{act}: {len(scoped)} items  "
          f"{'FROZEN' if go else 'dry run - pass --go'}")
    if go:
        print("Re-run extract.py so the snapshot carries the frozen dates.")


if __name__ == "__main__":
    main()
