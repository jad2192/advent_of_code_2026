from aoc2026 import load_input


class FancyButton:
    def __init__(self, data: str):
        self.data = data

    def press(self, input: int) -> int:
        return input


class AppendDigit(FancyButton):
    def press(self, input: int) -> int:
        return int(str(input) + self.data)


class MultiplyInput(FancyButton):
    def press(self, input: int) -> int:
        factor = int(self.data[1:])  # data will be something like "*12"
        return input * factor


class DivideInput(FancyButton):
    def press(self, input: int) -> int:
        divisor = int(self.data[1:])  # data will be something like "/12"
        return input // divisor


class DigitSwap(FancyButton):
    def press(self, input: int) -> int:
        find, rep = tuple(self.data.split("->"))
        return int(str(input).replace(find, rep))


class OctalDigits(FancyButton):
    @staticmethod
    def press(input: int) -> int:
        return int(oct(input)[2:])  # oct(DIGIT) -> "0oDIGIT"


class BackSpace(FancyButton):
    @staticmethod
    def press(input: int) -> int:
        delete = str(input)[:-1]
        return int(delete) if delete else 0


def fancy_factory(input_string: str) -> list[FancyButton]:
    buttons: list[FancyButton] = []
    for button_string in input_string.split(" "):
        button_data = button_string[1:-1]  # drop the []
        match button_data[0]:
            case "o":  # Octal
                buttons.append(OctalDigits(button_data))
            case "b":  # bksp
                buttons.append(BackSpace(button_data))
            case "*":
                buttons.append(MultiplyInput(button_data))
            case "/":
                buttons.append(DivideInput(button_data))
            case _:
                buttons.append(DigitSwap(button_data) if "->" in button_data else AppendDigit(button_data))
    return buttons


def get_sum_obtainable(buttons: list[FancyButton], n_presses: int) -> int:
    obtainable = {b.press(0) for b in buttons}
    for _ in range(1, n_presses):
        new_vals = {b.press(d) for b in buttons for d in obtainable}
        obtainable.update(new_vals)
    return sum(obtainable)


def get_sum_obtainable_arb(buttons: list[FancyButton]) -> int:
    obtainable = {b.press(0) for b in buttons if len(str(b.press(0))) < 5}
    old_len = 0
    while old_len != len(obtainable):
        old_len = len(obtainable)
        new_vals = {b.press(d) for b in buttons for d in obtainable if len(str(b.press(d))) < 5}
        obtainable.update(new_vals)
    return sum(obtainable)


# Solution
test_buttons = fancy_factory(load_input(5, "test"))
assert get_sum_obtainable(test_buttons, 3) == 4268
assert get_sum_obtainable_arb(test_buttons) == 35332647

fancy_buttons = fancy_factory(load_input(5, "main"))
print(f"Part 1: {get_sum_obtainable(fancy_buttons, 3)}")
print(f"Part 12: {get_sum_obtainable_arb(fancy_buttons)}")
