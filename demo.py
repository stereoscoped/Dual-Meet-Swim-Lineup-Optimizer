"""
Usage:  python3 demo.py data/writeup_example.csv
        python3 demo.py data/sample_meet.csv
        python3 demo.py data/infeasible_example.csv

Matthew So
"""

import argparse
import sys
from constraint import BacktrackingSolver
from lineup import load_meet, Lineup, make_variables, make_domain
from repair import iterative_repair, penalty, is_valid
from rankings import apply_rankings, load_rankings


def print_lineup(meet, lineup):
    for event in meet["events"]:
        entries = [v for v, e in make_variables(meet).items() if e == event]
        if "relay" in event.lower():
            # lowest penalties go on the A relay, then B, ... (doesn't change the total)
            entries.sort(key=lambda v: meet["swimmers"][lineup[v]][event])
        names = [f"{lineup[v]}({meet['swimmers'][lineup[v]][event]})" for v in entries]
        if "relay" in event.lower():
            # every 4 spots is one relay team: A, B, C, ...
            for i in range(0, len(names), 4):
                print(f"  {event + ' ' + chr(ord('A') + i // 4):<15} {'  '.join(names[i:i + 4])}")
        else:
            print(f"  {event:<15} {'  '.join(names)}")
    print(f"  Total penalty: {penalty(meet, lineup)}")


parser = argparse.ArgumentParser(description="Optimize a dual-meet swim lineup.")
parser.add_argument("meet_csv", nargs="?", default="data/writeup_example.csv")
parser.add_argument(
    "--rankings",
    metavar="CSV",
    help="apply 1-based swimmer/event ranks from a CSV as penalties",
)
args = parser.parse_args()

meet = load_meet(args.meet_csv)
if args.rankings:
    rankings = load_rankings(args.rankings)
    applied, skipped_injured = apply_rankings(meet, rankings)
    print(f"Applied rank penalties to {applied} swimmer-event entries.")
    if skipped_injured:
        print(f"Ignored {skipped_injured} ranked entries blocked by injuries.")

print(f"\n{meet['name']}  (max {meet['max_events']} events per swimmer)")

print("\nDomains after removing injured/ineligible swimmers:")
for var, event in make_variables(meet).items():
    print(f"  {var:<16} {', '.join(make_domain(meet, event)) or '(EMPTY)'}")

# Phase 1: hard constraints
result = Lineup(meet, BacktrackingSolver(forwardcheck=True))
if not result:
    print("\nNo valid lineup exists.")
    for event, entries in meet["events"].items():
        eligible = make_domain(meet, event)
        if len(eligible) < entries:
            print(f"  {event} needs {entries} swimmers but only {len(eligible)} "
                  f"can swim it: {eligible}")
    sys.exit()

print("\nPhase 1 - backtracking + forward checking (valid lineup):")
print_lineup(meet, result[0])

# Phase 2: soft constraints
final, steps = iterative_repair(meet, result[0])
print("\nPhase 2 - iterative repair:")
for move, before, after in steps:
    print(f"  {move:<40} penalty {before} -> {after}")
if not steps:
    print("  No improving move.")

print("\nFinal lineup:")
print_lineup(meet, final)
print(f"\nAll hard constraints satisfied: {is_valid(meet, final)}")