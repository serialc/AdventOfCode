"""AoC 2026 - Day 9."""

import math

# import re
# import copy
# import json
# import functools  # for memoization
import numpy as np
import sys
import cmcaoc as cmc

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

            data.append(list(line))
    surf = np.array(data)
    # cmc.matPrint(surf)
    return surf


def costing(surf):
    """Return the printing cost based on components."""
    cost = 0
    h, w = surf.shape
    for y in range(h):
        for x in range(w):
            if surf[y, x] == "|":
                cost += 2 * (1 + y + 1000 * x)
            if surf[y, x] == "-":
                cost += 3 * (1 + y + 1000 * x)
            if surf[y, x] == "F":
                cost += 5 * (1 + y + 1000 * x)
            if surf[y, x] == "7":
                cost += 7 * (1 + y + 1000 * x)
            if surf[y, x] == "L":
                cost += 11 * (1 + y + 1000 * x)
            if surf[y, x] == "J":
                cost += 13 * (1 + y + 1000 * x)
    print("Calculated cost", cost)
    return cost


def updateSections(surf, secsurf, y, x):
    """Merge secsurf sections."""
    h, w = surf.shape

    # contiguous groups
    congroups = []

    # get group above
    if y > 0 and surf[y, x] in ["|", "J", "L"] and secsurf[y - 1, x] != 0:
        congroups.append(secsurf[y - 1, x])
    # below
    if y < (h - 1) and surf[y, x] in ["|", "7", "F"] and secsurf[y + 1, x] != 0:
        congroups.append(secsurf[y + 1, x])
    # left
    if x > 0 and surf[y, x] in ["-", "7", "J"] and secsurf[y, x - 1] != 0:
        congroups.append(secsurf[y, x - 1])
    # right
    if x < (w - 1) and surf[y, x] in ["-", "L", "F"] and secsurf[y, x + 1] != 0:
        congroups.append(secsurf[y, x + 1])

    # get the number of neighbouring groups
    lcg = len(congroups)

    # new separated cell
    if lcg == 0:
        secsurf[y, x] = secsurf.max() + 1
    # if there's only one connection, continue that group id
    if lcg == 1:
        secsurf[y, x] = congroups[0]
    # new piece closes circuit
    if lcg == 2:
        # connecting same ends - should be the end
        if congroups[0] == congroups[1]:
            cmc.cprint("yellow", "Groups must be different - or we've reached the end!")
        else:
            # there are two different groups that need to be merged
            domgroup = min(congroups)
            erasegroup = max(congroups)
            # overwrite group with dominant group
            secsurf[secsurf == erasegroup] = domgroup
            secsurf[y, x] = domgroup


def floodSections(surf, secsurf, y, x, sid):
    """Initialize the surface with ids."""
    # if the surface has no circuit or already a circuit id, return
    if surf[y, x] in [".", "#"] or secsurf[y, x] != 0:
        return

    secsurf[y, x] = sid

    # do up
    if surf[y, x] in ["|", "J", "L"]:
        floodSections(surf, secsurf, y - 1, x, sid)
    # do down
    if surf[y, x] in ["|", "7", "F"]:
        floodSections(surf, secsurf, y + 1, x, sid)
    # do left
    if surf[y, x] in ["-", "7", "J"]:
        floodSections(surf, secsurf, y, x - 1, sid)
    # do right
    if surf[y, x] in ["-", "L", "F"]:
        floodSections(surf, secsurf, y, x + 1, sid)


def createSections(surf):
    """Return a map of contiguous connections."""
    secsurf = np.zeros(surf.shape, dtype=np.uint16)
    h, w = surf.shape

    section = 1
    # go through matrix/surface
    for y in range(h):
        for x in range(w):
            # if cell is not yet initialized, it's not connected, give a new section id
            if surf[y, x] not in ["#", "."] and secsurf[y, x] == 0:
                floodSections(surf, secsurf, y, x, section)
                section += 1
    return secsurf


