import os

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


def view_all(students):
    if not students:
        print("There are no student records.")
        return
    print(f"{'ID':<6}{'Name':<22}{'CW':>5}{'Exam':>6}{'Total':>7}{'%':>8}  Grade")
    for s in students:
        print(f"{s.number:<6}{s.name:<22}{s.cw_total:>5}{s.exam:>6}{s.total:>7}{s.percentage:>7.2f}%  {s.grade}")
    avg = sum(s.percentage for s in students) / len(students)
    print(f"Average overall percentage: {avg:.2f}%")


def find_student(students):
    try:
        number = int(input("Student number: "))
    except ValueError:
        print("Please enter a whole number.")
        return None
    for s in students:
        if s.number == number:
            return s
    print("No student with that number.")
    return None


def view_individual(students):
    s = find_student(students)
    if s:
        print(s.describe())


def show_highest(students):
    if students:
        print(max(students, key=lambda s: s.total).describe())


def show_lowest(students):
    if students:
        print(min(students, key=lambda s: s.total).describe())


def sort_students(students, descending):
    students.sort(key=lambda s: s.total, reverse=descending)
    view_all(students)


def main():
    students = load_students(DATA_FILE)
    while True:
        print("\n1. View all students\n2. View one student\n3. Highest total\n4. Lowest total\n5. Sort ascending\n6. Sort descending\n0. Quit")
        choice = input("Choose: ").strip()
        if choice == "1":
            view_all(students)
        elif choice == "2":
            view_individual(students)
        elif choice == "3":
            show_highest(students)
        elif choice == "4":
            show_lowest(students)
        elif choice == "5":
            sort_students(students, False)
        elif choice == "6":
            sort_students(students, True)
        elif choice == "0":
            break


if __name__ == "__main__":
    main()

