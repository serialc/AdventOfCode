"""AoC 2026 - Day 5."""

# import math
# import re
# import copy
# import json
import functools  # for memoization

# import numpy as np
# import cmcaoc as cmc


def loadInput(input_file):
    """Return input data."""
    with open(input_file, "r") as fh:
        for line in fh:
            line = line.strip("\n")

            if line == "":
                continue

    buttons = line[1:-1].split("] [")
    # print(buttons)
    return buttons


def tests():
    """Run some tests."""
    data = loadInput("input0")
    assert solve(data) == 4268
    assert solve2(data) == 35332647
    print("All tests passed!")


# @functools.cache
def processButton(disp, b):
    """Retrieve new value of button press."""
    # print("display", disp, "button", b, end=" ")

    # just a value
    if len(b) == 1:
        if disp == 0:
            ndisp = int(b)
        else:
            ndisp = int(str(disp) + b)

    # mult
    if b[0] == "*":
        ndisp = disp * int(b[1])

    # div
    if b[0] == "/":
        # rounding!
        ndisp = int(disp / int(b[1]))

    # oct
    if b == "oct":
        ndisp = int(str(oct(disp))[2:])

    # replace x->y
    if "->" in b:
        ndisp = list(str(disp))
        for i in range(len(ndisp)):
            if ndisp[i] == b[0]:
                ndisp[i] = b[3]
        ndisp = int("".join(ndisp))

    # backspace
    if b == "bksp":
        if disp < 10:
            ndisp = 0
        else:
            ndisp = int(str(disp)[:-1])

    # print("display", disp, "button", b, end=" ")
    # print("new value", ndisp)
    if len(str(ndisp)) > 4:
        return False
    return ndisp


@functools.cache
def pushButton(disp, b, bp_left=None):
    """Branch out possible button pushes and return list."""
    # print("Button pressed", b)
    # perform the button press
    ndisp = processButton(disp, b)

    # some button presses exceed the 4 digit display - return the last valid number
    if ndisp is False:
        return False

    # if the number did not change, prevent recursion
    if ndisp == disp:
        return False

    # decrement the number of button presses
    if type(bp_left) is int:
        bp_left -= 1

    # that was the last button press, return the number
    if bp_left == 0:
        return [ndisp]

    # save the newly displayed result
    uresults = [ndisp]
    # try all possible button presses and save unique results in array
    for b in ops:
        results = pushButton(ndisp, b, bp_left)

        if results is False:
            continue

        # only add unique elements
        for r in results:
            if r not in uresults:
                uresults.append(r)

    # print(sum(uresults), uresults)
    return uresults


def solve(data, bp=3):
    """Do the magic."""
    global ops

    ops = data

    uresults = []
    for b in ops:
        results = pushButton(0, b, bp)

        if not results:
            continue

        # only add unique elements
        for r in results:
            if r not in uresults:
                uresults.append(r)

    print(sum(uresults))
    return sum(uresults)


def solve2(ops):
    """Get the sum of the possible values with the keypad."""
    found = [0]
    todo = [0]

    while len(todo) > 0:
        seek = todo.pop()
        # print("Trying", seek)
        for b in ops:
            result = processButton(seek, b)
            if result not in found:
                # print("-Found", result)
                # we can reach this number
                found.append(result)
                # from here what can we reach?
                todo.append(result)

    print("Sum of", len(found), "numbers found", sum(found))
    return sum(found)


def part1(data):
    """Solves and prints part1 answer."""
    print("#### Part 1 ####")
    answer = solve(data)
    print("Part 1 answer is:", answer)


def part2(data):
    """Solves and prints part2 answer."""
    print("#### Part 2 ####")
    answer = solve2(data)
    print("Part 2 answer is:", answer)


if __name__ == "__main__":
    tests()

    data = loadInput("input")
    part1(data)
    part2(data)
