#!/usr/bin/env python
import math
import readline
from random import random, randint, choice, shuffle


# https://gist.github.com/rene-d/9e584a7dd2935d0f461904b9f2950007
BLACK = "\033[0;30m"
RED = "\033[0;31m"
GREEN = "\033[0;32m"
BROWN = "\033[0;33m"
BLUE = "\033[0;34m"
PURPLE = "\033[0;35m"
CYAN = "\033[0;36m"
LIGHT_GRAY = "\033[0;37m"
DARK_GRAY = "\033[1;30m"
LIGHT_RED = "\033[1;31m"
LIGHT_GREEN = "\033[1;32m"
YELLOW = "\033[1;33m"
LIGHT_BLUE = "\033[1;34m"
LIGHT_PURPLE = "\033[1;35m"
LIGHT_CYAN = "\033[1;36m"
LIGHT_WHITE = "\033[1;37m"
BOLD = "\033[1m"
FAINT = "\033[2m"
ITALIC = "\033[3m"
UNDERLINE = "\033[4m"
BLINK = "\033[5m"
NEGATIVE = "\033[7m"
CROSSED = "\033[9m"
RAINBOW = 'rainbow'
END = "\033[0m"
LIGHT_COLORS = (
    LIGHT_GRAY,
    LIGHT_RED,
    LIGHT_GREEN,
    YELLOW,
    LIGHT_BLUE,
    LIGHT_PURPLE,
    LIGHT_CYAN,
)


def colorprint(color, text):
    if color == RAINBOW:
        rainbow_text = ''
        for c in text:
            subcolor = choice(LIGHT_COLORS)
            rainbow_text += subcolor + c + END
        print(rainbow_text)
    else:
        print(color + text + END)


class Scenario:
    easy_chance = 0
    bonus = 0

    def __init__(self, game):
        self.game = game
        self.title = "Untitled"
        self.color = choice(LIGHT_COLORS)
        self.easy = random() < self.easy_chance
        if self.easy:
            self.color = RAINBOW

    def start(self):
        if self.easy:
            print(f"NOW FOR AN EASY ONE!!!")
        else:
            print(f"Now it's time for...")
        colorprint(self.color, self.title)
        if self.bonus:
            print(f"This one's tricky, so there's a bonus of {self.bonus} points!")

    def end(self):
        print()
        print("Hooray, done that scenario!")
        if self.bonus:
            print(f"💥 HAVE A BONUS OF {self.bonus} POINTS, BECAUSE IT WAS TRICKY!!")
            self.game.add_points(self.bonus)

    def run(self):
        pass

    def get_number(self, text):
        while True:
            colorprint(self.color, text)
            text = input("> ")
            try:
                return int(text)
            except Exception:
                print("That's not a number!")


class MathScenarioMixin:

    def run(self):
        for case_i, numbers in enumerate(self.cases):
            correct = self.operator(numbers)
            expression = f' {self.operator_symbol} '.join(str(n) for n in numbers)
            guess = self.get_number(f"Question {case_i + 1} of {len(self.cases)}: What is {expression}?")
            if guess == correct:
                self.game.correct()
            else:
                self.game.mistake(correct)


class AdditionScenario(MathScenarioMixin, Scenario):
    operator = sum
    operator_symbol = '+'

    easy_chance = .1

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.easy:
            n_numbers = 2
            self.min = 1
            self.max = 10
        elif random() < .5:
            if random() < .5:
                n_numbers = 3
                self.min = 1
                self.max = 10
            else:
                n_numbers = 2
                self.min = randint(2, 5)
                self.max = randint(12, 20)
        else:
            n_numbers = 2
            self.min = randint(50, 250)
            self.max = randint(self.min + 100, 900)
            if self.max > 600:
                self.bonus = 3
            elif self.max > 400:
                self.bonus = 2
            else:
                self.bonus = 1
        self.range = self.max - self.min
        self.title = f"Adding numbers between {self.min} and {self.max}!"
        getnum = lambda: randint(self.min, self.max)
        n_cases = randint(4, 8)
        self.cases = [
            tuple(getnum() for j in range(n_numbers))
            for i in range(n_cases)]


class MultiplicationScenario(MathScenarioMixin, Scenario):
    operator = math.prod
    operator_symbol = '*'

    easy_chance = .1

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.easy:
            if random() < .5:
                self.title = f"Multiplying numbers by 0, 1, and 2!"
                getnum = lambda: randint(2, 13)
                n_cases = randint(4, 6)
                self.cases = [(getnum(), choice([0, 1, 2])) for i in range(n_cases)]
            else:
                self.number = 10 ** randint(1, 4)
                self.title = f"Multiplying numbers by {self.number}!"
                n_cases = randint(4, 6)
                self.cases = [(getnum(), self.number) for i in range(n_cases)]
        else:
            self.min = randint(2, 5)
            self.max = randint(8, 13)
            self.range = self.max - self.min
            self.title = f"Multiplying numbers between {self.min} and {self.max}!"
            getnum = lambda: randint(self.min, self.max)
            n_cases = randint(4, max(8, self.range))
            self.cases = [(getnum(), getnum()) for i in range(n_cases)]


class MultiplicationTableScenario(MathScenarioMixin, Scenario):
    operator = math.prod
    operator_symbol = '*'

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.number = randint(2, 13)
        if self.number >= 12:
            self.bonus = 3
        self.title = f"Multiplication table for {self.number}!"
        self.cases = [(self.number, i + 1) for i in range(13)]
        shuffle(self.cases)
        self.cases = self.cases[:6]


SCENARIOS = [value for value in globals().values()
    if type(value) == type and issubclass(value, Scenario)
    and value != Scenario]


class Game:
    def __init__(self):
        self.points = 0
        self.mistakes = 0
        self.scenarios = [choice(SCENARIOS)(self) for i in range(20)]

    def start(self):
        print()
        print("☆  GOOD LUCK TOUMA!")

    def end(self):
        print()
        print("☆ " * 40)
        print("  YOOUU  WIIIIIIIIIIIIIIIIIIIIINNNNN!!!")
        print("☆ " * 40)
        print()
        print(f"You had {self.points} points and {self.mistakes} mistakes.")
        print("See you next time :)")

    def run(self):
        for i, scenario in enumerate(self.scenarios):
            print()
            print("-" * 80)
            print(f"Scenario {i + 1} of {len(self.scenarios)}!")
            scenario.start()
            scenario.run()
            scenario.end()

    def correct(self):
        print("♪ PING POOONG!")
        self.add_points(1)

    def add_points(self, points):
        self.points += points
        print(f"Now you have {self.points} points!")
        if self.points % 5 == 0:
            print("  HOORAY TOUMA! KEEP GOING! :)")

    def mistake(self, correct):
        print("✗ BU BUUUUU")
        self.mistakes += 1
        print(f"The correct answer was: {correct}")
        print(f"You've made {self.mistakes} mistakes so far!")


if __name__ == '__main__':
    readline.parse_and_bind('')
    game = Game()
    game.start()
    game.run()
    game.end()
