#!/usr/bin/env python
import readline
from argparse import ArgumentParser

from ansi_colors import *


HELP = """
I understand simple one-word commands.
Type "look" (or "l") and I'll describe where you currently are.
Type "where" (or "wh") and I'll tell you where you can move.
Type "forward" (or "f") to keep going in the same direction.
Type "back" (or "b") to turn around and go back the way you came.
Type "inventory" (or "i") to list things you have picked up.
Type "abbrev" to see a list of all abbreviations I understand.
Type "quit" to stop playing.
""".strip()

ABBREVIATIONS = {
    'l': 'look',
    'wh': 'where',
    'f': 'forward',
    'b': 'back',
    'u': 'up',
    'd': 'down',
    'i': 'inventory',
}

COMPASS_ABBREVIATIONS = {
    'n': 'north',
    's': 'south',
    'e': 'east',
    'w': 'west',
    'ne': 'northeast',
    'nw': 'northwest',
    'se': 'southeast',
    'sw': 'southwest',
}

ABBREVIATIONS.update(COMPASS_ABBREVIATIONS)

COMPASS_DIRECTIONS = {COMPASS_ABBREVIATIONS[abbr]
    for abbr in ('n', 's', 'e', 'w', 'ne', 'nw', 'se', 'sw')}

DONT_HIGHLIGHT = {'out', 'in', 'up', 'down'}


class EndAdvent(Exception):
    """Raise this to quit the adventure"""


class Action:

    def highlight(self, cmd):
        return LIGHT_RED + cmd + END


class Location:
    def __init__(self, name, title, description=None, connections=None, *, is_thought=False):
        self.name = name
        self.title = title
        self.description = description
        self.connections = {}
        if connections:
            for key, value in connections.items():
                if value is None:
                    value = name
                if isinstance(key, tuple):
                    for key in key:
                        self.connections[key] = value
                else:
                    self.connections[key] = value

        self.items = {}
        self.seen = False
        self.is_thought = is_thought

    def __hash__(self):
        return hash(self.name)

    def __repr__(self):
        return f'{self.__class__.__name__}({self.name!r}, {self.title!r})'

    def highlight(self, cmd):
        return (LIGHT_CYAN if self.is_thought else LIGHT_BLUE) + cmd + END

    def connections_reversed(self):
        d = {}
        for cmd, name in self.connections.items():
            if name not in d:
                d[name] = []
            d[name].append(cmd)
        return d

    def items_reversed(self):
        d = {}
        for cmd, item in self.items.items():
            if item not in d:
                d[item] = []
            d[item].append(cmd)
        return d

    def find_connection_cmd(self, find_name):
        for cmd, name in self.connections.items():
            if name == find_name:
                return cmd
        return None


class Item:
    def __init__(self, name, title, description=None, invent_cmd=None):
        self.name = name
        self.title = title
        self.description = description
        self.invent_cmd = invent_cmd or name

    def __hash__(self):
        return hash(self.name)

    def __repr__(self):
        return f'{self.__class__.__name__}({self.name!r}, {self.title!r})'

    def highlight(self, cmd):
        return YELLOW + cmd + END


