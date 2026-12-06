"""AoC 2026 - Day 6."""

# import re
import copy

# import json
# import functools  # for memoization
import math
import numpy as np
import cmcaoc as cmc


def loadInput(input_file):
    """Return input data."""
    data = {}
    with open(input_file, "r") as fh:
        for line in fh:
            line = line.strip("\n")

            if line == "":
                continue

            mid, cids = line.split("-")
            mid = int(mid)
            cids = [int(x) for x in cids.split(",")]

            if mid in data:
                for c in cids:
                    if c not in data[mid]:
                        data[mid].append(c)
            else:
                data[mid] = cids

            # now add the reverse connection from cids to mid
            for c in cids:
                if c in data:
                    if mid not in data[c]:
                        data[c].append(mid)
                else:
                    data[c] = [mid]

    # validation
    con_num_needed = 2 * int(2 * (len(data) - math.sqrt(len(data))))
    con_sum_found = 0
    for c in data:
        con_sum_found += len(data[c])

    if con_num_needed != con_sum_found:
        print("PROBLEM: Needed", con_num_needed, "Found", con_sum_found)
    return data


def solve(data_obj):
    """Find the middle element."""
    # don't destroy original
    data = copy.deepcopy(data_obj)

    # ignore above, just peel inwards
    while len(data) > 1:
        delqueue = []

        # find edge nodes
        for c in data:
            # print("Look at", c)
            if len(data[c]) < 4:
                delqueue.append(c)

        # delete them
        for dc in delqueue:
            # print("Delete", dc)
            del data[dc]

        # delete connections to them in remaining con list
        for c in data:
            for dc in delqueue:
                if dc in data[c]:
                    data[c].remove(dc)

    # get the last item id
    return next(iter(data))


def whereOne(boolsurf):
    w = np.where(boolsurf)
    if len(w[0]) > 1:
        cmc.matPrint(boolsurf * 1)
        cmc.cprint(
            "red",
            "whereOne found "
            + str(len(w[0]))
            + " values! Returning the first in list.",
        )
        exit()
    return (int(w[0][0]), int(w[1][0]))


