"""AoC 2026 - Day 8."""

import math

# import re
# import copy
# import json
# import cmcaoc as cmc
# import functools  # for memoization
import numpy as np
import sys

# print(sys.getrecursionlimit())
sys.setrecursionlimit(10000)


def loadInput(input_file):
    """Return input data."""
    data = []
    with open(input_file, "r") as fh:
        for line in fh:
            line = line.strip("\n")

            if line == "":
                continue

            val = line.split(": ")[1]
            try:
                data.append(int(val))
            except ValueError:
                data.append(val)
    return data


def solve(seed, start, pwl, step=1, p2=False, limit=None):
    """Return the pass password."""

    print("step", step, seed, "Full length", step + len(seed) - 1)

    # part 2, increase the start by 100000000000000
    if p2 and step == 1:
        print("bumping start")
        start += 100000000000000

    if limit is None:
        # determine the required seed size (growth)
        req_ss = start + pwl - len(seed)
        print("Req. seed size", req_ss)

        # estimate the required seed generation to resolve
        limit = int(np.roots([1, 1, -req_ss])[1] + 0.5)
        print("Found limit of", limit)

    if step == limit:
        print("Need to extract...")
        print(start - step)
        print("Is this it?", seed[start - step : start - step + pwl])

    if (len(seed) + step) > (start + pwl):
        print("String length", len(seed) + step)
        print("Portion needed", step + step)
        pwf = seed[start - step : start - step + pwl]
        print("Found password", pwf, "at step", step)
        return pwf

    extract = seed[:step]
    # append extract reversed
    seed = seed[1:] + extract[::-1]
    # print("new seed", seed)
    return solve(seed, start, pwl, step=step + 1, limit=limit)


def tests():
    """Run some tests."""
    data = loadInput("input0")
    assert solve(*data) == "dceacbed"
    exit()
    assert solve(*data, p2=True) == "edebcaac"
    print("All tests passed!")


def part1(data):
    """Solves and prints part1 answer."""
    print("#### Part 1 ####")
    answer = solve(*data)
    print("Part 1 answer is:", answer)


def part2(data):
    """Solves and prints part2 answer."""
    print("#### Part 2 ####")
    answer = solve(*data, p2=True)
    print("Part 2 answer is:", answer)


if __name__ == "__main__":
    tests()
    data = loadInput("input")
    part1(data)
    part2(data)