class Advent:
    """An adventure game!"""

    def __init__(self):
        self.location = None
        self.back_location = None
        self.forward_cmd = None
        self.locations = {}
        self.items = {}
        self.inventory = {}
        self.integer_commands = False

    def add_location(self, name, *args, items=None, **kwargs):
        if name in self.locations:
            raise KeyError(name)
        location = Location(name, *args, **kwargs)

        if items:
            def add_item(cmd, name):
                item = self.items[name]
                location.items[cmd] = item
            if isinstance(items, list):
                items = {name: name for name in items}
            for key, item_name in items.items():
                if isinstance(key, tuple):
                    for cmd in key:
                        add_item(cmd, item_name)
                else:
                    add_item(key, item_name)
        self.locations[name] = location
        return location

    def add_item(self, name, *args, **kwargs):
        if name in self.items:
            raise KeyError(name)
        item = Item(name, *args, **kwargs)
        self.items[name] = item
        return item

    def print_with_highlights(self, text):
        for cmd, name in self.location.connections.items():
            if cmd not in DONT_HIGHLIGHT:
                location = self.locations[name]
                text = text.replace(cmd, location.highlight(cmd))
        for cmd, item in self.location.items.items():
            if cmd not in DONT_HIGHLIGHT:
                text = text.replace(cmd, item.highlight(cmd))
        print(text)

    def describe(self, *, full=False):
        location = self.location
        if location.description and (full or not location.seen):
            self.print_with_highlights(location.description)
            print()

        self.print_with_highlights(location.title + '.')

        can_go = []
        forward_location_name = self.forward_cmd and self.location.connections.get(self.forward_cmd)
        if forward_location_name and forward_location_name != self.location.name:
            forward_location = self.locations[forward_location_name]
            can_go.append(f"{forward_location.highlight('forward')} to {forward_location.highlight(self.forward_cmd)}")
        back_cmd = self.back_location and self.location.find_connection_cmd(self.back_location.name)
        if back_cmd and back_cmd != self.location.name:
            can_go.append(f"{self.back_location.highlight('back')} to {self.back_location.highlight(back_cmd)}")
        if can_go:
            print(f"You can go {', or '.join(can_go)}.")

        if full:
            self.where()

        if self.location.items:
            print("You see some things here:")
            for item, cmds in self.location.items_reversed().items():
                print(f"  {', '.join(item.highlight(cmd) for cmd in cmds)}: {item.title}")

    def where(self):
        print("Here are all the places you can go from here:")
        for i, (name, cmds) in enumerate(self.location.connections_reversed().items()):
            if name == self.location.name:
                continue
            location = self.locations[name]
            text = ', '.join(location.highlight(cmd) for cmd in cmds)
            text = f"{text}: {location.title}"
            if self.integer_commands:
                text = f"{location.highlight(str(i + 1))}: {text}"
            print("  " + text)

    def go(self, cmd):
        if cmd not in self.location.connections:
            print("I'm not sure where that is!")
            return None
        name = self.location.connections[cmd]
        location = self.locations[name]
        if location == self.location:
            print("You're already there!")
            return None
        self.forward_cmd = cmd
        self.back_location = self.location
        self.location = location
        return location

    def validate(self):
        issues = []
        for location in self.locations.values():
            for cmd, name in location.connections.items():
                if name not in self.locations:
                    issues.append(f"Location {location.name!r} has connection {cmd!r} to nonexistant location {name!r}")
        if issues:
            raise Exception("Failed validation:\n" + '\n'.join(issues))

    def run(self):
        self.validate()
        print("You are beginning an adventure...")
        try:
            while True:
                self.step()
        except EndAdvent:
            print("Good bye!")

    def step(self):
        print()
        self.describe()
        self.location.seen = True
        while True:
            cmd = self.get_cmd()
            if len(cmd) == 1:
                cmd = cmd[0]
                if self.integer_commands and cmd.isdigit():
                    i = int(cmd) - 1
                    if i >= 0 and i < len(self.location.connections):
                        cmd = list(self.location.connections)[i]
                if cmd == 'help':
                    self.print_help()
                    continue
                elif cmd == 'abbrev':
                    self.print_abbreviations()
                    continue
                elif cmd == 'quit':
                    raise EndAdvent()
                elif cmd == 'look':
                    self.describe(full=True)
                    continue
                elif cmd == 'where':
                    self.where()
                    continue
                elif cmd == 'wait':
                    print("You wait around for a bit.")
                elif cmd == 'inventory':
                    self.print_inventory()
                    continue
                elif cmd == 'forward':
                    if not self.forward_cmd:
                        print("I'm not sure which way is forward from here...")
                        continue
                    elif self.forward_cmd not in self.location.connections:
                        print("You can't go any further in that direction.")
                        continue
                    else:
                        forward_location = self.locations[self.location.connections[self.forward_cmd]]
                        print(f"(to {forward_location.highlight(self.forward_cmd)}...)")
                        if not self.go(self.forward_cmd):
                            continue
                elif cmd == 'back':
                    if not self.back_location:
                        print("You didn't come from anywhere yet!")
                        continue
                    else:
                        back_cmd = self.location.find_connection_cmd(self.back_location.name)
                        if not back_cmd:
                            print("I don't know how to get back from here!")
                            continue
                        else:
                            print(f"(to {self.back_location.highlight(back_cmd)}...)")
                            if not self.go(back_cmd):
                                continue
                elif cmd in self.location.items:
                    item = self.location.items[cmd]
                    self.print_item(item)
                    print("You pick it up!")
                    self.inventory[item.invent_cmd] = item
                    item_cmds = [cmd for cmd, item in self.location.items.items()
                        if item is item]
                    for item_cmd in item_cmds:
                        del self.location.items[item_cmd]
                elif cmd in self.inventory:
                    item = self.inventory[cmd]
                    self.print_item(item)
                    continue
                elif cmd in self.location.connections:
                    if not self.go(cmd):
                        continue
                elif cmd in COMPASS_DIRECTIONS:
                    print(f"I don't know which way is {cmd} without a compass!")
                    continue
                elif cmd in ('up', 'down'):
                    print("I don't know up from down here...")
                    continue
                elif cmd in ('left', 'right'):
                    print("I don't know left from right here...")
                    continue
                else:
                    print("I don't understand that.")
                    print("What would you like to do? Type \"help\" if you're not sure!")
                    continue
            else:
                print("I don't understand that.")
                print("What would you like to do? Type \"help\" if you're not sure!")
                continue
            break

    def print_help(self):
        print(HELP)

    def print_abbreviations(self):
        print("I know the following abbreviations:")
        for short, long in ABBREVIATIONS.items():
            print(f"\"{short}\": short for \"{long}\"")

    def print_inventory(self):
        if self.inventory:
            print("What has you got in your pocketses?..")
            for cmd, item in self.inventory.items():
                print(f"  {item.highlight(cmd)}: {item.title}")
        else:
            print("You don't have anything at the moment!")

    def print_item(self, item):
        print(item.title + '.')
        if item.description:
            print(item.description)
        else:
            print("I don't know anything else about it...")

    def get_cmd(self):
        while True:
            text = input("> ")
            if '"' in text:
                print("You don't need to include quotation marks (\") when you give me commands!")
            else:
                break
        return [ABBREVIATIONS.get(word, word) for word in text.lower().split()]


