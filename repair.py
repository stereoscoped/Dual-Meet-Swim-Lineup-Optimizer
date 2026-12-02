"""
Phase 2: iterative repair on the SOFT constraints (coach penalties).

Start from the valid lineup from backtracking. Each step, try every move:
  replace - put a different swimmer in one entry
  swap    - trade the swimmers in two entries
Keep the move that lowers the total penalty the most, as long as the lineup
stays valid. Stop when no move helps (a local optimum).

Matthew So
"""

from lineup import make_variables, make_domain


def penalty(meet, lineup):
    event_of = make_variables(meet)
    return sum(meet["swimmers"][s][event_of[v]] for v, s in lineup.items())


def is_valid(meet, lineup):
    """Check every hard constraint."""
    event_of = make_variables(meet)
    events = {}
    for var, swimmer in lineup.items():
        event = event_of[var]
        if swimmer not in make_domain(meet, event):       # injured / ineligible
            return False
        if event in events.get(swimmer, set()):           # twice in one event
            return False
        events.setdefault(swimmer, set()).add(event)
    return all(len(e) <= meet["max_events"] for e in events.values())


def iterative_repair(meet, lineup):
    """Returns (final_lineup, list_of_steps)."""
    event_of = make_variables(meet)
    current = dict(lineup)
    steps = []

    while True:
        best, best_move = current, None
        for v in current:
            # replace
            for s in make_domain(meet, event_of[v]):
                cand = {**current, v: s}
                if is_valid(meet, cand) and penalty(meet, cand) < penalty(meet, best):
                    best, best_move = cand, f"{v}: {current[v]} -> {s}"
            # swap
            for u in current:
                cand = {**current, v: current[u], u: current[v]}
                if is_valid(meet, cand) and penalty(meet, cand) < penalty(meet, best):
                    best, best_move = cand, f"swap {v} ({current[v]}) <-> {u} ({current[u]})"

        if best_move is None:          # no move lowers the penalty
            return current, steps
        steps.append((best_move, penalty(meet, current), penalty(meet, best)))
        current = best