def determinePossible(surf, secsurf, y, x, p2):
    h, w = surf.shape

    go_down_set = ["|", "F", "7"]
    go_up_set = ["|", "L", "J"]
    go_right_set = ["-", "F", "L"]
    go_left_set = ["-", "7", "J"]

    if surf[y, x] != ".":
        return False

    # possible
    pu, pd, pl, pr = [True] * 4
    # must
    mu, md, ml, mr = [False] * 4

    # determine neighbour relations
    # above is wall or obstruction
    if y == 0 or (y > 0 and surf[y - 1, x] in ["#", "-", "L", "J"]):
        pu = False
    # above is a connection down
    if pu and surf[y - 1, x] in go_down_set:
        mu = True

    # bottom is wall or obstruction
    if y == (h - 1) or (y <= (h - 2) and surf[y + 1, x] in ["#", "-", "7", "F"]):
        pd = False
    # below is a connection up
    if pd and surf[y + 1, x] in go_up_set:
        md = True

    # to the left is wall or obstruction
    if x == 0 or (x > 0 and surf[y, x - 1] in ["#", "|", "7", "J"]):
        pl = False
    # to the left is a connect to right
    if pl and surf[y, x - 1] in go_right_set:
        ml = True

    # to the right is wall or obstruction
    if x == (w - 1) or (x <= (w - 2) and surf[y, x + 1] in ["#", "|", "F", "L"]):
        pr = False
    # to the right is a connect to left
    if pr and surf[y, x + 1] in go_left_set:
        mr = True

    # if only two directions are possible, they become requirements
    if sum([pu, pd, pr, pl]) == 2:
        mu, md, mr, ml = pu, pd, pr, pl

    # special circumstances (the Culture is coming)
    # bridge left-right
    if ml and mr:
        surf[y, x] = "-"
        return True

    # bridge up-down
    if mu and md:
        surf[y, x] = "|"
        return True

    # bridge left-down
    if ml and md:
        surf[y, x] = "7"
        return True

    # bridge left-up
    if ml and mu:
        surf[y, x] = "J"
        return True

    # bridge right-down
    if mr and md:
        surf[y, x] = "F"
        return True

    # bridge rigth-up
    if mr and mu:
        surf[y, x] = "L"
        return True

    # Part 2 solving
    if p2:
        # TYPE 1 - adjacent and parallel
        # above and above-right are same circuit and both heading down
        if (
            pu
            and pr
            and secsurf[y - 1, x] == secsurf[y - 1, x + 1]
            and surf[y - 1, x] in go_down_set
            and surf[y - 1, x + 1] in go_down_set
        ):
            if not pl:
                surf[y, x] = "|"
                return True
            if not pd:
                surf[y, x] = "J"
                return True

        # above and above-left are same circuit and both heading down
        if (
            pu
            and pl
            and secsurf[y - 1, x] == secsurf[y - 1, x - 1]
            and surf[y - 1, x] in go_down_set
            and surf[y - 1, x - 1] in go_down_set
        ):
            if not pr:
                surf[y, x] = "|"
                return True
            if not pd:
                surf[y, x] = "L"
                return True

        # left and down-left are same circuit and both heading right
        if (
            pd
            and pl
            and secsurf[y, x - 1] == secsurf[y + 1, x - 1]
            and surf[y, x - 1] in go_right_set
            and surf[y + 1, x - 1] in go_right_set
        ):
            if not pr:
                surf[y, x] = "J"
                return True
            if not pu:
                surf[y, x] = "-"
                return True

        # left and above-left are same circuit and both heading right
        if (
            pu
            and pl
            and secsurf[y, x - 1] == secsurf[y - 1, x - 1]
            and surf[y, x - 1] in go_right_set
            and surf[y - 1, x - 1] in go_right_set
        ):
            if not pr:
                surf[y, x] = "7"
                return True
            if not pd:
                surf[y, x] = "-"
                return True

        # right and down-right are same circuit and both heading left
        if (
            pr
            and pd
            and secsurf[y, x + 1] == secsurf[y + 1, x + 1]
            and surf[y, x + 1] in go_left_set
            and surf[y + 1, x + 1] in go_left_set
        ):
            if not pu:
                surf[y, x] = "-"
                return True
            if not pl:
                surf[y, x] = "L"
                return True

        # right and up-right are same circuit and both heading left (not the same as above in some situations!)
        if (
            pr
            and pu
            and secsurf[y, x + 1] == secsurf[y - 1, x + 1]
            and surf[y, x + 1] in go_left_set
            and surf[y, x + 1] in go_left_set
            and surf[y - 1, x + 1] in go_left_set
        ):
            if not pd:
                surf[y, x] = "-"
                return True
            if not pl:
                surf[y, x] = "F"
                return True

        # below and below-right are same circuit and both heading up
        if (
            pd
            and pr
            and secsurf[y + 1, x] == secsurf[y + 1, x + 1]
            and surf[y + 1, x] in go_up_set
            and surf[y + 1, x + 1] in go_up_set
        ):
            if not pu:
                surf[y, x] = "7"
                return True
            if not pl:
                surf[y, x] = "|"
                return True

        # below and below-left are same circuit and both heading up
        if (
            pd
            and pl
            and secsurf[y + 1, x] == secsurf[y + 1, x - 1]
            and surf[y + 1, x] in go_up_set
            and surf[y + 1, x - 1] in go_up_set
        ):
            if not pu:
                surf[y, x] = "F"
                return True
            if not pr:
                surf[y, x] = "|"
                return True

        # TYPE 2
        # above and down-left are same circuit and above goes down and down-left right
        if (
            pu
            and y <= (h - 2)
            and secsurf[y - 1, x] == secsurf[y + 1, x - 1]
            and surf[y - 1, x] in go_down_set
            and surf[y + 1, x - 1] in go_right_set
        ):
            if not pl:
                surf[y, x] = "L"
                return True
            if not pr:
                surf[y, x] = "J"
                return True

        # above and down-right are same circuit and above goes down and down-right goes left
        if (
            pu
            and y <= (h - 2)
            and x <= (w - 2)
            and secsurf[y - 1, x] == secsurf[y + 1, x + 1]
            and surf[y - 1, x] in go_down_set
            and surf[y + 1, x + 1] in go_left_set
        ):
            if not pr:
                surf[y, x] = "J"
                return True
            if not pl:
                surf[y, x] = "L"
                return True

        # below and down-right are same circuit and both head up
        if (
            pd
            and x <= (w - 2)
            and secsurf[y + 1, x] == secsurf[y + 1, x + 1]
            and surf[y + 1, x] in go_up_set
            and surf[y + 1, x + 1] in go_up_set
        ):
            if not pl:
                surf[y, x] = "|"
                return True
            if not pu:
                surf[y, x] = "7"
                return True

        # below and up-right are same circuit and below goes up and up-right left
        if (
            pd
            and x <= (w - 2)
            and secsurf[y + 1, x] == secsurf[y - 1, x + 1]
            and surf[y + 1, x] in go_up_set
            and surf[y - 1, x + 1] in go_left_set
        ):
            if not pr:
                surf[y, x] = "7"
                return True
            if not pl:
                surf[y, x] = "F"
                return True

        # right and above-left are same circuit and right goes left and up-left down
        if (
            pr
            and y > 0
            and secsurf[y, x + 1] == secsurf[y - 1, x - 1]
            and surf[y, x + 1] in go_left_set
            and surf[y - 1, x - 1] in go_down_set
        ):
            if not pu:
                surf[y, x] = "F"
                return True
            if not pd:
                surf[y, x] = "L"
                return True

        # left and bottom-right are same circuit and left goes right and bottom-right up
        if (
            pl
            and pr
            and y < (h - 1)
            and secsurf[y, x - 1] == secsurf[y + 1, x + 1]
            and surf[y, x - 1] in go_right_set
            and surf[y + 1, x + 1] in go_up_set
        ):
            if not pu:
                surf[y, x] = "7"
                return True
            if not pd:
                surf[y, x] = "J"
                return True

        # TYPE 3
        # below and two to the left are same circuit and below is up and farther left is going right
        if (
            x >= 2
            and pd
            and secsurf[y + 1, x] == secsurf[y, x - 2]
            and surf[y + 1, x] in go_up_set
            and surf[y, x - 2] in go_right_set
        ):
            if not pu:
                surf[y, x] = "F"
                return True
            if not pr:
                surf[y, x] = "|"
                return True

        # below and two to the right are same circuit and below is up and farther right is going left
        if (
            x <= (w - 3)
            and pd
            and secsurf[y + 1, x] == secsurf[y, x + 2]
            and surf[y + 1, x] in go_up_set
            and surf[y, x + 2] in go_left_set
        ):
            if not pu:
                surf[y, x] = "7"
                return True
            if not pl:
                surf[y, x] = "|"
                return True

        # above and two to the left are same circuit and above is going down and farther left is going right
        if (
            x >= 2
            and pu
            and secsurf[y - 1, x] == secsurf[y, x - 2]
            and surf[y - 1, x] in go_down_set
            and surf[y, x - 2] in go_right_set
        ):
            if not pd:
                surf[y, x] = "L"
                return True
            if not pr:
                surf[y, x] = "|"
                return True

        # above and two to the right are same circuit and above is going down and farther right is going left
        if (
            x <= (w - 3)
            and pu
            and secsurf[y - 1, x] == secsurf[y, x + 2]
            and surf[y - 1, x] in go_down_set
            and surf[y, x + 2] in go_left_set
        ):
            if not pl:
                surf[y, x] = "|"
                return True
            if not pd:
                surf[y, x] = "J"
                return True

        # left and two to the right heading towards each other
        if (
            pl
            and x <= (w - 3)
            and secsurf[y, x - 1] == secsurf[y, x + 2]
            and surf[y, x - 1] in go_right_set
            and surf[y, x + 2] in go_left_set
        ):
            if not pu:
                surf[y, x] = "7"
                return True
            if not pd:
                surf[y, x] = "J"
                return True

        # above and two below are same circuit and above is going down and below up
        if (
            pu
            and y <= (h - 3)
            and secsurf[y - 1, x] == secsurf[y + 2, x]
            and surf[y - 1, x] in go_down_set
            and surf[y + 2, x] in go_up_set
        ):
            if not pr:
                surf[y, x] = "J"
                return True
            if not pl:
                surf[y, x] = "L"
                return True

        # left and two below are same circuit and left is going right and two below up
        if (
            pl
            and y <= (h - 3)
            and secsurf[y, x - 1] == secsurf[y + 2, x]
            and surf[y, x - 1] in go_right_set
            and surf[y + 2, x] in go_up_set
        ):
            if not pr:
                surf[y, x] = "J"
                return True
            if not pu:
                surf[y, x] = "-"
                return True

    # couldn't allocate
    return False