class ExampleAdvent(Advent):

    def __init__(self):
        super().__init__()

        self.add_item('key', "A shiny key")
        self.add_item('trout', "A beautiful trout", "It looks like a decent size! Maybe we can keep it...")

        self.add_location('field-boulder', "Middle of field, near boulder",
            "You are in the middle of a big field. At one end of the field is a stream; at the other end is a forest. A boulder is nearby.",
            {'field': None, 'stream': 'field-stream', 'forest': 'field-forest', 'boulder': 'boulder'})
        self.add_location('boulder', "Beside a boulder in a field",
            "You are standing next to a giant boulder, in the middle of a big field. You see something shining near the ground... if you crouched down, maybe you could see it!",
            {'boulder': None, ('field', 'out'): 'field-boulder', ('crouch', 'down'): 'boulder-crouch'})
        self.add_location('boulder-crouch', "Crouching beside a boulder",
            "You have crouched down in the shadow of a giant boulder.",
            {('crouch', 'down'): None, ('stand', 'up'): 'boulder'},
            items=['key'])

        self.add_location('field-stream', "In field, near stream",
            "You are walking through a field, enjoying the sunshine. There is a stream nearby. Further out in the field, there is a boulder.",
            {('boulder', 'out'): 'field-boulder', ('stream', 'in'): 'stream-field'})
        self.add_location('stream-field', "Standing next to a stream, beside a field",
            "You are standing next to a stream. The water is rushing by. A grassy field leads away from the stream.",
            {('stream', 'in'): 'stream', ('field', 'out'): 'field-stream'})
        self.add_location('stream', "Wading in a stream",
            "You are up to your knees in water!.. it's a bit chilly. Some fish are swimming here. Perhaps you could grab one?",
            {('stream', 'in'): None, ('field', 'out'): 'stream-field', ('fish', 'think'): 'think-fish'},
            items={('grab', 'trout'): 'trout'})
        self.add_location('think-fish', "Thinking about fish", "I wonder what it's like to be a fish. You think about it for a while. Maybe it's time to come back to reality?",
            {'think': None, ('stream', 'reality'): 'stream'},
            is_thought=True)

        self.add_location('field-forest', "In field, near forest",
            "You are walking through a field, in the shadow of a forest of tall trees. Further out in the field, there is a boulder.",
            {('boulder', 'out'): 'field-boulder', ('forest', 'in'): 'just-within-forest'})
        self.add_location('just-within-forest', "Standing just inside a forest, next to a field",
            "You are standing just inside a forest, outside of which is a big field. You can just barely see a big boulder in the middle of the field.",
            {'forest': None, ('field', 'out'): 'field-forest'})

        self.location = self.locations['field-boulder']


ADVENTURES = {
    'example': ExampleAdvent,
}

DEFAULT_ADVENTURE = 'example'


def parse_args():
    parser = ArgumentParser()
    parser.add_argument('-a', '--adventure', choices=ADVENTURES, default=DEFAULT_ADVENTURE,
        help=f"Which adventure to play. Default: {DEFAULT_ADVENTURE!r}")
    return parser.parse_args()


if __name__ == '__main__':
    args = parse_args()
    readline.parse_and_bind('')
    advent_class = ADVENTURES[args.adventure]
    advent = advent_class()
    advent.run()
