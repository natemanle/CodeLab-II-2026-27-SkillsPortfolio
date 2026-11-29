import os
import tkinter as tk
from tkinter import ttk, messagebox, filedialog, simpledialog

# Path to the default data file in the same directory as this script
DATA_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "C:\\Users\\WELCOME\\Documents\\GitHub\\CodeLab-II-2026-27-SkillsPortfolio\\Assessment 1 - Skills Portfolio\\A1 - Resources\\studentMarks.txt")
MAX_TOTAL = 160  # Maximum possible score: 3 coursework items (20 each) + 100 exam

# Color palette constants for the GUI
BG_APP = "#f1f5f9"
BG_CARD = "#ffffff"
TEXT_DARK = "#0f172a"
TEXT_MUTED = "#475569"
ACCENT = "#2563eb"
ACCENT_HOVER = "#1d4ed8"
DANGER = "#dc2626"
BORDER = "#cbd5e1"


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

    def to_line(self):
        # Format student attributes as a single comma-separated line for saving
        return f"{self.number},{self.name},{self.cw[0]},{self.cw[1]},{self.cw[2]},{self.exam}"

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


def save_students(path, students):
    "Write the student count and all student records back to the text file."
    with open(path, "w", encoding="utf-8") as f:
        f.write(f"{len(students)}\n")
        for s in students:
            f.write(s.to_line() + "\n")


class StudentDialog(simpledialog.Dialog):
    "Modal dialog used to add a new student or edit an existing student's marks."

    def __init__(self, parent, title, existing_numbers, student=None):
        self.existing_numbers = existing_numbers
        self.student = student  # None when adding; an existing Student when updating
        self.result = None
        super().__init__(parent, title)

    def body(self, master):
        # Create labeled input fields for student details and marks
        master.configure(padx=12, pady=10)
        labels = [
            "Student number (1000-9999)",
            "Name",
            "Coursework 1 (0-20)",
            "Coursework 2 (0-20)",
            "Coursework 3 (0-20)",
            "Exam mark (0-100)",
        ]
        self.entries = []
        for i, text in enumerate(labels):
            ttk.Label(master, text=text).grid(row=i, column=0, sticky="w", padx=(0, 10), pady=5)
            e = ttk.Entry(master, width=28)
            e.grid(row=i, column=1, pady=5)
            self.entries.append(e)

        # Pre-fill fields when updating an existing student
        if self.student:
            s = self.student
            values = [s.number, s.name, *s.cw, s.exam]
            for e, v in zip(self.entries, values):
                e.insert(0, str(v))
            self.entries[0].config(state="disabled")  # Prevent changing the student ID
        return self.entries[1] if self.student else self.entries[0]

    def validate(self):
        # Check that all inputs are present, properly typed, and within allowed ranges
        try:
            if self.student:
                number = self.student.number
            else:
                number = int(self.entries[0].get())
                if not 1000 <= number <= 9999:
                    raise ValueError("Student number must be between 1000 and 9999.")
                if number in self.existing_numbers:
                    raise ValueError("That student number already exists.")
            name = self.entries[1].get().strip()
            if not name or "," in name:
                raise ValueError("Enter a name (commas are not allowed).")
            cw = []
            for i in range(2, 5):
                v = int(self.entries[i].get())
                if not 0 <= v <= 20:
                    raise ValueError("Coursework marks must be between 0 and 20.")
                cw.append(v)
            exam = int(self.entries[5].get())
            if not 0 <= exam <= 100:
                raise ValueError("Exam mark must be between 0 and 100.")
        except ValueError as err:
            msg = str(err)
            if msg.startswith("invalid literal"):
                msg = "Marks and student number must be whole numbers."
            messagebox.showerror("Invalid input", msg, parent=self)
            return False

        # Save validated tuple so apply() can build the Student object
        self._values = (number, name, *cw, exam)
        return True

    def apply(self):
        # Construct the resulting Student instance once validation succeeds
        self.result = Student(*self._values)


