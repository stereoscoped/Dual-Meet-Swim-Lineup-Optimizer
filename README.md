# Dual Meet Lineup CSP

Matthew So - CMSC 471 HW4 prototype

Picks which swimmers swim which events in a dual meet. It first uses backtracking with forward checking (python-constraint) to find a lineup that breaks no rules, then uses iterative repair to swap swimmers around and lower the coach's penalty score. The lower the penalty score, the better.

## How to run

```
pip install python-constraint
python3 demo.py data/writeup_example.csv
```

The other examples are `data/sample_meet.csv` and `data/infeasible_example.csv`. The infeasible one shows what happens when no valid lineup exists.

## Files

- `lineup.py` - builds the CSP and finds a valid lineup
- `repair.py` - iterative repair to lower the penalty
- `demo.py` - runs everything and prints the results
- `data/` - example meets

## Meet files

Each meet is a CSV file, so you can make or edit one in Excel (save it as "CSV (Comma delimited)"). Here's `writeup_example.csv`:

```
max_events,2
swimmer,50 FR,100 BK,200 FR,100 BR
spots,2,2,2,2
A,0,0,1,3
B,1,0,0,3
C,1,3,1,0
D,0,1,1,injured
E,1,1,3,0
```

- `max_events` - the most events one swimmer can swim
- `swimmer` - the events in the meet, one per column
- `spots` - how many swimmers fill each event
- every row after that - one swimmer, with one cell per event

What goes in each swimmer cell:

- `0` - preferred event (no penalty)
- `1` - acceptable
- `3` - weak event
- `injured` - can't swim it because of an injury
- blank - doesn't swim that event

Lower is better. The program tries to get the total penalty as close to 0 as possible. Weak is 3 instead of 2 so that one weak swim costs more than two acceptable ones, which makes the program avoid weak swims.

A blank cell and `injured` both keep the swimmer out of that event. Be careful: if you leave a cell blank by accident, that swimmer is never considered for that event.

### Relays

The program only knows an event is a relay if its name has the word "Relay" in it, like `200 FR Relay` (capitals don't matter). Abbreviations like `200 FRR` or `200 FR R` won't work. Those get treated as a normal event, so the relay rules below are skipped.

For a relay, `spots` is the number of swimmers, not the number of relay teams. One relay team is 4 spots.

To have more than one relay team in the same event, multiply: 2 relays = 8 spots, 3 relays = 12 spots. No swimmer can be on two relay teams, since each spot in an event has to be a different swimmer. The output splits them into the A relay, B relay, and so on. `sample_meet.csv` has an A and a B relay. Swimmers with the lowest penalties go on the A relay, then the B relay, and so on.