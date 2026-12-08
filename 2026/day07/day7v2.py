"""AoC 2026 - Day 7."""

import re

# import json
# import copy
# import math
import numpy as np
import cmcaoc as cmc
import functools  # for memoization use with @functools.cache

data = {}
rdata = {}


def loadInput(input_file):
    """Return input data."""
    global data
    global rdata

    data = {}

    with open(input_file, "r") as fh:
        for line in fh:
            line = line.strip("\n")

            if line == "":
                continue

            locmatch = re.match(r"^([A-Z]+) is at (\d+),(\d+)$", line)
            if locmatch:
                lid, y, x = locmatch.groups()
                if lid in data:
                    data[lid].append({"type": "loc", "yx": (int(y), int(x))})
                else:
                    data[lid] = [{"type": "loc", "yx": (int(y), int(x))}]

            relmatch = re.match(
                r"^([A-Z]+) is ([+-]?\d+),([+-]\d+) from ([A-Z]+)$", line
            )
            if relmatch:
                o, y, x, d = relmatch.groups()
                if o in data:
                    data[o].append({"type": "rltv", "dyx": (int(y), int(x)), "dep": d})
                else:
                    data[o] = [{"type": "rltv", "dyx": (int(y), int(x)), "dep": d}]

                # populate the reverse lookup
                if d in rdata:
                    rdata[d].append(
                        {"type": "rltv", "dyx": (-int(y), -int(x)), "dep": o}
                    )
                else:
                    rdata[d] = [{"type": "rltv", "dyx": (-int(y), -int(x)), "dep": o}]

            betmatch = re.match(r"^([A-Z]+) is between ([A-Z]+) and ([A-Z]+)$", line)
            if betmatch:
                d, n1, n2 = betmatch.groups()
                if d in data:
                    data[d].append({"type": "btw", "n1": n1, "n2": n2})
                else:
                    data[d] = [{"type": "btw", "n1": n1, "n2": n2}]

                # populate the reverse lookup
                if n1 in rdata:
                    rdata[n1].append({"type": "btw", "end": n2, "mid": d})
                else:
                    rdata[n1] = [{"type": "btw", "end": n2, "mid": d}]
                if n2 in rdata:
                    rdata[n2].append({"type": "btw", "end": n1, "mid": d})
                else:
                    rdata[n2] = [{"type": "btw", "end": n1, "mid": d}]

    # The part below does nothing - I had hopes, but it didn't help

    # Augment data... how?
    # - We have relative instructions (e.g. A is (+10,+20) from B) that we also find
    #      in betwen node pairs (e.g. C is between A and B)
    # - Therefore, in example, C is +5,+10 from B, and C is -5,-10 from A

    # look through all betweens and for each see if there's a relative relation
    # - if so add the relation type

    # For each item in dict
    for s in data:
        # look at each relation, search for "btw" type
        for rel in data[s]:
            if rel["type"] == "btw":
                n1 = rel["n1"]
                n2 = rel["n2"]

                print("Checking", s, "relation between", n1, n2)

                # for each item in dict
                for s2 in data:
                    # look at each relation, search for "rltv" type
                    for rel2 in data[s2]:
                        if rel2["type"] == "rltv":

                            # look if the between nodes match the relative nodes
                            if (s2 == n1 and rel2["dep"] == n2) or (
                                s2 == n2 and rel2["dep"] == n1
                            ):
                                exit("Matching 'btw'-'rltv'!")
                                # append new data relations to s
                                data[s].append(
                                    {
                                        "type": "rltv",
                                        "dyx": (
                                            int(rel2["dyx"][0] / 2),
                                            int(rel2["dyx"][1] / 2),
                                        ),
                                        "dep": rel2["dep"],
                                    }
                                )
                                data[s].append(
                                    {
                                        "type": "rltv",
                                        "dyx": (-int(y), -int(x)),
                                        "dep": s2,
                                    }
                                )
                                rdata[rel2["dep"]].append(
                                    {
                                        "type": "rltv",
                                        "dyx": (
                                            -int(rel2["dyx"][0] / 2),
                                            -int(rel2["dyx"][1] / 2),
                                        ),
                                        "dep": s,
                                    }
                                )
                                rdata[s2].append(
                                    {
                                        "type": "rltv",
                                        "dyx": (int(y), int(x)),
                                        "dep": s,
                                    }
                                )
                                exit("FOUND ONE")

    print("Data keys count:", len(data))


