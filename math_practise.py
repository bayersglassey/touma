#!/usr/bin/env python
import math
import json
import readline
from argparse import ArgumentParser
from random import random, randint, choice, shuffle

from ansi_colors import *


LIGHT_COLORS = (
    LIGHT_GRAY,
    LIGHT_RED,
    LIGHT_GREEN,
    YELLOW,
    LIGHT_BLUE,
    LIGHT_PURPLE,
    LIGHT_CYAN,
)


SAVEFILE = 'save.json'


def colorprint(color, text):
    if color == RAINBOW:
        rainbow_text = ''
        for c in text:
            subcolor = choice(LIGHT_COLORS)
            rainbow_text += subcolor + c + END
        print(rainbow_text)
    else:
        print(color + text + END)


class EndGame(Exception):
    """When the game should end, raise this!"""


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

    def get_number(self, prompt):
        while True:
            colorprint(self.color, prompt)
            text = input("> ")
            if text == 'stats':
                self.game.print_stats()
            elif text == 'save':
                self.game.save()
            elif text in ('quit', 'exit'):
                raise EndGame()
            else:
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
                self.bonus += 3
            elif self.max > 400:
                self.bonus += 2
            else:
                self.bonus += 1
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
            getnum = lambda: randint(2, 13)
            if random() < .5:
                self.title = f"Multiplying numbers by 0, 1, and 2!"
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

    easy_chance = .1

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.easy:
            self.number = choice([2, 10, 11])
        else:
            while True:
                self.number = randint(3, 13)
                if self.number in (10, 11):
                    # These ones are easy!
                    continue
                break
        if self.number >= 12:
            self.bonus += 3
        self.title = f"Multiplication table for {self.number}!"
        self.cases = [(self.number, i + 1) for i in range(13)]
        shuffle(self.cases)
        self.cases = self.cases[:6]


SCENARIOS = [value for value in globals().values()
    if type(value) == type and issubclass(value, Scenario)
    and value != Scenario]


class Game:
    def __init__(self, *, savefile=SAVEFILE):
        self.savefile = savefile
        self.points = 0
        self.mistakes = 0
        self.corrects = 0
        self.scenario = 1
        self.scenarios = [choice(SCENARIOS)(self) for i in range(20)]
        self.autosave = True

    @property
    def answers(self):
        return self.corrects + self.mistakes

    def start(self):
        print()
        print("☆  GOOD LUCK TOUMA!")

    def end(self):
        print()
        print("=" * 80)
        print("Quitting the game!")
        print()
        self.print_stats()
        print("See you next time :)")

    def win(self):
        print()
        print("☆ " * 40)
        print("  YOOUU  WIIIIIIIIIIIIIIIIIIIIINNNNN!!!")
        print("☆ " * 40)
        print()
        self.print_stats()
        print("See you next time :)")

    def run(self):
        while self.scenario < len(self.scenarios):
            try:
                scenario = self.scenarios[self.scenario]
                print()
                print("-" * 80)
                print(f"Scenario {self.scenario} of {len(self.scenarios)}!")
                scenario.start()
                scenario.run()
                scenario.end()
                self.scenario += 1
            except Exception as ex:
                if self.autosave and not isinstance(ex, EndGame):
                    print(f"Caught an exception. Auto-saving!..")
                    self.save()
                raise

    def correct(self):
        print("♪ PING POOONG!")
        self.corrects += 1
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

    def print_stats(self):
        print(f"You have {self.points} points!")
        print(f"You've answered {self.answers} questions so far.")
        if self.answers:
            print(f"You got {self.corrects} correct, and made {self.mistakes} mistakes.")
            percent = int(self.corrects / self.answers * 100)
            print(f"That's {percent}% correct!")

    def save(self):
        data = {
            'scenario': self.scenario,
            'points': self.points,
            'corrects': self.corrects,
            'mistakes': self.mistakes,
        }
        print(f"Saving to {self.savefile}...")
        with open(self.savefile, 'w') as file:
            json.dump(data, file, indent=4)
        print("OK!")

    def load(self):
        print(f"Loading from {self.savefile}...")
        with open(self.savefile, 'r') as file:
            data = json.load(file)
        print("OK!")
        self.scenario = data['scenario']
        self.points = data['points']
        self.corrects = data['corrects']
        self.mistakes = data['mistakes']


def parse_args():
    parser = ArgumentParser()
    parser.add_argument('--savefile', default=SAVEFILE,
        help=f"File to save to and load from. Default: {SAVEFILE}")
    parser.add_argument('--load', default=False, action='store_true',
        help="Load game (see also: --savefile)")
    return parser.parse_args()


if __name__ == '__main__':
    args = parse_args()
    readline.parse_and_bind('')
    game = Game(savefile=args.savefile)
    game.start()
    if args.load:
        game.load()
    try:
        game.run()
    except EndGame:
        game.end()
    else:
        game.win()
