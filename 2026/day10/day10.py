"""AoC 2026 - Day 10."""

import math

# import re
# import copy
# import json
# import functools  # for memoization
# import sys
import cmcaoc as cmc
import numpy as np

# print(sys.getrecursionlimit())
# sys.setrecursionlimit(10000)


def loadInput(input_file):
    """Return input data."""
    surfs = []
    with open(input_file, "r") as fh:
        data = []
        for line in fh:
            line = line.strip("\n")

            if line == "":
                surfs.append(np.array(data))
                data = []
                continue

            data.append(list(line))
    surfs.append(np.array(data))
    return surfs


def floodMaze(y, x, m, dm, dist):
    """Flood distance to shelter."""
    # if this is a wall, return
    if m[y, x] == "#":
        return

    # print("val", dm[y, x], "loc", y, x, "dist", dist)

    # if we have a shorter distance than proposed, return
    if dm[y, x] != -2 and dm[y, x] < dist:
        return

    # do assignment
    dm[y, x] = dist

    # branch out
    floodMaze(y - 1, x, m, dm, dist + 1)
    floodMaze(y, x + 1, m, dm, dist + 1)
    floodMaze(y + 1, x, m, dm, dist + 1)
    floodMaze(y, x - 1, m, dm, dist + 1)


def solveMaze(m):
    """Return the distance all robots in mazes travel to shelters."""
    # create the distance matrix
    # -1 is a wall
    # np.inf is unresolved distance
    dm = (m == "#") * -1
    dm[dm != -1] = -2

    # calculate distance to each shelter and robot
    sy, sx = np.where(m == "S")
    ry, rx = np.where(m == "@")

    cmc.cprint("blue", "This group has " + str(len(sy)) + " robots.")

    # save total travel for each robot
    ttravel = 0
    for si in range(len(sy)):
        # try n,e,s,w
        floodMaze(sy[si], sx[si], m, dm, 0)
        ttravel += dm[ry[si], rx[si]]
    cmc.matPrint(dm, 3, -1)
    return ttravel


def solveHoardMaze(m):
    """Return the number of commands given to the robot hoard."""
    return False


def solve(surfs):
    """Return the product of robot travels per maze-set."""
    robtra = 1
    for m in surfs:
        robtra *= solveMaze(m)
    return robtra


def solve2(surfs):
    """Return the product of commands given to robot hoard per maze-set."""
    robtra = 1
    for m in surfs:
        robtra *= solveHoardMaze(m)
    return robtra


def tests():
    """Run some tests."""
    assert solve(loadInput("input0")) == 48384
    # assert solve2(loadInput("input0")) == (34 * 16 * 21)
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


if __name__ == "__main__":
    tests()
    part1(loadInput("input"))
    part2(loadInput("input"))
