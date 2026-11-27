import random
import tkinter as tk


TOTAL_QUESTIONS = 10        # how many questions in one quiz

# Smallest and largest number for each difficulty level.
# Level 1 = one digit, level 2 = two digits, level 3 = four digits.
LEVEL_RANGES = {1: (0, 9), 2: (10, 99), 3: (1000, 9999)}

#Colours and font 
GREEN = "#1b7f3b"          # message colour for a correct answer
ERROR = "#b00020"          # message colour for a wrong answer
WARNING = "#b35c00"        # message colour for bad input
FONT = "Helvetica"


# The whole quiz lives in one class. Every "screen" is a method that draws widgets.
class MathsQuiz:
    def __init__(self, root):
        """Set up the window and the quiz state, then show the menu."""
        self.root = root                   # remember the main window
        root.title("Maths Quiz")
        root.geometry("460x400")           # window size: width x height in pixels

        # Quiz state: the things the program has to remember.
        self.frame = None                  # the current screen (a Frame)
        self.level = 1                     # 1 = easy, 2 = moderate, 3 = advanced
        self.question_number = 0           # which question we are on
        self.answer = 0                    # the correct answer to the current question

        self.displayMenu()                 # start on the menu screen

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
        """Create a button on the current screen."""
        return tk.Button(self.frame, text=text, command=command, width=width)

    # The screens and the quiz logic
    def displayMenu(self):
        """Show the difficulty menu (Easy, Moderate, Advanced)."""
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

        num1 = self.randomInt(self.level)
        num2 = self.randomInt(self.level)
        operation = self.decideOperation()
        # Work out the correct answer now, so we can compare against it later.
        self.answer = num1 + num2 if operation == "+" else num1 - num2

        self.clearFrame()                      # wipe the old screen
        self.addLabel(f"Question {self.question_number} of {TOTAL_QUESTIONS}")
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
        """Show a 'finished' screen."""
        self.clearFrame()

        self.addLabel("Quiz Complete!", 22, True, pady=(10, 15))

        self.makeButton("Back to Menu", self.displayMenu).pack(pady=4)

    # Extra functions
    def startQuiz(self, level):
        "Start a new quiz at the chosen level (the counters start from zero)."
        self.level = level
        self.question_number = 0
        self.displayProblem()

    def submitAnswer(self):
        "Check the typed answer and show Correct or Incorrect."
        # int() turns the typed text into a number. It fails if the text is not a whole number.
        try:
            user_answer = int(self.entry.get().strip())
        except ValueError:
            self.feedback.config(text="Please enter a whole number.", fg=WARNING)
            return

        correct, message = self.isCorrect(user_answer, self.answer)
        self.feedback.config(text=message, fg=GREEN if correct else ERROR)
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


if __name__ == "__main__":
    root = tk.Tk()                             # create the main window
    MathsQuiz(root)                            # build the quiz inside it
    root.mainloop()                            # keep the window open and listening for clicks