@functools.cache
def find(cache, s):
    """Map locations."""

    if s not in data:
        cmc.cprint("yellow", "Finding " + s + " is not possible. It has no key.")
        return None

    print("Finding", s, data[s])

    if s not in data:
        cmc.cprint("orange", s + " is not in data")
        return None

    retval = None

    # each item in data may have multiple relations to other nodes
    for rel in data[s]:
        cmc.cprint("blue", "Parsing relation " + str(rel))
        rtype = rel["type"]
        if rtype == "loc":
            cmc.cprint("green", "-found " + s + " absoute location")
            retval = rel["yx"]

        if rtype == "rltv":
            syx = rel["dyx"]
            dep = rel["dep"]
            depyx = find(cache, dep)
            if depyx is None:
                cmc.cprint("yellow", rel["dep"] + " is None")
            else:
                cmc.cprint("green", "-found " + s + " relative location")
                retval = (depyx[0] + syx[0], depyx[1] + syx[1])

        if rtype == "btw":
            n1yx = find(cache, rel["n1"])
            n2yx = find(cache, rel["n2"])
            if n1yx is None:
                cmc.cprint("yellow", rel["n1"] + " is None")
            if n2yx is None:
                cmc.cprint("yellow", rel["n2"] + " is None")
            if n1yx is not None and n2yx is not None:
                cmc.cprint("green", "-found " + s + " between location")
                retval = (int((n1yx[0] + n2yx[0]) / 2), int((n1yx[1] + n2yx[1]) / 2))

    if retval is None:
        cmc.cprint("red", "Node " + s + " coords not found.")

    return retval


def seek(s):
    """Seek backwards to node with known location."""

    # return location if we know it
    found = find("p2", s)
    if found is not None:
        return found

    if s not in rdata:
        cmc.cprint("yellow", "Seeking " + s + " is not possible. It has no key.")
        return None

    print("Seeking", s, rdata[s])

    # otherwise seek across all backwards relations
    for rel in rdata[s]:
        rtype = rel["type"]

        if rtype == "rltv":
            syx = rel["dyx"]
            dep = rel["dep"]
            depyx = seek(dep)
            if depyx is None:
                cmc.cprint("yellow", rel["dep"] + " is None")
            else:
                cmc.cprint("blue", "-found " + s + " relative location")
                return (depyx[0] + syx[0], depyx[1] + syx[1])

        if rtype == "btw":
            nend = seek(rel["end"])
            nmid = seek(rel["mid"])
            if nend is None:
                cmc.cprint("yellow", rel["end"] + " is None")
            if nmid is None:
                cmc.cprint("yellow", rel["mid"] + " is None")
            if nend is not None and nmid is not None:
                cmc.cprint("blue", "-found " + s + " between location")
                return (int((nmid[0] + nend[0])), int((nmid[1] + nend[1])))


def tests():
    """Run some tests."""
    loadInput("input0")

    assert find("test", "SHOVEL") == (10185, 13797)
    print("All tests passed!")


def part1():
    """Solves and prints part1 answer."""
    print("\n#### Part 1 ####")
    answer = find("p1", "SHOVEL")
    print("===> Part 1 answer is:", answer)


def part2():
    """Solves and prints part2 answer."""

    print("\n#### Part 2 ####")
    answer = seek("X")
    print("===> Part 2 answer is:", answer)


if __name__ == "__main__":
    tests()

    loadInput("input")
    part1()
    part2()
