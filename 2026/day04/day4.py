"""AoC 2026 - Day 4."""

import math

# import re
# import copy
# import json
# import numpy as np
# import cmcaoc as cmc
import functools  # for memoization


def loadInput(input_file):
    """Return input data."""
    data = []
    with open(input_file, "r") as fh:
        for line in fh:
            line = line.strip("\n")

            if line == "":
                continue

            data.append(line)
    return data


def tests():
    """Run some tests."""
    data = loadInput("input0")
    assert solve(data) == 16

    data = loadInput("input1")
    assert solve2(data) == 16
    print("All tests passed!")


def barCodeCompare(fuzzy, guess):
    """Returns true if the guess and fuzzy bar code are compatible."""
    for i in range(len(fuzzy)):

        if fuzzy[i] == "?":
            continue

        if fuzzy[i] != guess[i]:
            return False

    return True


@functools.cache
def tryBarCodePerms(fuzzy, base):
    """Recursively tries different bases."""
    # print("TryBarCodePerms", fuzzy, base)
    # check if the base has any wildcards, and try different patterns if so
    if base.count("?") > 0:
        min_cost = None
        best_base = None

        # replace the first '?' with each colour and see if it works
        for test_col in list("roygbv"):
            bcp = list(base)
            # get first '?' and replace with a colour
            bcp[bcp.index("?")] = test_col
            # remerge to string for memoization
            bcpr = "".join(bcp)
            testlen = tryBarCodePerms(fuzzy, bcpr)

            if testlen is False:
                continue

            if min_cost is None or testlen < min_cost:
                min_cost = testlen
                best_base = bcp

        if min_cost is None:
            return False
        return len(best_base)

    else:
        # only bases without '?' are tested

        # extend the base
        guess_bc = base * math.ceil(len(fuzzy) / len(base))

        # truncate to fuzzy lenth
        guess_bc = guess_bc[: len(fuzzy)]

        # print("Projected barcode is", guess_bc, "check validity")

        # check if it's a suitable match with full
        if barCodeCompare(fuzzy, guess_bc):
            return len(base)
        return False


def solve(data):
    """Do the magic."""
    bc_instructions = 0
    for bar in data:
        # print("Working on", bar)
        # look for repetition, test lengths
        for patlen in range(1, len(bar) + 1):
            # try repeating that length
            base_pat = bar[:patlen]
            # print("Trying pattern base", base_pat, "of length", patlen)
            result = tryBarCodePerms(bar, base_pat)
            if result is False:
                continue
            else:
                # print("Best base found had length", result, "\n")
                bc_instructions += result
                break

    return bc_instructions


def checkFoldValidity(bc, flen):
    # get the fold count
    fc = math.ceil(len(bc) / flen)

    # print("\nFold length", flen, "Folds", fc)
    # show the fold structure
    for f in range(0, fc):
        # print(bc[f * flen : ((f + 1) * flen - 1)])
        pass

    # for each position in a fold
    for i in range(flen):
        ival = bc[i]

        # check validity accross folds
        for f in range(1, fc):
            # print("Position", i, "Fold", f, end=" ")

            # if it's the tail fold and we're out of bounds, skip it
            if f == (fc - 1) and i > (len(bc) % flen - 1):
                continue

            # this fold's value
            fv = bc[f * flen + i]

            # print("ival", ival, "fv", fv)
            if fv == "?":
                continue

            # tranfer our character constraint
            if ival == "?":
                ival = fv
                continue

            # compare characters, if not the same then this fold fails
            if fv != ival:
                # print("-- Fold failure")
                return False
    # print("-- Fold success")
    return True


def solve2(data):
    """Folds the string looking for compatibility across layers."""
    # merge the bar code
    fullbc = "".join(data)

    # test up to 1/2 of full barcode length - just for sanity for now
    max_len = int(len(fullbc) / 2)
    # Test downwards towards from few folds to many
    for fold_len in range(1, max_len):
        if checkFoldValidity(fullbc, fold_len):
            return fold_len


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
