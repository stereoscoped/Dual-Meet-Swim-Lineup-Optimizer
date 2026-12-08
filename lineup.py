"""
Phase 1: find a lineup that satisfies all HARD constraints.

CSP formulation
  Variables   : one per event entry, e.g. "50 FR #1", "50 FR #2"
  Domains     : swimmers eligible for that event who are not injured
  Constraints : 1. a swimmer can't fill two entries of the same event
                   (this also means no swimmer swims two legs of one relay)
                2. a swimmer can't swim more than max_events events
Solved with python-constraint's BacktrackingSolver (forward checking on).

Matthew So
"""

import csv
import os
import constraint as c


def load_meet(path):
    """
    Read a meet from a CSV file (opens in Excel):

        max_events,2
        swimmer,50 FR,100 BK,200 FR,100 BR
        spots,2,2,2,2
        A,0,0,1,3
        D,0,1,1,injured

    spots = swimmers needed per event (a relay is 4 per relay team).
    Cell = penalty (lower is better), "injured", or blank (can't swim it).
    """
    with open(path, newline="", encoding="utf-8-sig") as f:
        rows = [r for r in csv.reader(f) if r]

    max_events = int(rows[0][1])
    events = [e.strip() for e in rows[1][1:]]
    entries = [int(n) for n in rows[2][1:]]

    for event, n in zip(events, entries):
        if "relay" in event.lower() and n % 4 != 0:
            raise ValueError(f"{event} has {n} spots, but relays need a multiple of 4 (4 per relay team)")

    meet = {
        "name": os.path.basename(path),
        "max_events": max_events,
        "events": dict(zip(events, entries)),
        "swimmers": {},
        "injuries": {},
    }
    for row in rows[3:]:
        swimmer, cells = row[0].strip(), row[1:]
        meet["swimmers"][swimmer] = {}
        for event, cell in zip(events, cells):
            cell = cell.strip().lower()
            if cell == "injured":
                meet["injuries"].setdefault(swimmer, []).append(event)
                meet["swimmers"][swimmer][event] = 0   # eligible, but blocked by injury
            elif cell != "":
                meet["swimmers"][swimmer][event] = int(cell)
    return meet


def is_injured(meet, swimmer, event):
    injury = meet["injuries"].get(swimmer, [])
    return injury == "all" or event in injury


def make_variables(meet):
    """Returns {variable: event}, e.g. {"50 FR #1": "50 FR", ...}"""
    variables = {}
    for event, entries in meet["events"].items():
        for k in range(1, entries + 1):
            variables[f"{event} #{k}"] = event
    return variables


def make_domain(meet, event):
    """Swimmers with a penalty for this event who are not injured for it."""
    return [s for s, penalties in meet["swimmers"].items()
            if event in penalties and not is_injured(meet, s, event)]


class MaxEventsConstraint(c.Constraint):
    """A swimmer can be in at most max_events different events."""

    def __init__(self, event_of, max_events):
        self.event_of = event_of
        self.max_events = max_events

    def __call__(self, variables, domains, assignments, forwardcheck=False):
        # Which events each swimmer is in so far
        events = {}
        for var, swimmer in assignments.items():
            events.setdefault(swimmer, set()).add(self.event_of[var])

        if any(len(e) > self.max_events for e in events.values()):
            return False

        # Forward checking: a swimmer at the limit is removed from the
        # domains of entries in events they aren't already in
        if forwardcheck:
            for var in variables:
                if var in assignments:
                    continue
                for swimmer, evs in events.items():
                    if (len(evs) == self.max_events and self.event_of[var] not in evs
                            and swimmer in domains[var]):
                        domains[var].hideValue(swimmer)
                        if not domains[var]:
                            return False   # empty domain -> backtrack
        return True


def Lineup(meet, solver):
    """Returns [lineup] where lineup = {variable: swimmer}, or [] if impossible."""
    problem = c.Problem(solver)
    event_of = make_variables(meet)

    for var, event in event_of.items():
        # reversed: the solver tries the LAST value first, so this tries roster order
        domain = make_domain(meet, event)
        if not domain:
            return []
        problem.addVariable(var, list(reversed(domain)))

    for event in meet["events"]:
        same_event = [v for v in event_of if event_of[v] == event]
        problem.addConstraint(c.AllDifferentConstraint(), same_event)

    problem.addConstraint(MaxEventsConstraint(event_of, meet["max_events"]),
                          list(event_of))

    solution = problem.getSolution()
    return [] if solution is None else [solution]