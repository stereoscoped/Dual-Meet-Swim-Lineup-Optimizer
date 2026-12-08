# Dual Meet Lineup CSP

Matthew So - CMSC 471 HW4 prototype

Picks which swimmers swim which events in a dual meet. It first uses backtracking with forward checking (python-constraint) to find a lineup that breaks no rules, then uses iterative repair to swap swimmers around and lower the coach's penalty score. The lower the penalty score, the better.

## How to run

```
pip install python-constraint
python3 demo.py data/writeup_example.csv
```

The other examples are `data/sample_meet.csv` and `data/infeasible_example.csv`. The infeasible one shows what happens when no valid lineup exists.

To use the desktop GUI, run:

```
python3 gui.py
```

Choose a meet CSV, optionally choose a rankings CSV, and select **Optimize lineup** to see the final lineup and penalty.

To use event rankings as penalties, provide a meet CSV and a separate rankings CSV:

```
python3 demo.py data/sample_meet.csv --rankings data/sample_meet_rankings.csv
```

The rankings CSV needs `swimmer`, `event`, and `rank` columns, for example:

```
swimmer,event,rank
Matthew,50 FR,1
Stefano,50 FR,2
Quinn,100 BK,1
```

Ranks are 1-based: rank 1 becomes penalty 0, rank 2 becomes penalty 1, and so on. Tied ranks receive the same penalty. The meet CSV still supplies the event list, spots, roster, and injuries; its existing penalty values are replaced. A swimmer/event omitted from the rankings CSV is not eligible for that event. Swimmer and event names must exactly match the meet CSV. Injuries in the meet CSV remain in effect, and ranked entries for injured swimmers are ignored.

The rankings CSV is supplied by the user; the program does not connect to SwimCloud or USA Swimming.

Sample rankings files are included for both example meets:

- `data/writeup_rankings.csv` goes with `data/writeup_example.csv`
- `data/sample_meet_rankings.csv` goes with `data/sample_meet.csv`

In the GUI, select the matching rankings CSV in the optional rankings field to try one of these examples.

## Files

- `lineup.py` - builds the CSP and finds a valid lineup
- `repair.py` - iterative repair to lower the penalty
- `rankings.py` - loads event rankings and applies them as penalties
- `demo.py` - runs everything and prints the results
- `gui.py` - provides a basic Tkinter desktop interface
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

- a whole number - the penalty for putting that swimmer in that event
- `injured` - can't swim it because of an injury
- blank - doesn't swim that event

Penalties can use any range you want, like 0-3 or 0-10. Lower is better, and 0 means no penalty. The program adds up the penalties for the whole lineup and tries to get the total as low as possible.

The gaps between numbers matter. `writeup_example.csv` uses 0 = preferred, 1 = acceptable, 3 = weak. Weak is 3 instead of 2 so that one weak swim costs more than two acceptable ones, which makes the program avoid weak swims. A bigger range lets you rank swimmers more precisely, for example showing that one swimmer is faster than another in the same event.

A blank cell and `injured` both keep the swimmer out of that event. Be careful: if you leave a cell blank by accident, that swimmer is never considered for that event.

### Relays

The program only knows an event is a relay if its name has the word "Relay" in it, like `200 FR Relay` (capitals don't matter). Abbreviations like `200 FRR` or `200 FR R` won't work. Those get treated as a normal event, so the relay rules below are skipped.

For a relay, `spots` is the number of swimmers, not the number of relay teams. One relay team is 4 spots. The relay has its own column, so its penalties are separate from the 50 FR or any other event.

To have more than one relay team in the same event, multiply: 2 relays = 8 spots, 3 relays = 12 spots. No swimmer can be on two relay teams, since each spot in an event has to be a different swimmer. The output splits them into the A relay, B relay, and so on. Swimmers with the lowest penalties go on the A relay, then the B relay, and so on.