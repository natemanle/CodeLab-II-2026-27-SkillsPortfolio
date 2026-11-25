import random

FILENAME = r"C:\Users\WELCOME\Documents\GitHub\CodeLab-II-2026-27-SkillsPortfolio\Assessment 1 - Skills Portfolio\A1 - Resources\randomJokes.txt"


def loadJokes(path):
    """Return a list of (setup, punchline) tuples read from the file."""
    jokes = []
    with open(path, "r", encoding="utf-8") as file:
        for line in file:
            line = line.strip()
            if "?" not in line:
                continue  # skip blank or malformed lines
            setup, punchline = line.split("?", 1)
            jokes.append((setup.strip() + "?", punchline.strip()))
    return jokes


def main():
    jokes = loadJokes(FILENAME)
    while True:
        setup, punchline = random.choice(jokes)
        print("\n" + setup)
        input("(press Enter for the punchline)")
        print(punchline)
        if input("Another joke? (y/n): ").strip().lower() != "y":
            break


if __name__ == "__main__":
    main()
