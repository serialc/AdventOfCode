"""AoC 2026 - Day 1."""

import math

# import re
# import copy
# import json
# import numpy as np
# import cmcaoc as cmc
# import functools  # for memoization


def getFreq(data, get_high=True):
    """Returns the 3 ids with highest/lowest frequency in list."""

    # get the frequency
    idfreq = {}
    for d in data:
        if d in idfreq:
            idfreq[d] += 1
        else:
            idfreq[d] = 1

    # extract 3 ids of highest/lowest frequency
    top_three_ids = []
    for _ in range(3):
        mf = None
        mid = None
        for i, f in idfreq.items():
            if get_high:
                if mf is None or f > mf:
                    mf = f
                    mid = i
            else:
                if mf is None or f < mf:
                    mf = f
                    mid = i

        # remove max/min item
        idfreq.pop(mid)
        # save id
        top_three_ids.append(mid)
    return top_three_ids


def loadInput(input_file):
    """Return input data."""
    data = []
    with open(input_file, "r") as fh:
        for line in fh:
            line = line.strip("\n")

            if line == "":
                continue

            data.append(int(line))
    return data


def tests(data):
    """Run some tests."""

    assert math.prod(getFreq(data)) == 186276

    print("All tests passed!")


def part1(data):
    """Solves and prints part1 answer."""
    print("#### Part 1 ####")

    answer = math.prod(getFreq(data))
    print("Part 1 answer is:", answer)


def part2(data):
    """Solves and prints part2 answer."""
    print("#### Part 2 ####")

    answer = math.prod(getFreq(data, False))
    print("Part 2 answer is:", answer)


if __name__ == "__main__":
    data = loadInput("input0")
    tests(data)

    data = loadInput("input")
    part1(data)
    part2(data)
