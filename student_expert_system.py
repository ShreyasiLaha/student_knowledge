"""
Student Knowledge-Based Expert System
-------------------------------------
Topic: Knowledge & Reasoning | Knowledge Representation: Predicate Logic, Rules
Output: Student status / recommendation

How it works (simple idea):
1. The user enters facts about a student (attendance, marks, etc.).
2. The facts are converted into predicates, e.g. LowAttendance(student).
3. A rule base (IF ... THEN ...) is checked against the facts.
4. Every rule that matches "fires" and gives a conclusion + recommendation.

Run:
    python student_expert_system.py
    (Tkinter comes with Python)
"""

import tkinter as tk
from tkinter import ttk, messagebox

# ---------------------------------------------------------------
# PART 1: KNOWLEDGE BASE (the rules)
# Each rule = (rule name, list of predicates needed, conclusion, advice)
# Read as: IF all predicates are true THEN conclusion
# ---------------------------------------------------------------
RULES = [
    ("R1", ["LowAttendance"], "Attendance Shortage",
     "Attend more classes. Aim for at least 75% attendance."),
    ("R2", ["HighAttendance", "HighMarks", "AssignmentsDone"], "Excellent Student",
     "Great work! Try advanced topics, projects or competitions."),
    ("R3", ["LowMarks", "LowStudyHours"], "At Risk",
     "Increase daily study time and meet your teacher for guidance."),
    ("R4", ["LowMarks", "HighStudyHours"], "Needs Better Study Method",
     "You study enough, so change HOW you study: practice problems and revise."),
    ("R5", ["AverageMarks", "AssignmentsDone"], "Satisfactory Student",
     "Good progress. Revise regularly to move into the top group."),
    ("R6", ["AssignmentsPending"], "Incomplete Assignments",
     "Submit your pending assignments as soon as possible."),
    ("R7", ["HighMarks", "LowAttendance"], "Talented but Irregular",
     "You score well, but attend regularly to stay consistent."),
    ("R8", ["AverageMarks", "LowAttendance"], "Needs Improvement",
     "Improve attendance first; marks will follow."),
]


# ---------------------------------------------------------------
# PART 2: FACTS -> PREDICATES
# Turn raw numbers into logical predicates about the student.
# ---------------------------------------------------------------
def build_facts(attendance, marks, study_hours, assignments_done):
    facts = set()

    # Attendance predicates
    if attendance >= 75:
        facts.add("HighAttendance")
    else:
        facts.add("LowAttendance")

    # Marks predicates
    if marks >= 75:
        facts.add("HighMarks")
    elif marks >= 50:
        facts.add("AverageMarks")
    else:
        facts.add("LowMarks")

    # Study hours predicates
    if study_hours >= 3:
        facts.add("HighStudyHours")
    else:
        facts.add("LowStudyHours")

    # Assignment predicates
    if assignments_done:
        facts.add("AssignmentsDone")
    else:
        facts.add("AssignmentsPending")

    return facts


# ---------------------------------------------------------------
# PART 3: INFERENCE ENGINE
# Check every rule: if all its predicates are in the facts, it fires.
# ---------------------------------------------------------------
def infer(facts):
    fired = []
    for name, conditions, conclusion, advice in RULES:
        if all(c in facts for c in conditions):
            fired.append((name, conditions, conclusion, advice))
    return fired


def overall_status(fired):
    """Pick one overall status from the rules that fired."""
    names = [f[2] for f in fired]
    for status in [
        "Excellent Student",
        "At Risk",
        "Needs Better Study Method",
        "Talented but Irregular",
        "Needs Improvement",
        "Satisfactory Student",
        "Attendance Shortage",
        "Incomplete Assignments",
    ]:
        if status in names:
            return status
    return "No specific status found"


def build_report_text(name, facts, fired):
    """Create the text shown in the result box (facts, rules fired, advice)."""
    text = f"Student: {name}\n\n"
    text += "FACTS (Predicates):\n"
    for f in sorted(facts):
        text += f"  {f}({name})\n"

    text += "\nRULES FIRED (Reasoning):\n"
    if fired:
        for rname, conds, concl, advice in fired:
            cond_text = " AND ".join(f"{c}(x)" for c in conds)
            text += f"  {rname}: IF {cond_text} THEN {concl}(x)\n"
    else:
        text += "  No rule matched.\n"

    text += "\nRECOMMENDATIONS:\n"
    if fired:
        for i, (_, _, _, advice) in enumerate(fired, 1):
            text += f"  {i}. {advice}\n"
    else:
        text += "  Keep up your current effort.\n"

    return text


