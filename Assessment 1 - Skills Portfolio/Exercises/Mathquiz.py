import math
import os
import random
import time
import tkinter as tk
from tkinter import messagebox

TOTAL_QUESTIONS = 10
FIRST_TRY_POINTS = 10
SECOND_TRY_POINTS = 5

BG = "#f4f6fb"
ACCENT = "#3b6fd4"
FONT = "Helvetica"


class MathsQuiz:
    def __init__(self, root):
        self.root = root
        self.root.title("Maths Quiz")
        self.root.geometry("460x360")
        self.root.configure(bg=BG)
        self.root.resizable(False, False)

        self.frame = None
        self.level = 1
        self.score = 0
        self.question_number = 0
        self.attempt = 1
        self.num1 = 0
        self.num2 = 0
        self.operation = "+"
        self.answer = 0

        self.displayMenu()