def solveLocations(data, target, knownlocs):
    """Generate map from data."""
    dim = int(math.sqrt(len(data)))
    surf = np.zeros((dim, dim), dtype=np.uint16)
    h, w = surf.shape

    # seed with any corner and start populating
    front = []
    for cid, cons in data.items():
        if len(cons) == 2:
            surf[0, 0] = cid
            surf[0, 1] = cons[0]
            surf[1, 0] = cons[1]
            # copy, don't pass reference
            front += list(cons)
            break

    cmc.cprint("green", "Seed")
    cmc.matPrint(surf, cwidth=5)

    # seed the entire edges
    while np.sum(surf != 0) != ((dim - 1) * 4):
        # look at next node in the front
        f = front[0]

        # look at its connections
        nxtedge = None
        for c in data[f]:
            # only those not already placed and with only three connections
            if c not in surf and len(data[c]) != 4:
                # print(f, "Edge placing", c, len(data[c]))
                nxtedge = c

        # find where the next available edge space is
        floc = whereOne(surf == f)

        # pre-emptively remove
        front.remove(f)
        front.append(nxtedge)

        # print("Placing", nxtedge, "adjacent", f, floc)

        # if it's in the top-right corner
        if floc == (0, w - 1):
            surf[1, w - 1] = nxtedge
            continue

        # if it's in the bottom-left corner
        if floc == (h - 1, 0):
            surf[h - 1, 1] = nxtedge
            continue

        # if it's on the top or bottom
        if floc[0] in (0, h - 1):
            if surf[floc[0], floc[1] + 1] == 0:
                surf[floc[0], floc[1] + 1] = nxtedge

        # if it's on the left or right
        if floc[1] in (0, w - 1):
            if surf[floc[0] + 1, floc[1]] == 0:
                surf[floc[0] + 1, floc[1]] = nxtedge

    # front has residue, clean it and restart
    # add an edge node to front
    cmc.cprint("green", "Edges finished")
    cmc.matPrint(surf, cwidth=4)
    front = [int(surf[0, 1])]

    while np.sum(surf == 0) > 0:
        # look at next node in the front
        f = front[0]

        # find the unplaced connecting node
        nxt = None

        # look at its connections
        for c in data[f]:
            # only those not already placed
            if c not in surf:
                # there should only be one that is not yet located
                nxt = c
                break

        # node cut off from front
        if nxt is None:
            # cmc.cprint("yellow", "Node " + str(f) + " lost front status.")
            front.remove(f)
            continue

        # cmc.matPrint(surf, cwidth=5)
        # print("Place", nxt, "adjacent", f)

        # locate neighbour f
        floc = whereOne(surf == f)

        # below and match with left
        if (
            surf[floc[0] + 1, floc[1]] == 0
            and nxt in data[surf[floc[0] + 1, floc[1] - 1]]
        ):
            surf[floc[0] + 1, floc[1]] = nxt

        # right and match with above
        if (
            surf[floc[0], floc[1] + 1] == 0
            and nxt in data[surf[floc[0] - 1, floc[1] + 1]]
        ):
            surf[floc[0], floc[1] + 1] = nxt

        # above and match with left
        if (
            surf[floc[0] - 1, floc[1]] == 0
            and nxt in data[surf[floc[0] - 1, floc[1] - 1]]
        ):
            surf[floc[0] - 1, floc[1]] = nxt

        # left and with above
        if (
            surf[floc[0], floc[1] - 1] == 0
            and nxt in data[surf[floc[0] - 1, floc[1] - 1]]
        ):
            surf[floc[0], floc[1] - 1] = nxt

        front.append(int(nxt))
        # only remove if all connections are already placed
        if np.all([c in surf for c in data[f]]):
            # print("Removed", f, "from front")
            front.remove(f)

    cmc.cprint("green", "Finished allocation")
    cmc.matPrint(surf, cwidth=5)
    # get one of the keystones
    keystone = next(iter(knownlocs))
    ksloc_req = knownlocs[keystone]

    cmc.cprint("green", "Resolve referencing, rotation, flipping")
    # create new surf
    # paste surf with keystone at specific location
    # check other keystones to see if it's orientated correctly
    for _ in range(8):
        ksloc = whereOne(surf == keystone)
        print(
            "keystone id",
            keystone,
            "required location",
            ksloc_req,
            "current location",
            ksloc,
        )

        # get the lsurf reference to surf origin
        srefy = ksloc_req[0] - ksloc[0]
        srefx = ksloc_req[1] - ksloc[1]
        print("surf origin coords in lsurf", srefy, srefx)

        # if negative, then we need to flip u/d, l/r
        if srefy < 0:
            cmc.cprint("orange", "Flipped UD")
            surf = np.flipud(surf)
            continue

        if srefx < 0:
            cmc.cprint("orange", "Flipped LR")
            surf = np.fliplr(surf)
            continue

        # get the lsurf dimensions
        rh = srefy + h
        rw = srefx + w

        # adjust references if any is negative

        lsurf = np.zeros((rh, rw), dtype=np.uint16)

        # print("lsurf dims", rh, rw)
        # print("surf dims", h, w)
        lsurf[srefy : (srefy + h), srefx : (srefx + w)] = surf
        # cmc.matPrint(lsurf, cwidth=4)

        # check all the validation locations
        fail_count = 0
        for vid, vloc in knownlocs.items():
            if vloc != whereOne(vid == lsurf):
                print("Fail", vid, "not at", vloc, "but", whereOne(vid == lsurf))
                fail_count += 1

        if fail_count > 0:
            print("Fail count", fail_count)
            if fail_count == 3:
                cmc.cprint(
                    "red",
                    "All validation lights are wrong - keystone badly placed/referenced!",
                )
                exit()

            # if it hasn't lined up, rotate, and try again
            surf = np.rot90(surf)
        else:
            cmc.cprint(
                "green",
                "Success! "
                + str(target)
                + " location is "
                + str(whereOne(lsurf == target)),
            )
            return whereOne(lsurf == target)

    cmc.cprint("red", "Failed to resolve.")


def tests():
    """Run some tests."""
    data = loadInput("input0")
    assert solve(data) == 6
    assert solveLocations(data, 7, {1: (11, 20), 2: (10, 22), 3: (12, 20)}) == (12, 22)
    print("All tests passed!")


def part1(data):
    """Solves and prints part1 answer."""
    print("#### Part 1 ####")
    answer = solve(data)
    print("Part 1 answer is:", answer)


def part2(data):
    """Solves and prints part2 answer."""
    print("#### Part 2 ####")
    answer = solveLocations(data, 2026, {1: (47, 30), 2: (29, 59), 3: (56, 35)})
    print("Part 2 answer is:", answer)


if __name__ == "__main__":
    tests()

    data = loadInput("input")
    part1(data)
    part2(data)
