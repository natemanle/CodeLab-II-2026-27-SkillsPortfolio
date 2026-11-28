import os
import tkinter as tk
from tkinter import ttk, messagebox

# Path to the default data file in the same directory as this script
DATA_FILE = r"C:\Users\WELCOME\Documents\GitHub\CodeLab-II-2026-27-SkillsPortfolio\Assessment 1 - Skills Portfolio\A1 - Resources\studentMarks.txt"
MAX_TOTAL = 160  # Maximum possible score: 3 coursework items (20 each) + 100 exam


class Student:
    "Represents a single student and calculates their marks, percentage, and grade."

    def __init__(self, number, name, cw1, cw2, cw3, exam):
        # Store ID and marks as integers, and trim extra whitespace from the name
        self.number = int(number)
        self.name = name.strip()
        self.cw = [int(cw1), int(cw2), int(cw3)]
        self.exam = int(exam)

    @property
    def cw_total(self):
        # Sum of all three coursework marks (out of 60)
        return sum(self.cw)

    @property
    def total(self):
        # Combined coursework and exam score (out of 160)
        return self.cw_total + self.exam

    @property
    def percentage(self):
        # Convert total score into a percentage
        return self.total / MAX_TOTAL * 100

    @property
    def grade(self):
        # Assign a letter grade based on percentage thresholds
        p = self.percentage
        if p >= 70:
            return "A"
        if p >= 60:
            return "B"
        if p >= 50:
            return "C"
        if p >= 40:
            return "D"
        return "F"


    def describe(self):
        # Return a formatted multi-line summary of the student's marks and grade
        return (
            f"Name:               {self.name}\n"
            f"Student Number:     {self.number}\n"
            f"Coursework (1-3):   {self.cw[0]}, {self.cw[1]}, {self.cw[2]}  "
            f"(Total: {self.cw_total} / 60)\n"
            f"Exam Mark:          {self.exam} / 100\n"
            f"Total Score:        {self.total} / {MAX_TOTAL}\n"
            f"Overall Percentage: {self.percentage:.2f}%\n"
            f"Grade:              {self.grade}"
        )


def load_students(path):
    "Read student records from a text file and return a list of Student objects."
    students = []
    with open(path, "r", encoding="utf-8") as f:
        # Ignore blank lines
        lines = [ln.strip() for ln in f if ln.strip()]
    for ln in lines[1:]:  # Skip line 0, which holds the total record count
        parts = [p.strip() for p in ln.split(",")]
        if len(parts) != 6:
            continue
        try:
            students.append(Student(*parts))
        except ValueError:
            # Skip malformed rows that cannot be converted into valid Student fields
            continue
    return students


class App(tk.Tk):
    def __init__(self, students):
        super().__init__()
        self.title("Student Manager")
        self.geometry("800x450")
        self.students = students

        buttons = ttk.Frame(self)
        buttons.pack(fill="x", padx=10, pady=10)
        ttk.Button(buttons, text="View All", command=self.view_all).pack(side="left", padx=2)
        ttk.Button(buttons, text="Highest", command=self.show_highest).pack(side="left", padx=2)
        ttk.Button(buttons, text="Lowest", command=self.show_lowest).pack(side="left", padx=2)
        ttk.Button(buttons, text="Sort ↑", command=lambda: self.sort_students(False)).pack(side="left", padx=2)
        ttk.Button(buttons, text="Sort ↓", command=lambda: self.sort_students(True)).pack(side="left", padx=2)

        columns = ("number", "name", "cw", "exam", "total", "pct", "grade")
        titles = ("ID", "Student Name", "CW (/60)", "Exam (/100)", "Total (/160)", "Percentage", "Grade")
        self.tree = ttk.Treeview(self, columns=columns, show="headings")
        for col, title in zip(columns, titles):
            self.tree.heading(col, text=title)
            self.tree.column(col, width=100, anchor="center")
        self.tree.pack(fill="both", expand=True, padx=10)

        self.status = ttk.Label(self, text="")
        self.status.pack(anchor="w", padx=10, pady=8)
        self.view_all()

    def show_table(self):
        self.tree.delete(*self.tree.get_children())
        for s in self.students:
            self.tree.insert("", "end", values=(s.number, s.name, s.cw_total, s.exam,
                                                s.total, f"{s.percentage:.2f}%", s.grade))

    def view_all(self):
        self.show_table()
        if self.students:
            avg = sum(s.percentage for s in self.students) / len(self.students)
            self.status.config(text=f"{len(self.students)} student(s)  |  Average: {avg:.2f}%")

    def show_highest(self):
        if self.students:
            messagebox.showinfo("Highest Total Score", max(self.students, key=lambda s: s.total).describe())

    def show_lowest(self):
        if self.students:
            messagebox.showinfo("Lowest Total Score", min(self.students, key=lambda s: s.total).describe())

    def sort_students(self, descending):
        self.students.sort(key=lambda s: s.total, reverse=descending)
        self.show_table()


def main():
    App(load_students(DATA_FILE)).mainloop()


if __name__ == "__main__":
    main()

