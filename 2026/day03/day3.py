"""AoC 2026 - Day 2."""

# import math
# import re
# import copy
# import json
import numpy as np
import cmcaoc as cmc

# import functools  # for memoization


def loadInput(input_file):
    """Return input data."""
    data = []
    with open(input_file, "r") as fh:
        for line in fh:
            line = line.strip("\n")

            if line == "":
                continue

            data.append(list(line))
    surf = np.array(data)
    surf[surf == "#"] = 1
    surf[surf == "."] = 0
    surf = np.array(surf, dtype=np.int8)

    cmc.matPrint(surf)
    return surf


def tests(data):
    """Run some tests."""
    assert solve(data) == 1
    assert solve(data, False) == 5
    print("All tests passed!")


def part1(data):
    """Solves and prints part1 answer."""
    print("#### Part 1 ####")

    answer = solve(data)
    print("Part 1 answer is:", answer)


def part2(data):
    """Solves and prints part2 answer."""
    print("#### Part 2 ####")

    answer = solve(data, False)
    print("Part 2 answer is:", answer)


def solve(data, grid=True):
    """Find number of grid aligned squares."""
    h, w = data.shape

    count = 0
    # look south and east for corners
    for ty in range(h - 1):
        for tx in range(w - 1):

            # look for other corners if this one is a '1'
            if data[ty, tx] == 1:

                # look for all possible 'bottom' corners
                for by in range(ty + 1, h):
                    for bx in range(tx + 1, w):

                        # check if it's a square
                        if ty - by == tx - bx:

                            # check the other corners
                            if (
                                data[ty, bx] == 1
                                and data[by, tx] == 1
                                and data[by, bx] == 1
                            ):
                                count += 1

    # can be rotated, count those as well
    if not grid:
        for ty in range(h - 1):
            for tx in range(w - 1):

                # look for other corners if this one is a '1'
                if data[ty, tx] == 1:

                    # minimum size for rotated is 2
                    #  .#.
                    #  #.#
                    #  .#.
                    # maximum is the minimum width/height - 1 (for rotated - not rectilinear)

                    # look for all possible rotated squares
                    for size in range(2, min(h, w)):

                        # print("Size", size, "from # at", ty, tx)

                        for dy in range(1, size):
                            dx = size - dy

                            if (
                                ty + dy >= h
                                or tx + dx >= w
                                or ty + dy + dx >= h
                                or tx - dy < 0
                            ):
                                continue

                            # see if the coners are '#'/1
                            if (
                                data[ty + dy, tx + dx] == 1
                                and data[ty + dy + dx, tx + dx - dy] == 1
                                and data[ty + dx, tx - dy] == 1
                            ):
                                count += 1

    return count


if __name__ == "__main__":
    data = loadInput("input0")
    tests(data)

    data = loadInput("input")
    part1(data)
    part2(data)
