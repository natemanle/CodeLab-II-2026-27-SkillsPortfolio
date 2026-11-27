import random

TOTAL_QUESTIONS = 10        # how many questions in one quiz
FIRST_TRY_POINTS = 10       # points for a right answer on the first try
SECOND_TRY_POINTS = 5       # points for a right answer on the second try

# Smallest and largest number for each difficulty level.
# Level 1 = one digit, level 2 = two digits, level 3 = four digits.
LEVEL_RANGES = {1: (0, 9), 2: (10, 99), 3: (1000, 9999)}

# A score above the cutoff earns that grade (checked from top to bottom).
GRADES = [(90, "A+"), (80, "A"), (70, "B"), (60, "C"), (50, "D")]


def randomInt(level):
    "Return a random number sized for the level (1, 2 or 4 digits)."
    # The * unpacks the pair (low, high) into two separate values.
    return random.randint(*LEVEL_RANGES[level])


def decideOperation():
    "Randomly pick '+' or '-' and return it as a character."
    return random.choice("+-")


def isCorrect(user_answer, correct_answer):
    "Compare the answers; return (True/False, message)."
    if user_answer == correct_answer:
        return True, "Correct!"
    return False, "Incorrect."


def getGrade(score):
    "Turn a score into a letter grade (A+ for over 90, F for 50 or less)."
    # Look down the GRADES list. The first cutoff the score beats gives the grade.
    # If the score beats none of them, next() falls back to "F".
    return next((grade for cutoff, grade in GRADES if score > cutoff), "F")


def displayMenu():
    "Show the difficulty menu and return the level the player picks."
    print("\nDIFFICULTY LEVEL")
    print("1. Easy\n2. Moderate\n3. Advanced")
    while True:
        choice = input("Choose 1, 2 or 3: ").strip()
        if choice in ("1", "2", "3"):
            return int(choice)                   # "2" becomes the number 2
        print("Please type 1, 2 or 3.")


def askQuestion(level):
    "Ask one question. The player gets two tries. Returns the points earned."
    num1 = randomInt(level)
    num2 = randomInt(level)
    operation = decideOperation()
    # Work out the correct answer once, so we can compare against it.
    answer = num1 + num2 if operation == "+" else num1 - num2

    attempt = 1                                  # 1 = first try, 2 = second try
    while attempt <= 2:
        try:
            guess = int(input(f"{num1} {operation} {num2} = "))
        except ValueError:                       # int() fails if the text is not a whole number
            print("Please enter a whole number.")
            continue                             # ask again - bad input does not use up a try

        correct, message = isCorrect(guess, answer)
        if correct:
            print(message)
            return FIRST_TRY_POINTS if attempt == 1 else SECOND_TRY_POINTS
        if attempt == 1:
            print(f"{message} You have one more try.")
        attempt += 1

    print(f"{message} The answer was {answer}.")
    return 0


def playQuiz(level):
    "Run one whole quiz at the chosen level and return the final score."
    score = 0
    for number in range(1, TOTAL_QUESTIONS + 1):
        print(f"\nQuestion {number} of {TOTAL_QUESTIONS}   Score: {score}")
        score += askQuestion(level)
    return score


def displayResults(score):
    "Show the final score and grade."
    print("\nQuiz Complete!")
    print(f"Your score: {score} / 100")
    print(f"Grade: {getGrade(score)}")


def main():
    while True:
        level = displayMenu()
        score = playQuiz(level)
        displayResults(score)
        if input("\nPlay again? (y/n): ").strip().lower() != "y":
            break


if __name__ == "__main__":
    main()
