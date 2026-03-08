from enum import Enum

import colorama
from colorama import Style

colorama.init(autoreset=True)


def hex_bg(hex_color: str) -> str:
    hex_color = hex_color.lstrip("#")
    r, g, b = int(hex_color[0:2], 16), int(hex_color[2:4], 16), int(hex_color[4:6], 16)
    return f"\033[48;2;{r};{g};{b}m\033[30m"


class Color(Enum):
    RED = 1
    DARK_GREEN = 2
    DARK_BLUE = 3
    LIGHT_BLUE = 4,
    PURPLE = 5,
    PINK = 6,
    OLIVE = 7,
    GREY = 8,
    ORANGE = 9,
    BROWN = 10,
    YELLOW = 11,
    LIGHT_GREEN = 12,

    def __str__(self):
        style = _COLOR_MAP.get(self, "")
        return f"{style} {self.name} {Style.RESET_ALL}"


_COLOR_MAP: dict = {
    Color.RED:         hex_bg("#C0392B"),
    Color.DARK_GREEN:  hex_bg("#1E8449"),
    Color.DARK_BLUE:   hex_bg("#1A5276"),
    Color.LIGHT_BLUE:  hex_bg("#5DADE2"),
    Color.PURPLE:      hex_bg("#7D3C98"),
    Color.PINK:        hex_bg("#F1948A"),
    Color.OLIVE:       hex_bg("#808000"),
    Color.GREY:        hex_bg("#808B96"),
    Color.ORANGE:      hex_bg("#E67E22"),
    Color.BROWN:       hex_bg("#784212"),
    Color.YELLOW:      hex_bg("#F4D03F"),
    Color.LIGHT_GREEN: hex_bg("#58D68D"),
}


class Bottle:
    MAX_COLORS = 4

    def __init__(self, colors: list[Color]):
        self.colors: list[Color] = colors if colors is not None else []

    def __str__(self):
        if self.is_empty():
            return f"{Style.DIM}[ EMPTY ]{Style.RESET_ALL}"

        slots = [str(c) for c in self.colors]

        while len(slots) < Bottle.MAX_COLORS:
            slots.append(f"{Style.DIM}  -----  {Style.RESET_ALL}")

        return " | ".join(slots)

    def is_empty(self) -> bool:
        return len(self.colors) == 0

    def is_full(self) -> bool:
        return len(self.colors) == Bottle.MAX_COLORS

    def get_color_count(self) -> int:
        return len(self.colors)

    def is_single_color(self) -> bool:
        if self.is_empty():
            return False

        first_color = self.colors[0]

        for color in self.colors:
            if color != first_color:
                return False

        return True

    def can_append_color(self, color: Color, amount: int, allow_different_colors: bool) -> bool:
        if len(self.colors) == 0:
            return True

        if len(self.colors) + amount > Bottle.MAX_COLORS:
            return False

        return allow_different_colors or color == self.colors[-1]

    def get_top_color(self) -> (Color, int):
        if self.is_empty():
            raise Exception("Bottle is empty")

        top_color = self.colors[-1]
        amount = 1

        for i in range(len(self.colors) - 2, -1, -1):
            if self.colors[i] == top_color:
                amount += 1
            else:
                break

        return top_color, amount

    def append_color(self, color: Color, amount: int, allow_different_color: bool = False):
        if not self.can_append_color(color, amount, allow_different_color):
            raise Exception("Cannot append color")

        self.colors.extend([color] * amount)

    def pop_top_color(self, amount: int) -> Color:
        if self.is_empty():
            raise Exception("Bottle is empty")

        if amount > len(self.colors):
            raise Exception("Not enough colors to pop")

        top_color = self.colors[-1]

        for i in range(len(self.colors) - 1, len(self.colors) - amount - 1, -1):
            if self.colors[i] != top_color:
                raise Exception("Not enough colors to pop")

        del self.colors[-amount:]


class Move:
    def __init__(self, from_bottle: int, to_bottle: int, color: Color, amount: int):
        self.from_bottle: int = from_bottle
        self.to_bottle: int = to_bottle
        self.color: Color = color
        self.amount: int = amount

    def __str__(self):
        return (
            f"Move {self.amount}x {self.color}"
            f" from bottle {self.from_bottle + 1} to bottle {self.to_bottle + 1}{Style.RESET_ALL}"
        )


class BottlesState:
    def __init__(self, bottles: list[Bottle]):
        self.bottles: list[Bottle] = bottles

    def __str__(self):
        lines = []

        for i, bottle in enumerate(self.bottles):
            label = f"{Style.DIM}Bottle {i + 1:>2}:{Style.RESET_ALL}"
            lines.append(f"{label}  {bottle}")

        return "\n".join(lines)

    def get_hash(self) -> str:
        return "|".join(",".join(color.name for color in bottle.colors) for bottle in self.bottles)

    def is_empty(self) -> bool:
        return len(self.bottles) == 0 or all(bottle.is_empty() for bottle in self.bottles)

    def is_solved(self) -> bool:
        for bottle in self.bottles:
            if bottle.is_empty():
                continue

            if bottle.is_full() and bottle.is_single_color():
                continue

            return False

        return True

    def get_moves(self):
        for from_index, from_bottle in enumerate(self.bottles):
            if from_bottle.is_empty():
                continue

            color_count = from_bottle.get_color_count()
            top_color, amount = from_bottle.get_top_color()

            if amount == Bottle.MAX_COLORS:
                continue

            for to_index, to_bottle in enumerate(self.bottles):
                if from_index == to_index:
                    continue

                if amount == color_count and to_bottle.is_empty():
                    continue

                if to_bottle.can_append_color(top_color, amount, allow_different_colors=False):
                    yield Move(from_index, to_index, top_color, amount)

    def apply_move(self, move: Move):

        from_bottle = self.bottles[move.from_bottle]
        to_bottle = self.bottles[move.to_bottle]

        from_bottle.pop_top_color(move.amount)
        to_bottle.append_color(move.color, move.amount, allow_different_color=False)

    def undo_move(self, move: Move):

        from_bottle = self.bottles[move.from_bottle]
        to_bottle = self.bottles[move.to_bottle]

        to_bottle.pop_top_color(move.amount)
        from_bottle.append_color(move.color, move.amount, allow_different_color=True)
