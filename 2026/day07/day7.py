"""AoC 2026 - Day 7."""

import re

# import json
# import copy
# import math
import numpy as np
import cmcaoc as cmc
import functools  # for memoization use with @functools.cache

data = {}


def loadInput(input_file):
    """Return input data."""
    global data
    data = {}

    with open(input_file, "r") as fh:
        for line in fh:
            line = line.strip("\n")

            if line == "":
                continue

            locmatch = re.match(r"^([A-Z]+) is at (\d+),(\d+)$", line)
            if locmatch:
                lid, y, x = locmatch.groups()
                data[lid] = {"type": "loc", "yx": (int(y), int(x))}
                continue

            relmatch = re.match(
                r"^([A-Z]+) is ([+-]?\d+),([+-]\d+) from ([A-Z]+)$", line
            )
            if relmatch:
                o, y, x, d = relmatch.groups()
                data[o] = {"type": "rel", "yx": (int(y), int(x)), "dep": d}
                continue

            betmatch = re.match(r"^([A-Z]+) is between ([A-Z]+) and ([A-Z]+)$", line)
            if betmatch:
                d, n1, n2 = betmatch.groups()
                data[d] = {"type": "btw", "n1": n1, "n2": n2}
                continue

    print("Data length", len(data))


@functools.cache
def find(cache, s):
    """Map locations."""

    if s not in data:
        cmc.cprint("orange", s + " is not in data")
        return None

    stype = data[s]["type"]
    if stype == "loc":
        return data[s]["yx"]

    if stype == "rel":
        syx = data[s]["yx"]
        dep = data[s]["dep"]
        depyx = find(cache, dep)
        if depyx is None:
            cmc.cprint("yellow", data[s]["dep"] + " is None")
            return None
        return (depyx[0] + syx[0], depyx[1] + syx[1])

    if stype == "btw":
        n1yx = find(cache, data[s]["n1"])
        n2yx = find(cache, data[s]["n2"])
        if n1yx is None or n2yx is None:
            return None
        return (int((n1yx[0] + n2yx[0]) / 2), int((n1yx[1] + n2yx[1]) / 2))

    cmc.cprint("red", "This shouldn't be reached.")
    exit()


def mapData2():
    """Shrink map linearly."""
    ymin, ymax, xmin, xmax = None, None, None, None

    for loc in data:
        yx = find("p1", loc)
        # some loc have no data, skip them
        if yx is None:
            continue
        y, x = yx

        if ymin is None or y < ymin:
            ymin = y
        if ymax is None or y > ymax:
            ymax = y
        if xmin is None or x < xmin:
            xmin = x
        if xmax is None or x > xmax:
            xmax = x

    print("Bounds y", ymin, ymax, "x", xmin, xmax, "dim", ymax - ymin, xmax - xmin)

    shrinkfactor = 1
    surf = np.full(
        (
            int((ymax - ymin + shrinkfactor) / shrinkfactor),
            int((xmax - xmin + shrinkfactor) / shrinkfactor),
        ),
        ".",
        dtype=object,
    )

    # cmc.matPrint(surf)
    # add locations to map
    vloc = []
    bcount = 0
    for loc in data:
        print(loc, end=" ")
        yx = find("p1", loc)
        # some loc have no data, skip them
        if yx is None:
            # print(loc, data[loc])
            bcount += 1
            continue
        vloc.append(loc)
        y, x = yx
        surf[int((y - ymin) / shrinkfactor), int((x - xmin) / shrinkfactor)] = loc

    # cmc.matPrint(surf, 6)
    print("Valid count", len(vloc), "Bad count", bcount)

    vloc.sort()
    for loc in vloc:
        print(loc, find("p1", loc))

    # find the count of relative diagonals for each loc
    max_dcount = None
    max_dloc = None
    for loc in vloc:
        dcount = 0
        for oloc in vloc:
            if oloc == loc:
                continue

            locyx = find("p1", loc)
            olocyx = find("p1", oloc)
            dy = abs(locyx[0] - olocyx[0])
            dx = abs(locyx[1] - olocyx[1])
            if dy == dx:
                dcount += 1

        if max_dcount is None or dcount > max_dcount:
            max_dcount = dcount
            max_dloc = loc
        print(loc, dcount)

    print("Max dloc", max_dloc, "count", max_dcount)
    print("Giant X", find("p1", "DWPWBJ"))

    # Graph analysis
    nodes = list(data.keys())

    for loc in data:
        print(loc)
        if data[loc]["type"] == "rel":
            print(loc + " " + data[loc]["dep"])
            if data[loc]["dep"] not in nodes:
                nodes.append(data[loc]["dep"])
        if data[loc]["type"] == "btw":
            print(loc + " " + data[loc]["n1"])
            print(loc + " " + data[loc]["n2"])
            if data[loc]["n1"] not in nodes:
                nodes.append(data[loc]["n1"])
            if data[loc]["n2"] not in nodes:
                nodes.append(data[loc]["n2"])
            if loc == "HRTN":
                exit()

    print("NODES")
    print(" ".join(nodes))


def mapData():
    """Rank-map locations."""
    yranks = []
    xranks = []
    valid_locs = 0
    for loc in data:
        yx = find("p1", loc)

        # some loc have no data, skip them
        if yx is None:
            continue

        valid_locs += 1
        y, x = yx

        # rank y
        yalloc = False
        for i in range(len(yranks)):
            yr = yranks[i]
            if y < yr[1]:
                yranks.insert(i, [[loc], y])
                yalloc = True
                break
            if y == yr[1]:
                yr[0].append(loc)
                yalloc = True
                break
        if not yalloc:
            yranks.append([[loc], y])

        # rank x
        xalloc = False
        for i in range(len(xranks)):
            xr = xranks[i]
            if x < xr[1]:
                xranks.insert(i, [[loc], x])
                xalloc = True
                break
            if x == xr[1]:
                xr[0].append(loc)
                xalloc = True
                break
        if not xalloc:
            xranks.append([[loc], x])

    # print("Y", yranks)
    # print("X", xranks)

    # Now map
    surf = np.full((len(yranks), len(xranks)), ".", dtype=object)

    for y in range(len(yranks)):
        yids, _ = yranks[y]
        # for each yid in yids
        for yid in yids:
            # place at the matching xrank
            for x in range(len(xranks)):
                xids, _ = xranks[x]
                if yid in xids:
                    surf[y, x] = "X"
                    break

    # cmc.matPrint(surf, cwidth=1)


def tests():
    """Run some tests."""
    loadInput("input0")

    assert find("test", "SHOVEL") == (10185, 13797)
    print("All tests passed!")


def part1():
    """Solves and prints part1 answer."""
    print("#### Part 1 ####")
    answer = find("p1", "SHOVEL")
    print("Part 1 answer is:", answer)


def part2():
    """Solves and prints part2 answer."""

    print("#### Part 2 ####")
    answer = mapData()
    answer = mapData2()
    print("Part 2 answer is:", answer)


if __name__ == "__main__":
    tests()

    loadInput("input")
    part1()
    part2()
