"""AoC 2026 - Day 2."""

# import math
# import re
# import copy
# import json
# import numpy as np
# import cmcaoc as cmc
# import functools  # for memoization


def loadInput(input_file):
    """Return input data."""
    with open(input_file, "r") as fh:
        for line in fh:
            line = line.strip("\n")

            if line == "":
                continue

            return list(line)


def tests():
    """Run some tests."""
    assert solve("obbvb") == 16

    assert solve2("rybryb") == 32
    assert solve2("vrvbvg") == 33
    assert solve2("groovyyoyo") == 55
    assert solve2("roygbvroygbvroygbv") == 103

    print("All tests passed!")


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


def solve(data):
    """Count travelled distance along list."""
    pat = "roygbv"
    patlen = len(pat)

    dist = 0
    pos = 0

    for let in data:
        # print(let)
        leti = pat.index(let)

        if leti == pos:
            dist += patlen
            # print("move=", patlen, "pos", pos, "leti", leti)
        if leti > pos:
            dist += leti - pos
            # print("move=", leti - pos, "pos", pos, "leti", leti)
        if leti < pos:
            dist += patlen - pos + leti
            # print("move=", patlen - pos + leti)
        pos = leti

    # print(dist)
    return dist


def solve2(data):
    """Rearrange letters to maximize travel distance."""
    pat = "roygbv"
    patlen = len(pat)

    dist = 0
    pos = 0

    # get the way point colour occurrences
    cdict = {}
    for wpc in pat:
        cdict[wpc] = data.count(wpc)

    # print(cdict)

    for wpc in list("rvbgyo"):
        wpn = cdict[wpc]
        # print("Process letter", wpc, ". Has", wpn, "occurrences.")
        if wpn == 0:
            continue

        # check we're at the next waypoint, or move there
        leti = pat.index(wpc)
        # print( "Current location is", pos, "at", pat[pos], "Need to move to", wpc, "at", leti)

        if wpc != pat[pos]:
            # use one of the letter occurrences
            wpn -= 1
            if leti > pos:
                # print("small jump", leti - pos)
                dist += leti - pos
            else:
                # print("loop jump", patlen - pos + leti)
                dist += patlen - pos + leti

        # update position
        pos = leti

        # cycle quickly
        # print("big jump", patlen * wpn)
        dist += patlen * wpn

    # print(dist)
    return dist


if __name__ == "__main__":
    tests()

    data = loadInput("input")
    part1(data)
    part2(data)
