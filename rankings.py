"""Load event rankings and apply them as penalties to a meet."""

import csv

from lineup import is_injured


def load_rankings(path):
    """Read a CSV with swimmer,event,rank columns and return {(swimmer, event): rank}."""
    with open(path, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        headers = {}
        for header in reader.fieldnames or []:
            normalized = (header or "").strip().lower()
            if not normalized:
                continue
            if normalized in headers:
                raise ValueError(f"{path}: duplicate column {normalized!r}")
            headers[normalized] = header

        missing = {"swimmer", "event", "rank"} - set(headers)
        if missing:
            raise ValueError(
                f"{path}: missing required column(s): {', '.join(sorted(missing))}"
            )

        rankings = {}
        for line_number, row in enumerate(reader, start=2):
            swimmer = (row.get(headers["swimmer"]) or "").strip()
            event = (row.get(headers["event"]) or "").strip()
            raw_rank = (row.get(headers["rank"]) or "").strip()
            if not swimmer and not event and not raw_rank:
                continue
            if not swimmer or not event or not raw_rank:
                raise ValueError(
                    f"{path}: row {line_number} must include swimmer, event, and rank"
                )
            try:
                rank = int(raw_rank)
            except ValueError as exc:
                raise ValueError(
                    f"{path}: row {line_number} rank must be a positive whole number"
                ) from exc
            if rank < 1:
                raise ValueError(
                    f"{path}: row {line_number} rank must be a positive whole number"
                )

            key = (swimmer, event)
            if key in rankings:
                raise ValueError(
                    f"{path}: row {line_number} duplicates {swimmer!r} in {event!r}"
                )
            rankings[key] = rank

    if not rankings:
        raise ValueError(f"{path}: no ranking rows found")
    return rankings


def apply_rankings(meet, rankings):
    """Replace meet penalties with rank-minus-one values; preserve injuries."""
    unknown_swimmers = sorted(
        {swimmer for swimmer, _ in rankings if swimmer not in meet["swimmers"]}
    )
    unknown_events = sorted(
        {event for _, event in rankings if event not in meet["events"]}
    )
    if unknown_swimmers or unknown_events:
        problems = []
        if unknown_swimmers:
            problems.append(f"unknown swimmer(s): {', '.join(unknown_swimmers)}")
        if unknown_events:
            problems.append(f"unknown event(s): {', '.join(unknown_events)}")
        raise ValueError("Rankings do not match the meet: " + "; ".join(problems))

    for swimmer in meet["swimmers"]:
        meet["swimmers"][swimmer] = {
            event: 0
            for event in meet["events"]
            if is_injured(meet, swimmer, event)
        }

    applied = 0
    skipped_injured = 0
    for (swimmer, event), rank in rankings.items():
        if is_injured(meet, swimmer, event):
            skipped_injured += 1
            continue
        meet["swimmers"][swimmer][event] = rank - 1
        applied += 1
    return applied, skipped_injured
