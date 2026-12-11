"""AoC 2026 - Day 11."""

import math

# import copy
# import json
# import sys
# print(sys.getrecursionlimit())
# sys.setrecursionlimit(10000)
# import numpy as np
import cmcaoc as cmc
import re
import functools  # for memoization use: @functools.cache
import time


def loadInput(input_file):
    """Return input data."""
    soft = []
    with open(input_file, "r") as fh:
        for line in fh:
            line = line.strip("\n")

            if line == "":
                continue

            mstd = re.match(r"^acc = acc ([+-]) (-?\d+)", line)
            if mstd:
                sign, val = mstd.groups()
                val = int(sign + "1") * int(val)
                op = "add"
                accop = None

            mrev = re.match(r"^acc = (-?\d+) ([+-]) acc", line)
            if mrev:
                val, sign = mrev.groups()
                val = int(val)
                op = "rev"
                accop = int(sign + "1")

            if " if acc " in line:
                gtlt, cval = line.split(" if acc ")[1].split(" ")
                gtlt = "gt" if gtlt == ">" else "lt"
                cval = int(cval)
                soft.append([gtlt, cval, op, val, accop])
            else:
                soft.append([op, val, accop])

    return soft


def solve(soft, acc):
    """Return acc value after processing the software."""
    for inst in soft:
        op = inst[0]
        opval = inst[1]
        accop = inst[2]

        if (op == "lt" and acc < opval) or (op == "gt" and acc > opval):
            op = inst[2]
            opval = inst[3]
            accop = inst[4]

        if op == "add":
            acc += opval

        if op == "rev":
            acc = opval + accop * acc
    return acc


@functools.cache
def solve2(cacheid, acc, inum=0):
    """Reverse the software instructions and count number of items pointing to desired lid."""
    # end of recursion, no more instructions
    if inum == len(soft):
        cmc.cprint("red", "Reached end!")
        if cacheid == "p2":
            cmc.cprint("red", "Reached end!")
            exit()
        return 1

    # get next instruction
    inst = soft[inum]
    count = 0

    cmc.cprint("blue", "Instruction" + str(inst))

    # primary op
    pop = inst[0]
    if pop in ["lt", "gt"]:
        cmpval = inst[1]
        # arithmatic op
        aop = inst[2]
        opval = inst[3]
        rsign = inst[4]
    else:
        aop = pop
        opval = inst[1]
        rsign = inst[2]

    # the operations in reverse, but don't save them yet
    if aop == "add":
        nacc = acc + (-1 * opval)
    if aop == "rev":
        nacc = opval + (rsign * acc)

    # save previous value because comparison does not apply
    if (pop == "lt" and acc >= cmpval) or (pop == "gt" and acc <= cmpval):
        # it doesn't apply
        sval = solve2(cacheid, acc, inum + 1)
        cmc.cprint("yellow", "Save previous: " + str(sval))
        count += sval

    # save calculated value if it falls within comparison
    if (pop == "lt" and nacc < cmpval) or (pop == "gt" and nacc > cmpval):
        sval = solve2(cacheid, nacc, inum + 1)
        cmc.cprint("yellow", "Save new: " + str(sval))
        count += sval

    if aop == pop:
        sval = solve2(cacheid, nacc, inum + 1)
        cmc.cprint("yellow", "Linear op: " + str(sval))
        count += sval

    cmc.cprint("green", "Sum" + inum * " " + str(count))
    return count


def tests():
    """Run some tests."""
    global soft

    stime = time.time()
    assert solve(loadInput("input0"), 2026) == 3545

    data = loadInput("input0")
    data.reverse()
    soft = data

    assert solve2("test", 2026) == 40
    print("Test processing time:", time.time() - stime)
    print("All tests passed!")


def part1(data):
    """Solves and prints part1 answer."""
    print("#### Part 1 ####")
    answer = solve(data, 2026)
    print("Part 1 answer is:", answer)


def part2(data):
    """Solves and prints part2 answer."""
    print("#### Part 2 ####")
    global soft

    data.reverse()
    soft = data

    answer = solve2("p2", 2026)
    print("Part 2 answer is:", answer)


if __name__ == "__main__":
    tests()
    part1(loadInput("input"))
    part2(loadInput("input"))
