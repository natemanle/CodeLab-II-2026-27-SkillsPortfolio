import random
import tkinter as tk
from tkinter import messagebox

#(change these numbers to change the quiz)
TOTAL_QUESTIONS = 10        # how many questions in one quiz
FIRST_TRY_POINTS = 10       # points for a right answer on the first try
SECOND_TRY_POINTS = 5       # points for a right answer on the second try

# Smallest and largest number for each difficulty level.
# Level 1 = one digit, level 2 = two digits, level 3 = four digits.
LEVEL_RANGES = {1: (0, 9), 2: (10, 99), 3: (1000, 9999)}

# A score above the cutoff earns that grade (checked from top to bottom).
GRADES = [(90, "A+"), (80, "A"), (70, "B"), (60, "C"), (50, "D")]

#Colours and font
GREEN = "#1b7f3b"          # message colour for a correct answer
ERROR = "#b00020"          # message colour for a wrong answer
WARNING = "#b35c00"        # message colour for bad input
FONT = "Helvetica"


# The whole quiz lives in one class. Every "screen" is a method that draws widgets.
class MathsQuiz:
    def __init__(self, root):
        "Set up the window and the quiz state, then show the menu."
        self.root = root                   # remember the main window
        root.title("Maths Quiz")
        root.geometry("460x400")           # window size: width x height in pixels
        root.protocol("WM_DELETE_WINDOW", self.quitApp)  # run quitApp when the X is clicked

        # Quiz state: the things the program has to remember.
        self.frame = None                  # the current screen (a Frame)
        self.level = 1                     # 1 = easy, 2 = moderate, 3 = advanced
        self.score = 0                     # points earned so far
        self.question_number = 0           # which question we are on
        self.attempt = 1                   # 1 = first try, 2 = second try
        self.answer = 0                    # the correct answer to the current question

        self.displayMenu()                 # start on the menu screen


    def quitApp(self):
        """Close the program."""
        self.root.destroy()

    # Screen helpers
    def clearFrame(self):
        "Remove the current screen and make an empty one."
        if self.frame is not None:
            self.frame.destroy()               # destroying a frame also destroys everything inside it
        self.frame = tk.Frame(self.root)
        self.frame.pack(expand=True, fill="both", padx=20, pady=20)

    def addLabel(self, text, size=11, bold=False, pady=0):
        "Add a centred label to the current screen and return it."
        label = tk.Label(self.frame, text=text,
                         font=(FONT, size, "bold" if bold else "normal"))
        label.pack(pady=pady)
        return label

    def makeButton(self, text, command, width=22):
        "Create a button on the current screen."
        return tk.Button(self.frame, text=text, command=command, width=width)

    # The screens and the quiz logic
    def displayMenu(self):
        "Show the difficulty menu (Easy, Moderate, Advanced)."
        self.clearFrame()
        self.addLabel("DIFFICULTY LEVEL", 20, True, pady=(10, 20))

        # One button per level. enumerate(..., start=1) counts 1, 2, 3.
        for level, name in enumerate(("Easy", "Moderate", "Advanced"), start=1):
            # lv=level saves THIS loop's level inside the lambda.
            # Without it, every button would use the last level.
            self.makeButton(f"{level}. {name}",
                            lambda lv=level: self.startQuiz(lv)).pack(pady=6)

    def randomInt(self, level):
        "Return a random number sized for the level (1, 2 or 4 digits)."
        # The * unpacks the pair (low, high) into two separate values.
        return random.randint(*LEVEL_RANGES[level])

    def decideOperation(self):
        "Randomly pick '+' or '-' and return it as a character."
        return random.choice("+-")

    def displayProblem(self):
        "Create a new problem and show it."
        self.question_number += 1              # move on to the next question
        self.attempt = 1                       # every question starts on the first try

        num1 = self.randomInt(self.level)
        num2 = self.randomInt(self.level)
        operation = self.decideOperation()
        # Work out the correct answer now, so we can compare against it later.
        self.answer = num1 + num2 if operation == "+" else num1 - num2

        self.clearFrame()                      # wipe the old screen
        self.addLabel(f"Question {self.question_number} of {TOTAL_QUESTIONS}")
        self.addLabel(f"Score: {self.score}")
        self.addLabel(f"{num1} {operation} {num2} =", 28, True, pady=10)

        # The box where the player types the answer.
        self.entry = tk.Entry(self.frame, font=(FONT, 18), width=10,
                              justify="center")
        self.entry.pack(pady=8)
        self.entry.focus_set()                 # put the cursor in the box
        # Pressing Enter does the same as clicking Submit.
        self.entry.bind("<Return>", lambda event: self.submitAnswer())

        # An empty label that will say "Correct!", "Incorrect." and so on.
        self.feedback = tk.Label(self.frame, text="", font=(FONT, 12),
                                 height=2)
        self.feedback.pack()

        self.makeButton("Submit", self.submitAnswer, width=14).pack(pady=4)

    def isCorrect(self, user_answer, correct_answer):
        "Compare the answers; return (True/False, message)."
        if user_answer == correct_answer:
            return True, "Correct!"
        return False, "Incorrect."

    def displayResults(self):
        "Show the final score and grade, then ask to play again."
        self.clearFrame()

        self.addLabel("Quiz Complete!", 22, True, pady=(10, 15))
        self.addLabel(f"Your score: {self.score} / 100", 16)
        self.addLabel(f"Grade: {self.getGrade(self.score)}", 26, True, pady=15)

        # A pop-up asks the question. If the player says Yes, go straight to the menu.
        if messagebox.askyesno("Play again?", "Would you like to play again?"):
            self.displayMenu()
            return

        # If they said No, leave the buttons on screen so they can still choose.
        self.makeButton("Play Again", self.displayMenu).pack(pady=4)
        self.makeButton("Quit", self.quitApp).pack(pady=4)

    # Extra functions
    def startQuiz(self, level):
        "Start a new quiz at the chosen level (the counters start from zero)."
        self.level = level
        self.score = 0
        self.question_number = 0
        self.displayProblem()

    def submitAnswer(self):
        "Check the typed answer, update the score, and move on when done."
        # int() turns the typed text into a number. It fails if the text is not a whole number.
        try:
            user_answer = int(self.entry.get().strip())
        except ValueError:
            self.feedback.config(text="Please enter a whole number.", fg=WARNING)
            return

        correct, message = self.isCorrect(user_answer, self.answer)

        if correct:
            # 10 points for a first-try answer, 5 for a second-try answer.
            self.score += FIRST_TRY_POINTS if self.attempt == 1 else SECOND_TRY_POINTS
            self.feedback.config(text=message, fg=GREEN)
            self.goToNext()
        elif self.attempt == 1:
            # Wrong the first time: allow one more try.
            self.attempt = 2
            self.entry.delete(0, tk.END)       # empty the box
            self.feedback.config(text=f"{message} You have one more try.", fg=ERROR)
        else:
            # Wrong the second time: show the answer and move on.
            self.feedback.config(text=f"{message} The answer was {self.answer}.",
                                 fg=ERROR)
            self.goToNext()

    def goToNext(self):
        "Move on after a 1-second pause so the player can read the feedback."
        self.entry.config(state="disabled")    # the player can no longer type
        self.root.after(1000, self.nextStep)   # call nextStep after 1000 ms

    def nextStep(self):
        "Show the next question, or the results after the last one."
        if self.question_number >= TOTAL_QUESTIONS:
            self.displayResults()
        else:
            self.displayProblem()

    @staticmethod
    def getGrade(score):
        "Turn a score into a letter grade (A+ for over 90, F for 50 or less)."
        # Look down the GRADES list. The first cutoff the score beats gives the grade.
        # If the score beats none of them, next() falls back to "F".
        return next((grade for cutoff, grade in GRADES if score > cutoff), "F")


if __name__ == "__main__":
    root = tk.Tk()                             # create the main window
    MathsQuiz(root)                            # build the quiz inside it
    root.mainloop()                            # keep the window open and listening for clicks