class App(tk.Tk):
    "Main Tkinter window for viewing, sorting, adding, updating, and deleting student marks."

    def __init__(self, students, path):
        super().__init__()
        self.title("Student Manager")
        self.geometry("980x620")
        self.minsize(820, 520)
        self.configure(bg=BG_APP)
        self.students = students
        self.path = path

        # Configure visual styles, build widgets, and show initial records
        self._setup_styles()
        self._build_ui()
        self.refresh_all(select_first=False)
        self.view_all()

    def _setup_styles(self):
        "Configure ttk widget themes, fonts, colors, and button/table appearances."
        style = ttk.Style(self)
        if "clam" in style.theme_names():
            style.theme_use("clam")

        style.configure(".", background=BG_APP, foreground=TEXT_DARK, font=("Segoe UI", 10))
        style.configure("Card.TFrame", background=BG_CARD, relief="solid", borderwidth=1, bordercolor=BORDER)
        style.configure("Header.TFrame", background=BG_CARD, relief="solid", borderwidth=1, bordercolor=BORDER)
        style.configure("Title.TLabel", background=BG_CARD, foreground=TEXT_DARK, font=("Segoe UI", 15, "bold"))
        style.configure("Subtitle.TLabel", background=BG_CARD, foreground=TEXT_MUTED, font=("Segoe UI", 9))
        style.configure("Stat.TLabel", background=BG_CARD, foreground=ACCENT, font=("Segoe UI", 10, "bold"))
        style.configure("SectionTitle.TLabel", background=BG_CARD, foreground=TEXT_DARK, font=("Segoe UI", 10, "bold"))
        style.configure("Card.TLabelframe", background=BG_CARD, foreground=TEXT_DARK, borderwidth=1, relief="solid")
        style.configure("Card.TLabelframe.Label", background=BG_CARD, foreground=ACCENT, font=("Segoe UI", 9, "bold"))

        style.configure("TButton", padding=(10, 6), font=("Segoe UI", 9))
        style.map("TButton", background=[("active", "#e2e8f0")])

        style.configure("Primary.TButton", background=ACCENT, foreground="white", padding=(10, 6), font=("Segoe UI", 9, "bold"))
        style.map("Primary.TButton",
                  background=[("active", ACCENT_HOVER), ("disabled", "#94a3b8")],
                  foreground=[("disabled", "#e2e8f0")])

        style.configure("Danger.TButton", foreground=DANGER, padding=(10, 6), font=("Segoe UI", 9))
        style.map("Danger.TButton", background=[("active", "#fee2e2")])

        style.configure("Treeview",
                        background=BG_CARD,
                        fieldbackground=BG_CARD,
                        foreground=TEXT_DARK,
                        rowheight=28,
                        font=("Segoe UI", 10))
        style.configure("Treeview.Heading",
                        background="#e2e8f0",
                        foreground=TEXT_DARK,
                        font=("Segoe UI", 9, "bold"),
                        padding=(6, 6))
        style.map("Treeview", background=[("selected", "#dbeafe")], foreground=[("selected", TEXT_DARK)])

    def _build_ui(self):
        "Create the header bar, left action sidebar, and right table/detail display area."
        # Top header bar displaying app title and live class statistics
        header = ttk.Frame(self, style="Header.TFrame", padding=(16, 12))
        header.pack(fill="x", padx=14, pady=(14, 10))

        left_hdr = ttk.Frame(header, style="Header.TFrame")
        left_hdr.pack(side="left")
        ttk.Label(left_hdr, text="Student Marks Manager", style="Title.TLabel").pack(anchor="w")

        self.stats_label = ttk.Label(header, text="", style="Stat.TLabel")
        self.stats_label.pack(side="right", anchor="center")

        # Main split area containing controls on the left and results on the right
        main = ttk.Frame(self)
        main.pack(fill="both", expand=True, padx=14, pady=(0, 14))

        # Left sidebar for selection, reports, sorting, and record management
        sidebar = ttk.Frame(main, style="Card.TFrame", padding=12, width=275)
        sidebar.pack(side="left", fill="y", padx=(0, 12))
        sidebar.pack_propagate(False)

        # Student selector dropdown and single-student actions
        sel_box = ttk.Labelframe(sidebar, text="Student Selection", style="Card.TLabelframe", padding=10)
        sel_box.pack(fill="x", pady=(0, 10))

        self.selector = ttk.Combobox(sel_box, state="readonly")
        self.selector.pack(fill="x", pady=(0, 6))
        self.selector.bind("<<ComboboxSelected>>", lambda e: self.view_individual())

        row_sel = ttk.Frame(sel_box)
        row_sel.pack(fill="x")
        ttk.Button(row_sel, text="View Record", command=self.view_individual).pack(side="left", expand=True, fill="x", padx=(0, 3))
        ttk.Button(row_sel, text="Update", command=self.update_student).pack(side="left", expand=True, fill="x", padx=(3, 0))

        ttk.Button(sel_box, text="Delete Selected Student", style="Danger.TButton",
                   command=self.delete_student).pack(fill="x", pady=(6, 0))

        # Report buttons for viewing all students or top/bottom performers
        rep_box = ttk.Labelframe(sidebar, text="Reports", style="Card.TLabelframe", padding=10)
        rep_box.pack(fill="x", pady=(0, 10))

        ttk.Button(rep_box, text="View All Students", style="Primary.TButton",
                   command=self.view_all).pack(fill="x", pady=(0, 5))

        hl_row = ttk.Frame(rep_box)
        hl_row.pack(fill="x")
        ttk.Button(hl_row, text="Highest", command=self.show_highest).pack(side="left", expand=True, fill="x", padx=(0, 3))
        ttk.Button(hl_row, text="Lowest", command=self.show_lowest).pack(side="left", expand=True, fill="x", padx=(3, 0))

        # Controls for sorting by total score and adding new records
        act_box = ttk.Labelframe(sidebar, text="Sort & Records", style="Card.TLabelframe", padding=10)
        act_box.pack(fill="x")

        sort_row = ttk.Frame(act_box)
        sort_row.pack(fill="x", pady=(0, 6))
        ttk.Button(sort_row, text="Sort ↑", command=lambda: self.sort_students(False)).pack(side="left", expand=True, fill="x", padx=(0, 3))
        ttk.Button(sort_row, text="Sort ↓", command=lambda: self.sort_students(True)).pack(side="left", expand=True, fill="x", padx=(3, 0))

        ttk.Button(act_box, text="Add New Student", style="Primary.TButton",
                   command=self.add_student).pack(fill="x")

        # Right content area for displaying either a multi-row table or a single detail card
        content = ttk.Frame(main, style="Card.TFrame", padding=14)
        content.pack(side="right", fill="both", expand=True)

        self.view_heading = ttk.Label(content, text="All Student Records", style="SectionTitle.TLabel")
        self.view_heading.pack(anchor="w", pady=(0, 8))

        # Scrollable table view for listing all or sorted students
        self.table_frame = ttk.Frame(content)
        columns = ("number", "name", "cw", "exam", "total", "pct", "grade")
        self.tree = ttk.Treeview(self.table_frame, columns=columns, show="headings", selectmode="browse")

        headings = {
            "number": ("ID", 75, "center"),
            "name": ("Student Name", 190, "w"),
            "cw": ("CW (/60)", 85, "center"),
            "exam": ("Exam (/100)", 95, "center"),
            "total": ("Total (/160)", 95, "center"),
            "pct": ("Percentage", 95, "center"),
            "grade": ("Grade", 70, "center"),
        }
        for col, (text, width, anchor) in headings.items():
            self.tree.heading(col, text=text, anchor=anchor)
            self.tree.column(col, width=width, anchor=anchor, minwidth=60)

        scrollbar = ttk.Scrollbar(self.table_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        self.tree.bind("<<TreeviewSelect>>", self._on_tree_select)

        # Read-only text box for displaying individual student details or status messages
        self.detail_box = tk.Text(
            content,
            wrap="word",
            font=("Consolas", 11),
            bg="#f8fafc",
            fg=TEXT_DARK,
            relief="flat",
            padx=16,
            pady=14,
            state="disabled",
            height=12,
        )

        self.status_label = ttk.Label(content, text="", style="Subtitle.TLabel")
        self.status_label.pack(anchor="w", pady=(8, 0))

    def _on_tree_select(self, _event=None):
        "Sync the sidebar student dropdown when a row in the table is clicked."
        sel = self.tree.selection()
        if not sel:
            return
        try:
            num = int(self.tree.item(sel[0], "values")[0])
        except (IndexError, ValueError):
            return
        for s in self.students:
            if s.number == num:
                self.selector.set(f"{s.number} - {s.name}")
                break

    def _show_table(self, heading, students, footer=""):
        "Switch to the table view and populate it with the given student list."
        self.view_heading.config(text=heading)
        self.detail_box.pack_forget()
        self.table_frame.pack(fill="both", expand=True)

        # Clear existing rows before inserting updated records
        self.tree.delete(*self.tree.get_children())
        for s in students:
            self.tree.insert(
                "",
                "end",
                values=(
                    s.number,
                    s.name,
                    f"{s.cw_total}",
                    f"{s.exam}",
                    f"{s.total}",
                    f"{s.percentage:.2f}%",
                    s.grade,
                ),
            )
        self.status_label.config(text=footer)

    def _show_detail(self, heading, text, footer=""):
        "Switch to the detail text view and display formatted text."
        self.view_heading.config(text=heading)
        self.table_frame.pack_forget()
        self.detail_box.pack(fill="both", expand=True)

        # Temporarily enable editing to update text, then lock it again
        self.detail_box.config(state="normal")
        self.detail_box.delete("1.0", "end")
        self.detail_box.insert("end", text)
        self.detail_box.config(state="disabled")
        self.status_label.config(text=footer)

    def refresh_stats(self):
        "Update the header label with total student count and average percentage."
        if not self.students:
            self.stats_label.config(text="0 Students  |  Avg: 0.00%")
            return
        avg = sum(s.percentage for s in self.students) / len(self.students)
        self.stats_label.config(text=f"{len(self.students)} Students  |  Class Avg: {avg:.2f}%")

    def refresh_selector(self, keep=None, select_first=False):
        "Update the dropdown options to match the current list of students."
        values = [f"{s.number} - {s.name}" for s in self.students]
        self.selector["values"] = values
        if keep is not None and keep in values:
            self.selector.set(keep)
        elif select_first and values:
            self.selector.set(values[0])
        else:
            self.selector.set("")

    def refresh_all(self, keep=None, select_first=False):
        "Refresh both the header statistics and the student dropdown."
        self.refresh_stats()
        self.refresh_selector(keep=keep, select_first=select_first)

    def selected_student(self):
        "Return the Student matching the dropdown selection, or show a prompt if none is chosen."
        idx = self.selector.current()
        if idx < 0:
            messagebox.showinfo("Select a student", "Please choose a student from the drop-down list or table first.")
            return None
        return self.students[idx]

    def save(self):
        "Persist current student records to disk and show an error dialog if writing fails."
        try:
            save_students(self.path, self.students)
        except OSError as err:
            messagebox.showerror("Save failed", f"Could not write to file:\n{err}")

    # Menu actions 
    def view_all(self):
        "Display all students in the table along with the class average percentage."
        if not self.students:
            self._show_detail("All Student Records", "There are no student records.")
            return
        avg = sum(s.percentage for s in self.students) / len(self.students)
        self._show_table(
            "All Student Records",
            self.students,
            footer=f"Showing {len(self.students)} student(s)  •  Average overall percentage: {avg:.2f}%",
        )

    def view_individual(self):
        "Show detailed marks, percentage, and grade for the currently selected student."
        s = self.selected_student()
        if s:
            self._show_detail(f"Student Record — {s.name}", s.describe())

    def show_highest(self):
        "Find and display the student with the highest total score."
        if self.students:
            top = max(self.students, key=lambda s: s.total)
            self._show_detail("Highest Total Score", top.describe(), footer=f"Top score: {top.total} / {MAX_TOTAL}")

    def show_lowest(self):
        "Find and display the student with the lowest total score."
        if self.students:
            low = min(self.students, key=lambda s: s.total)
            self._show_detail("Lowest Total Score", low.describe(), footer=f"Lowest score: {low.total} / {MAX_TOTAL}")

    def sort_students(self, descending):
        "Sort students in-place by total score (ascending or descending) and update the view."
        self.students.sort(key=lambda s: s.total, reverse=descending)
        self.refresh_all()
        order = "Descending (Highest First)" if descending else "Ascending (Lowest First)"
        self._show_table(f"Sorted by Total Score — {order}", self.students, footer=f"Sorted {len(self.students)} record(s).")

    def add_student(self):
        "Open a dialog to add a new student, save to file, and display the new record."
        dlg = StudentDialog(self, "Add Student", {s.number for s in self.students})
        if dlg.result:
            self.students.append(dlg.result)
            self.save()
            label = f"{dlg.result.number} - {dlg.result.name}"
            self.refresh_all(keep=label)
            self._show_detail("Student Added", dlg.result.describe(), footer="Saved to studentMarks.txt")

    def delete_student(self):
        "Prompt for confirmation and remove the selected student from the list and file."
        s = self.selected_student()
        if s and messagebox.askyesno("Delete Student", f"Delete {s.name} ({s.number})?"):
            self.students.remove(s)
            self.save()
            self.refresh_all()
            self._show_detail("Record Deleted", f"Removed {s.name} (ID: {s.number}).", footer="Saved to studentMarks.txt")

    def update_student(self):
        "Open a dialog to edit the selected student's details/marks and save changes."
        s = self.selected_student()
        if not s:
            return
        dlg = StudentDialog(self, "Update Student", set(), student=s)
        if dlg.result:
            self.students[self.students.index(s)] = dlg.result
            self.save()
            label = f"{dlg.result.number} - {dlg.result.name}"
            self.refresh_all(keep=label)
            self._show_detail("Student Updated", dlg.result.describe(), footer="Saved to studentMarks.txt")


def main():
    "Locate the student marks file, load records, and start the Tkinter GUI."
    path = DATA_FILE
    # Ask the user to pick a file if the default studentMarks.txt does not exist
    if not os.path.exists(path):
        root = tk.Tk()
        root.withdraw()
        path = filedialog.askopenfilename(title="Select studentMarks.txt",
                                          filetypes=[("Text files", "*.txt")])
        root.destroy()
        if not path:
            return
    try:
        students = load_students(path)
    except OSError as err:
        messagebox.showerror("Error", f"Could not read file:\n{err}")
        return
    App(students, path).mainloop()


if __name__ == "__main__":
    main()