# ---------------------------------------------------------------
# PART 4: FRONT END (Tkinter GUI)
# ---------------------------------------------------------------
class ExpertSystemApp:
    def __init__(self, root):
        self.root = root
        root.title("Student Knowledge-Based Expert System")
        root.geometry("640x640")
        root.configure(bg="#f4f6fb")

        # ----- Title -----
        tk.Label(
            root,
            text="Student Expert System",
            font=("Arial", 20, "bold"),
            bg="#f4f6fb",
            fg="#1f3a68",
        ).pack(pady=(15, 0))
        tk.Label(
            root,
            text="Enter student details to get status & recommendation",
            font=("Arial", 10),
            bg="#f4f6fb",
            fg="#555",
        ).pack(pady=(0, 10))

        # ----- Input form -----
        form = tk.Frame(root, bg="white", padx=20, pady=15, relief="groove", bd=2)
        form.pack(padx=20, pady=5, fill="x")

        tk.Label(form, text="Student Name:", bg="white").grid(row=0, column=0, sticky="w", pady=6)
        self.name_var = tk.StringVar()
        tk.Entry(form, textvariable=self.name_var, width=30).grid(row=0, column=1, pady=6)

        tk.Label(form, text="Attendance (%):", bg="white").grid(row=1, column=0, sticky="w", pady=6)
        self.att_var = tk.StringVar()
        tk.Entry(form, textvariable=self.att_var, width=30).grid(row=1, column=1, pady=6)

        tk.Label(form, text="Average Marks (%):", bg="white").grid(row=2, column=0, sticky="w", pady=6)
        self.marks_var = tk.StringVar()
        tk.Entry(form, textvariable=self.marks_var, width=30).grid(row=2, column=1, pady=6)

        tk.Label(form, text="Study Hours per Day:", bg="white").grid(row=3, column=0, sticky="w", pady=6)
        self.hours_var = tk.StringVar()
        tk.Entry(form, textvariable=self.hours_var, width=30).grid(row=3, column=1, pady=6)

        tk.Label(form, text="Assignments Submitted?", bg="white").grid(row=4, column=0, sticky="w", pady=6)
        self.assign_var = tk.StringVar(value="Yes")
        ttk.Combobox(
            form,
            textvariable=self.assign_var,
            values=["Yes", "No"],
            state="readonly",
            width=27,
        ).grid(row=4, column=1, pady=6)

        # ----- Buttons -----
        btns = tk.Frame(root, bg="#f4f6fb")
        btns.pack(pady=10)
        tk.Button(
            btns,
            text="Analyze",
            command=self.analyze,
            bg="#1f3a68",
            fg="white",
            font=("Arial", 11, "bold"),
            width=12,
        ).grid(row=0, column=0, padx=8)
        tk.Button(
            btns,
            text="Clear",
            command=self.clear,
            bg="#c0392b",
            fg="white",
            font=("Arial", 11, "bold"),
            width=12,
        ).grid(row=0, column=1, padx=8)

        # ----- Result area -----
        self.status_label = tk.Label(root, text="", font=("Arial", 15, "bold"), bg="#f4f6fb")
        self.status_label.pack(pady=(5, 0))

        self.output = tk.Text(root, height=14, width=72, wrap="word", font=("Consolas", 10))
        self.output.pack(padx=20, pady=10)
        self.output.config(state="disabled")

    # ----- Button actions -----
    def analyze(self):
        # 1. Read and validate input
        try:
            name = self.name_var.get().strip() or "Student"
            attendance = float(self.att_var.get())
            marks = float(self.marks_var.get())
            hours = float(self.hours_var.get())
            if not (0 <= attendance <= 100 and 0 <= marks <= 100 and 0 <= hours <= 24):
                raise ValueError
        except ValueError:
            messagebox.showerror(
                "Invalid input",
                "Please enter valid numbers:\nAttendance and Marks: 0-100\nStudy hours: 0-24",
            )
            return

        assignments_done = self.assign_var.get() == "Yes"

        # 2. Facts -> predicates
        facts = build_facts(attendance, marks, hours, assignments_done)

        # 3. Run inference engine
        fired = infer(facts)
        status = overall_status(fired)

        # 4. Show results
        self.status_label.config(
            text=f"Status: {status}",
            fg="#1e8449" if "Excellent" in status or "Satisfactory" in status else "#c0392b",
        )
        text = build_report_text(name, facts, fired)
        self.output.config(state="normal")
        self.output.delete("1.0", tk.END)
        self.output.insert(tk.END, text)
        self.output.config(state="disabled")

    def clear(self):
        for var in (self.name_var, self.att_var, self.marks_var, self.hours_var):
            var.set("")
        self.assign_var.set("Yes")
        self.status_label.config(text="")
        self.output.config(state="normal")
        self.output.delete("1.0", tk.END)
        self.output.config(state="disabled")


# ---------------------------------------------------------------
# Run the app
# ---------------------------------------------------------------
if __name__ == "__main__":
    root = tk.Tk()
    app = ExpertSystemApp(root)
    root.mainloop()
