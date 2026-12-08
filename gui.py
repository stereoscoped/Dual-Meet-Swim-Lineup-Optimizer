"""Basic Tkinter interface for the dual-meet lineup optimizer."""

import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from constraint import BacktrackingSolver

from lineup import Lineup, load_meet, make_domain, make_variables
from rankings import apply_rankings, load_rankings
from repair import iterative_repair, is_valid, penalty


def format_lineup(meet, lineup):
    """Format a lineup for display in the GUI."""
    event_of = make_variables(meet)
    lines = ["Final lineup:"]

    for event in meet["events"]:
        entries = [variable for variable, entry_event in event_of.items()
                   if entry_event == event]
        if "relay" in event.lower():
            entries.sort(key=lambda variable: meet["swimmers"][lineup[variable]][event])
            names = [
                f"{lineup[variable]}({meet['swimmers'][lineup[variable]][event]})"
                for variable in entries
            ]
            for index in range(0, len(names), 4):
                relay_name = f"{event} {chr(ord('A') + index // 4)}"
                lines.append(f"  {relay_name:<20} {'  '.join(names[index:index + 4])}")
        else:
            names = [
                f"{lineup[variable]}({meet['swimmers'][lineup[variable]][event]})"
                for variable in entries
            ]
            lines.append(f"  {event:<20} {'  '.join(names)}")

    lines.extend([
        f"Total penalty: {penalty(meet, lineup)}",
        f"All hard constraints satisfied: {is_valid(meet, lineup)}",
    ])
    return "\n".join(lines)


def optimize_meet(meet_path, rankings_path=None):
    """Run the existing optimizer and return user-facing results."""
    meet = load_meet(meet_path)
    lines = [
        f"{meet['name']} (max {meet['max_events']} events per swimmer)",
    ]

    if rankings_path:
        rankings = load_rankings(rankings_path)
        applied, skipped_injured = apply_rankings(meet, rankings)
        lines.append(f"Applied rank penalties to {applied} swimmer-event entries.")
        if skipped_injured:
            lines.append(f"Ignored {skipped_injured} ranked entries blocked by injuries.")

    result = Lineup(meet, BacktrackingSolver(forwardcheck=True))
    if not result:
        lines.append("\nNo valid lineup exists.")
        for event, entries in meet["events"].items():
            eligible = make_domain(meet, event)
            if len(eligible) < entries:
                lines.append(
                    f"  {event} needs {entries} swimmers but only {len(eligible)} "
                    f"can swim it: {', '.join(eligible) or '(none)'}"
                )
        return "\n".join(lines)

    final, _steps = iterative_repair(meet, result[0])
    lines.append("")
    lines.append(format_lineup(meet, final))
    return "\n".join(lines)


class OptimizerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Dual-Meet Swim Lineup Optimizer")
        self.root.minsize(600, 400)

        self.meet_path = tk.StringVar()
        self.rankings_path = tk.StringVar()

        frame = ttk.Frame(root, padding=12)
        frame.pack(fill=tk.BOTH, expand=True)
        frame.columnconfigure(1, weight=1)
        frame.rowconfigure(3, weight=1)

        ttk.Label(frame, text="Meet CSV").grid(row=0, column=0, sticky=tk.W, padx=(0, 8), pady=4)
        ttk.Entry(frame, textvariable=self.meet_path).grid(row=0, column=1, sticky=tk.EW, pady=4)
        ttk.Button(frame, text="Browse...", command=self._browse_meet).grid(
            row=0, column=2, padx=(8, 0), pady=4
        )

        ttk.Label(frame, text="Rankings CSV (optional)").grid(
            row=1, column=0, sticky=tk.W, padx=(0, 8), pady=4
        )
        ttk.Entry(frame, textvariable=self.rankings_path).grid(
            row=1, column=1, sticky=tk.EW, pady=4
        )
        ttk.Button(frame, text="Browse...", command=self._browse_rankings).grid(
            row=1, column=2, padx=(8, 0), pady=4
        )

        ttk.Button(frame, text="Optimize lineup", command=self._run).grid(
            row=2, column=0, columnspan=3, sticky=tk.EW, pady=(8, 12)
        )

        self.output = tk.Text(frame, wrap=tk.WORD, height=16, state=tk.DISABLED)
        self.output.grid(row=3, column=0, columnspan=3, sticky=tk.NSEW)
        scrollbar = ttk.Scrollbar(frame, orient=tk.VERTICAL, command=self.output.yview)
        scrollbar.grid(row=3, column=3, sticky=tk.NS)
        self.output.configure(yscrollcommand=scrollbar.set)

    def _browse_meet(self):
        path = filedialog.askopenfilename(
            title="Choose a meet CSV",
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")],
        )
        if path:
            self.meet_path.set(path)

    def _browse_rankings(self):
        path = filedialog.askopenfilename(
            title="Choose a rankings CSV",
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")],
        )
        if path:
            self.rankings_path.set(path)

    def _run(self):
        meet_path = self.meet_path.get().strip()
        if not meet_path:
            messagebox.showwarning("Meet CSV required", "Choose a meet CSV before optimizing.")
            return

        try:
            result = optimize_meet(meet_path, self.rankings_path.get().strip() or None)
        except (OSError, ValueError) as error:
            messagebox.showerror("Could not optimize lineup", str(error))
            return

        self.output.configure(state=tk.NORMAL)
        self.output.delete("1.0", tk.END)
        self.output.insert(tk.END, result)
        self.output.configure(state=tk.DISABLED)


def main():
    root = tk.Tk()
    OptimizerApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
