import json
import random
import tkinter as tk
from tkinter import messagebox

SCORES_FILE = "quiz_scores.json"
QUESTIONS_PER_GAME = 5


class Question:
    def __init__(self, text, choices, answer_index):
        self.text = text
        self.choices = choices
        self.answer_index = answer_index

    def is_correct(self, index):
        return index == self.answer_index


QUESTIONS = [
    Question("Which keyword is used to define a function?", ["func", "def", "define", "function"], 1),
    Question("What does len([4, 8, 15]) return?", ["2", "3", "4", "15"], 1),
    Question("Which of these is immutable?", ["list", "dictionary", "tuple", "set"], 2),
    Question("What is 2 ** 3?", ["6", "8", "9", "23"], 1),
    Question("Which symbol starts a comment in Python?", ["//", "#", "--", "/*"], 1),
    Question("What does 'abc'.upper() return?", ["'ABC'", "'Abc'", "'abc'", "an error"], 0),
    Question("Which method adds an item to the END of a list?", ["add", "push", "append", "insert"], 2),
    Question("What is the type of 3.0?", ["int", "float", "str", "decimal"], 1),
    Question("What does 7 // 2 give?", ["3.5", "4", "3", "1"], 2),
    Question("Which keyword creates a class?", ["object", "class", "struct", "new"], 1),
]


class QuizApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Quiz Master")
        self.geometry("520x470")

        self.player = ""
        self.questions = []            # the questions chosen for this game
        self.index = 0                 # which question we are on
        self.score = 0
        self.answered = False

        self.start_screen = self.build_start_screen()
        self.quiz_screen = self.build_quiz_screen()
        self.result_screen = self.build_result_screen()
        self.show_screen(self.start_screen)

    # ---------- screens ----------
    def show_screen(self, screen):
        for frame in (self.start_screen, self.quiz_screen, self.result_screen):
            frame.pack_forget()
        screen.pack(fill="both", expand=True)
        if screen is self.start_screen:
            self.update_best_label()

    def build_start_screen(self):
        frame = tk.Frame(self)
        tk.Label(frame, text="Quiz Master", font=("Arial", 28, "bold")).pack(pady=(40, 5))
        tk.Label(frame, text="Python edition", font=("Arial", 14)).pack()
        tk.Label(frame, text="Your name:").pack(pady=(30, 5))
        self.name_entry = tk.Entry(frame, font=("Arial", 14))
        self.name_entry.pack()
        tk.Button(frame, text="Start quiz", font=("Arial", 14),
                  command=self.start_game).pack(pady=20)
        self.best_label = tk.Label(frame, text="", font=("Arial", 11))
        self.best_label.pack()
        self.name_entry.bind("<Return>", lambda event: self.start_game())
        return frame

    def build_quiz_screen(self):
        frame = tk.Frame(self)
        self.progress_label = tk.Label(frame, text="", font=("Arial", 11))
        self.progress_label.pack(anchor="w", padx=20, pady=(15, 0))
        self.question_label = tk.Label(frame, text="", font=("Arial", 16), wraplength=460)
        self.question_label.pack(padx=20, pady=15)

        self.choice_buttons = []
        for i in range(4):
            button = tk.Button(frame, text="", font=("Arial", 13), width=32,
                               command=lambda i=i: self.answer(i))
            button.pack(pady=4)
            self.choice_buttons.append(button)
        self.default_bg = self.choice_buttons[0].cget("bg")

        self.feedback_label = tk.Label(frame, text="", font=("Arial", 13, "bold"))
        self.feedback_label.pack(pady=10)
        self.next_button = tk.Button(frame, text="Next question", font=("Arial", 13),
                                     state="disabled", command=self.next_question)
        self.next_button.pack()
        return frame

    def build_result_screen(self):
        frame = tk.Frame(self)
        self.result_label = tk.Label(frame, text="", font=("Arial", 20, "bold"))
        self.result_label.pack(pady=(40, 5))
        self.message_label = tk.Label(frame, text="", font=("Arial", 14))
        self.message_label.pack()
        tk.Label(frame, text="Top scores", font=("Arial", 13, "bold")).pack(pady=(25, 5))
        self.board_label = tk.Label(frame, text="", font=("Arial", 12), justify="left")
        self.board_label.pack()
        buttons = tk.Frame(frame)
        buttons.pack(pady=25)
        tk.Button(buttons, text="Play again", command=self.start_game).pack(side="left", padx=5)
        tk.Button(buttons, text="Main menu",
                  command=lambda: self.show_screen(self.start_screen)).pack(side="left", padx=5)
        return frame

    # ---------- the game ----------
    def start_game(self):
        name = self.name_entry.get().strip()
        if name == "":
            messagebox.showerror("Oops", "Please type your name first.")
            return
        if len(name) > 15:
            messagebox.showerror("Oops", "Please use 15 letters or fewer.")
            return
        self.player = name
        self.questions = random.sample(QUESTIONS, QUESTIONS_PER_GAME)
        self.index = 0
        self.score = 0
        self.show_question()
        self.show_screen(self.quiz_screen)

    def show_question(self):
        question = self.questions[self.index]
        self.answered = False
        self.update_progress()
        self.question_label.config(text=question.text)
        for button, choice in zip(self.choice_buttons, question.choices):
            button.config(text=choice, bg=self.default_bg, state="normal")
        self.feedback_label.config(text="")
        last = self.index == len(self.questions) - 1
        self.next_button.config(text="See results" if last else "Next question", state="disabled")

    def update_progress(self):
        self.progress_label.config(
            text=f"Question {self.index + 1} of {len(self.questions)}     Score: {self.score}")

    def answer(self, i):
        if self.answered:
            return
        self.answered = True
        question = self.questions[self.index]
        if question.is_correct(i):
            self.score += 1
            self.choice_buttons[i].config(bg="lightgreen")
            self.feedback_label.config(text="Correct!", fg="green")
        else:
            self.choice_buttons[i].config(bg="salmon")
            self.choice_buttons[question.answer_index].config(bg="lightgreen")
            self.feedback_label.config(text="Not quite.", fg="red")
        for button in self.choice_buttons:
            button.config(state="disabled")
        self.next_button.config(state="normal")
        self.update_progress()

    def next_question(self):
        self.index += 1
        if self.index < len(self.questions):
            self.show_question()
        else:
            self.finish_game()

    def finish_game(self):
        scores = self.load_scores()
        scores.append({"name": self.player, "score": self.score})
        scores.sort(key=lambda entry: entry["score"], reverse=True)
        scores = scores[:5]
        self.save_scores(scores)

        total = len(self.questions)
        self.result_label.config(text=f"{self.player}, you scored {self.score} out of {total}")
        self.message_label.config(text=self.message_for(self.score, total))
        lines = [f"{place}.  {entry['name']} - {entry['score']}"
                 for place, entry in enumerate(scores, start=1)]
        self.board_label.config(text="\n".join(lines))
        self.show_screen(self.result_screen)

    @staticmethod
    def message_for(score, total):
        if score == total:
            return "Perfect score!"
        if score >= total * 0.6:
            return "Well done!"
        return "Keep practising!"

    # ---------- saving and loading ----------
    def load_scores(self):
        try:
            with open(SCORES_FILE, encoding="utf-8") as file:
                return json.load(file)
        except FileNotFoundError:
            return []
        except json.JSONDecodeError:
            return []

    def save_scores(self, scores):
        with open(SCORES_FILE, "w", encoding="utf-8") as file:
            json.dump(scores, file, indent=4)

    def update_best_label(self):
        scores = self.load_scores()
        if scores:
            best = scores[0]
            self.best_label.config(text=f"Best score: {best['name']} ({best['score']})")
        else:
            self.best_label.config(text="No scores yet. Be the first!")


if __name__ == "__main__":
    app = QuizApp()
    app.mainloop()
