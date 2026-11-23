
import math
import random
import time
import tkinter as tk
from tkinter import messagebox

# ---------------------------------------------------------------- settings
TOTAL_QUESTIONS = 10
FIRST_TRY_POINTS = 10
SECOND_TRY_POINTS = 5

TIME_LIMIT = 30            # seconds per question
BLINK_START = 15           # start blinking when this many seconds remain
BLINK_MAX_GAP = 0.5        # slowest blink gap (seconds)
BLINK_MIN_GAP = 0.08       # fastest blink gap (seconds)
TICK_MS = 50               # how often the timer refreshes (milliseconds)

# Smallest and largest number for each difficulty level.
LEVEL_RANGES = {1: (0, 9), 2: (10, 99), 3: (1000, 9999)}

# A score above the cutoff earns that grade (checked top to bottom).
GRADES = [(90, "A+"), (80, "A"), (70, "B"), (60, "C"), (50, "D")]

# ------------------------------------------------------------------ colours
BG = "#f4f6fb"
RED = "#ff5c5c"
ACCENT = "#3b6fd4"
GREEN = "#1b7f3b"
ERROR = "#b00020"
WARNING = "#b35c00"
FONT = "Helvetica"


class MathsQuiz:
    def __init__(self, root):
        """Set up the window and the quiz state, then show the menu."""
        self.root = root
        root.title("Maths Quiz")
        root.geometry("460x400")
        root.configure(bg=BG)
        root.protocol("WM_DELETE_WINDOW", self.quitApp)

        # Quiz state
        self.frame = None
        self.level = 1
        self.score = 0
        self.question_number = 0
        self.attempt = 1
        self.answer = 0

        # Timer state
        self.timer_id = None
        self.timer_label = None
        self.end_time = 0.0
        self.next_blink = 0.0
        self.is_red = False

        self.displayMenu()

    # ------------------------------------------------------------------
    # Timer
    # ------------------------------------------------------------------
    def paint(self, color):
        """Colour the window and all its frames and labels."""
        stack = [self.root]
        while stack:
            widget = stack.pop()
            if isinstance(widget, (tk.Tk, tk.Frame, tk.Label)):
                widget.config(bg=color)
            stack.extend(widget.winfo_children())

    def cancelTimer(self):
        """Cancel the scheduled timer tick, if there is one."""
        if self.timer_id is not None:
            self.root.after_cancel(self.timer_id)
            self.timer_id = None

    def startTimer(self):
        """Start a fresh 30-second countdown for the current question."""
        self.stopTimer()
        self.end_time = time.monotonic() + TIME_LIMIT
        self.next_blink = 0.0
        self.tick()

    def stopTimer(self):
        """Stop the countdown and restore the normal background."""
        self.cancelTimer()
        if self.is_red:
            self.paint(BG)
            self.is_red = False

    def tick(self):
        """Every 50 ms: update the clock, blink if low on time, end if time is up."""
        now = time.monotonic()
        remaining = self.end_time - now

        if remaining <= 0:
            self.timeUp()
            return

        self.timer_label.config(text=f"Time left: {math.ceil(remaining)}s")

        if remaining <= BLINK_START and now >= self.next_blink:
            self.is_red = not self.is_red
            self.paint(RED if self.is_red else BG)
            # The gap shrinks as time runs down, so the blinking speeds up.
            gap = max(BLINK_MIN_GAP, BLINK_MAX_GAP * remaining / BLINK_START)
            self.next_blink = now + gap

        self.timer_id = self.root.after(TICK_MS, self.tick)

    def timeUp(self):
        """Time ran out: show the final score and close the program."""
        self.stopTimer()
        messagebox.showinfo(
            "Time's up!",
            f"You ran out of time on question {self.question_number}.\n"
            f"Final score: {self.score} / 100\n\nThe quiz will now close.")
        self.root.destroy()

    def quitApp(self):
        """Shut everything down cleanly (also used by the window's X button)."""
        self.cancelTimer()
        self.root.destroy()

    # ------------------------------------------------------------------
    # Screen helpers
    # ------------------------------------------------------------------
    def clearFrame(self):
        """Remove the current screen and make an empty one."""
        if self.frame is not None:
            self.frame.destroy()
        self.timer_label = None
        self.frame = tk.Frame(self.root, bg=BG)
        self.frame.pack(expand=True, fill="both", padx=20, pady=20)

    def addLabel(self, text, size=11, bold=False, fg="black", pady=0):
        """Add a centred label to the current screen and return it."""
        label = tk.Label(self.frame, text=text, bg=BG, fg=fg,
                         font=(FONT, size, "bold" if bold else "normal"))
        label.pack(pady=pady)
        return label

    def makeButton(self, text, command, width=22):
        """Create a styled button on the current screen."""
        return tk.Button(
            self.frame, text=text, command=command, width=width,
            font=(FONT, 12), bg=ACCENT, fg="white",
            activebackground="#2c56ab", activeforeground="white",
            relief="flat", pady=6, cursor="hand2")

    # ------------------------------------------------------------------
    # Required functions
    # ------------------------------------------------------------------
    def displayMenu(self):
        """Show the difficulty menu (Easy, Moderate, Advanced)."""
        self.clearFrame()
        self.addLabel("DIFFICULTY LEVEL", 20, True, pady=(10, 20))

        for level, name in enumerate(("Easy", "Moderate", "Advanced"), start=1):
            self.makeButton(f"{level}. {name}",
                            lambda lv=level: self.startQuiz(lv)).pack(pady=6)

    def randomInt(self, level):
        """Return a random number sized for the level (1, 2 or 4 digits)."""
        return random.randint(*LEVEL_RANGES[level])

    def decideOperation(self):
        """Randomly pick '+' or '-' and return it as a character."""
        return random.choice("+-")

    def displayProblem(self):
        """Create a new problem, show it, and start its 30-second timer."""
        self.question_number += 1
        self.attempt = 1

        num1 = self.randomInt(self.level)
        num2 = self.randomInt(self.level)
        operation = self.decideOperation()
        self.answer = num1 + num2 if operation == "+" else num1 - num2

        self.clearFrame()
        self.addLabel(f"Question {self.question_number} of {TOTAL_QUESTIONS}",
                      fg="#555")
        self.addLabel(f"Score: {self.score}", fg="#555")
        self.timer_label = self.addLabel(f"Time left: {TIME_LIMIT}s", 13, True,
                                         "#222", pady=(4, 8))
        self.addLabel(f"{num1} {operation} {num2} =", 28, True, pady=10)

        self.entry = tk.Entry(self.frame, font=(FONT, 18), width=10,
                              justify="center")
        self.entry.pack(pady=8)
        self.entry.focus_set()
        self.entry.bind("<Return>", lambda event: self.submitAnswer())

        self.feedback = tk.Label(self.frame, text="", font=(FONT, 12),
                                 bg=BG, height=2)
        self.feedback.pack()

        self.makeButton("Submit", self.submitAnswer, width=14).pack(pady=4)
        self.startTimer()

    def isCorrect(self, user_answer, correct_answer):
        """Compare the answers; return (True/False, message)."""
        if user_answer == correct_answer:
            return True, "Correct!"
        return False, "Incorrect."

    def displayResults(self):
        """Show the final score and grade, then ask to play again."""
        self.stopTimer()
        self.clearFrame()

        self.addLabel("Quiz Complete!", 22, True, pady=(10, 15))
        self.addLabel(f"Your score: {self.score} / 100", 16)
        self.addLabel(f"Grade: {self.getGrade(self.score)}", 26, True, ACCENT,
                      pady=15)

        if messagebox.askyesno("Play again?", "Would you like to play again?"):
            self.displayMenu()
            return

        self.makeButton("Play Again", self.displayMenu).pack(pady=4)
        self.makeButton("Quit", self.quitApp).pack(pady=4)

    # ------------------------------------------------------------------
    # Extra functions
    # ------------------------------------------------------------------
    def startQuiz(self, level):
        """Reset the score and show question 1."""
        self.level = level
        self.score = 0
        self.question_number = 0
        self.displayProblem()

    def submitAnswer(self):
        """Check the typed answer, update the score, and move on when done."""
        try:
            user_answer = int(self.entry.get().strip())
        except ValueError:
            self.feedback.config(text="Please enter a whole number.", fg=WARNING)
            return

        correct, message = self.isCorrect(user_answer, self.answer)

        if correct:
            self.score += FIRST_TRY_POINTS if self.attempt == 1 else SECOND_TRY_POINTS
            self.feedback.config(text=message, fg=GREEN)
            self.goToNext()
        elif self.attempt == 1:
            self.attempt = 2
            self.entry.delete(0, tk.END)
            self.feedback.config(text=f"{message} You have one more try.", fg=ERROR)
        else:
            self.feedback.config(text=f"{message} The answer was {self.answer}.",
                                 fg=ERROR)
            self.goToNext()

    def goToNext(self):
        """Stop the clock and move on after a 1-second pause for feedback."""
        self.stopTimer()
        self.entry.config(state="disabled")
        self.root.after(1000, self.nextStep)

    def nextStep(self):
        """Show the next question, or the results after the last one."""
        if self.question_number >= TOTAL_QUESTIONS:
            self.displayResults()
        else:
            self.displayProblem()

    @staticmethod
    def getGrade(score):
        """Turn a score into a letter grade (A+ for over 90, F for 50 or less)."""
        return next((grade for cutoff, grade in GRADES if score > cutoff), "F")


if __name__ == "__main__":
    root = tk.Tk()
    MathsQuiz(root)
    root.mainloop()