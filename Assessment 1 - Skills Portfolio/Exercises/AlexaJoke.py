import os
import random
import tkinter as tk
from tkinter import filedialog, messagebox

FILENAME = r"C:\Users\WELCOME\Documents\GitHub\CodeLab-II-2026-27-SkillsPortfolio\Assessment 1 - Skills Portfolio\A1 - Resources\randomJokes.txt"


def findJokeFile():
    """Look for randomJokes.txt in the usual places; ask the user if missing."""
    here = os.path.dirname(os.path.abspath(__file__))
    candidates = [
        os.path.join(here, FILENAME),
        os.path.join(here, "resources", FILENAME),
        os.path.join(here, "..", "resources", FILENAME),
        os.path.join(os.getcwd(), FILENAME),
        os.path.join(os.getcwd(), "resources", FILENAME),
    ]
    for path in candidates:
        if os.path.isfile(path):
            return path

    messagebox.showinfo("Joke file not found",
                        f"Couldn't find {FILENAME}. Please select it.")
    return filedialog.askopenfilename(title=f"Select {FILENAME}",
                                      filetypes=[("Text files", "*.txt")])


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


class JokeAssistant:
    def __init__(self, root, jokes):
        self.root = root
        self.jokes = jokes
        self.current = None

        root.title("Alexa Joke Assistant")
        root.geometry("560x380")
        root.minsize(420, 300)

        container = tk.Frame(root)
        container.pack(expand=True, fill="both", padx=20, pady=20)

        tk.Label(container, text="Joke Assistant", font=("Helvetica", 22, "bold")).pack(pady=(10, 8))

        self.setup_label = tk.Label(container, text="", wraplength=500, justify="center")
        self.setup_label.pack(pady=(4, 4))

        self.punchline_label = tk.Label(container, text="", wraplength=500, justify="center")
        self.punchline_label.pack(pady=(0, 12))

        button_frame = tk.Frame(container)
        button_frame.pack(pady=6)

        self.tell_button = tk.Button(button_frame, text="Alexa tell me a Joke",
                                     command=self.nextJoke, width=24)
        self.tell_button.grid(row=0, column=0, columnspan=2, pady=4)

        self.punch_button = tk.Button(button_frame, text="Show Punchline",
                                      command=self.showPunchline, width=16)
        self.punch_button.grid(row=1, column=0, padx=4, pady=4)
        self.punch_button.config(state="disabled")

        self.next_button = tk.Button(button_frame, text="Next Joke",
                                     command=self.nextJoke, width=16)
        self.next_button.grid(row=1, column=1, padx=4, pady=4)
        self.next_button.config(state="disabled")

        tk.Button(button_frame, text="Quit", command=root.destroy,
                  width=16).grid(row=2, column=0, columnspan=2, pady=4)

    def nextJoke(self):
        """Pick a random joke and show its setup only."""
        self.current = random.choice(self.jokes)
        self.setup_label.config(text=self.current[0])
        self.punchline_label.config(text="")
        self.punch_button.config(state="normal")
        self.next_button.config(state="normal")

    def showPunchline(self):
        """Reveal the punchline beneath the setup."""
        if self.current:
            self.punchline_label.config(text=self.current[1])
            self.punch_button.config(state="disabled")


def main():
    root = tk.Tk()
    root.withdraw()  # hide the window while locating the file

    path = findJokeFile()
    if not path:
        root.destroy()
        return

    try:
        jokes = loadJokes(path)
    except OSError as error:
        messagebox.showerror("Error", f"Could not read the file:\n{error}")
        root.destroy()
        return

    if not jokes:
        messagebox.showerror("Error", "No jokes were found in the file.")
        root.destroy()
        return

    root.deiconify()
    JokeAssistant(root, jokes)
    root.mainloop()


if __name__ == "__main__":
    main()