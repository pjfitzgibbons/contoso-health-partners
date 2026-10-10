#!/usr/bin/env python3
"""Tracking lint. Runs before every freeze and every render, and at SessionStart.

Membership in the project is enforced by this check rather than by server-side
automation (ADR 0001 section 8), so it is the only thing standing between a
mis-filed issue and a chart that silently omits it. It must fail loudly.
"""
import json, re, subprocess, sys
from pathlib import Path

CFG = json.loads((Path(__file__).parent.parent / "gantt" / "config.json").read_text())
REPO, PN, OWNER = CFG["repo"], str(CFG["projectNumber"]), CFG["projectOwner"]
ICEBOX = "Icebox"
REFUSAL = {8, 13}          # ADR 0001 section 4: sizes above 5 are refusal codes
fails = []


def gh(*args):
    r = subprocess.run(["gh", *args], capture_output=True, text=True)
    if r.returncode:
        sys.exit(f"gh {' '.join(args)} failed:\n{r.stderr.strip()}")
    return r.stdout


def check(ok, label, detail=()):
    print(f"{'ok  ' if ok else 'FAIL'}  {label}")
    for d in detail:
        print(f"        {d}")
    if not ok:
        fails.append(label)


issues = {i["number"]: i for i in json.loads(
    gh("issue", "list", "--repo", REPO, "--state", "open",
       "--limit", "500", "--json", "number,title"))}
items = [i for i in json.loads(
    gh("project", "item-list", PN, "--owner", OWNER,
       "--limit", "500", "--format", "json"))["items"]
    if i.get("content", {}).get("number")]
on_project = {i["content"]["number"]: i for i in items}

# 1 - every open issue is on the project. Anything else is invisible to the generator.
orphans = sorted(set(issues) - set(on_project))
check(not orphans, f"every open issue is on project #{PN}",
      [f"#{n} {issues[n]['title']}" for n in orphans])

# 2 - nothing sized above 5. Those are refusal codes, not estimates.
oversized = [i for i in items if i.get("story Points") in REFUSAL]
check(not oversized, "no issue sized above 5",
      [f"#{i['content']['number']} sp={i['story Points']} {i['content']['title']}"
       for i in oversized])

# 3 - Icebox means exactly "not scheduled into any Act or Interlude".
#     Checked both ways: a Status that disagrees with the milestone is a lie,
#     and which direction it lies in does not matter.
iced = {i["content"]["number"] for i in items if i.get("status") == ICEBOX}
unmilestoned = {i["content"]["number"] for i in items if not (i.get("milestone") or {}).get("title")}
bad = [f"#{n} is {ICEBOX} but sits in a milestone" for n in sorted(iced - unmilestoned)] + \
      [f"#{n} has no milestone but is not {ICEBOX}" for n in sorted(unmilestoned - iced)]
check(not bad, f"{ICEBOX} agrees with milestone absence", bad)

# 4 - the title's [N] prefix mirrors the Story Points field. The field is
#     authoritative because the chart needs a number; the title is the copy a
#     human actually reads in a list. Asserted so a points change that skips the
#     retitle is caught rather than quietly disagreeing.
drift = []
for i in items:
    n, t = i["content"]["number"], i["content"]["title"]
    m = re.match(r"^\[(\d+)\]\s", t)
    shown, field = (int(m.group(1)) if m else None), i.get("story Points")
    if shown != field:
        drift.append(f"#{n} title says {shown if shown is not None else 'nothing'}, "
                     f"field says {field if field is not None else 'nothing'}")
check(not drift, "title [N] prefix agrees with Story Points", drift)

# --- notes, not failures
unsized = [i for i in items
           if not i.get("story Points") and i.get("status") != ICEBOX]
if unsized:
    print("note  unsized (split parents legitimately are; others need an estimate):")
    for i in unsized:
        print(f"        #{i['content']['number']} {i['content']['title']}")

print(f"\n{len(issues)} open issues, {len(items)} project items, "
      f"{sum(i.get('story Points') or 0 for i in items)} points"
      f"{', ' + str(len(iced)) + ' iced' if iced else ''}")
sys.exit(1 if fails else 0)