def whereOne(boolsurf):
    w = np.where(boolsurf)
    if len(w[0]) == 0:
        cmc.cprint("yellow", "Failed to find one result in whereOne()")
        return False
    if len(w[0]) > 1:
        # cmc.matPrint(boolsurf * 1)
        cmc.cprint(
            "red",
            "whereOne found "
            + str(len(w[0]))
            + " values! Returning the first in list.",
        )

    return (int(w[0][0]), int(w[1][0]))


def solve(surf, p2=False):
    """Populate the surface with logic."""
    h, w = surf.shape

    # create the circuit groups
    secsurf = createSections(surf)

    if p2:
        cmc.cprint("green", "Solve for p2 with secsurf:")
        # cmc.matPrint(secsurf)

    progress = True
    # keep going until we are no longer improving
    while progress:
        # print("Progress!")
        progress = False
        for y in range(h):
            for x in range(w):
                if determinePossible(surf, secsurf, y, x, p2):
                    if p2:
                        updateSections(surf, secsurf, y, x)
                        # print("updatingSections")
                        # cmc.matPrint(surf)
                        # cmc.matPrint(secsurf)

                    progress = True
        print("Unfinished count", np.sum(surf == "."))

    cmc.cprint("green", "Final state")
    cmc.matPrint(surf)

    if p2:
        erloc = whereOne(surf == ".")
        if erloc is not False:
            cmc.cprint("orange", "Problem at " + str(erloc))
            ermat = 10
            cmc.matPrint(
                surf[erloc[0] - 2 : erloc[0] + ermat, erloc[1] - 3 : erloc[1] + ermat],
                5,
            )
            cmc.matPrint(
                secsurf[
                    erloc[0] - 2 : erloc[0] + ermat, erloc[1] - 3 : erloc[1] + ermat
                ],
                5,
            )
        # cmc.matPrint(secsurf, 3)
        if np.sum(surf == ".") > 0:
            cmc.cprint(
                "red",
                "Failed to resolve all! "
                + str(round(100 * np.sum(surf == ".") / np.prod(surf.shape), 1))
                + "% remaining!",
            )
    return costing(surf)


def tests():
    """Run some tests."""
    assert costing(loadInput("input2")) == 50104
    assert solve(loadInput("input0")) == 290521
    assert solve(loadInput("input1")) == 1853455
    assert solve(loadInput("input0"), p2=True) == 662985
    assert solve(loadInput("input1"), p2=True) == 2663193
    print("All tests passed!")


def part1(data):
    """Solves and prints part1 answer."""
    print("#### Part 1 ####")
    answer = solve(data)
    print("Part 1 answer is:", answer)


def part2(data):
    """Solves and prints part2 answer."""
    print("#### Part 2 ####")
    answer = solve(data, p2=True)
    print("Part 2 answer is:", answer)


if __name__ == "__main__":
    # tests()
    data = loadInput("input")
    # part1(data)
    part2(data)
