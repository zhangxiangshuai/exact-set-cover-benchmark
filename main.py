#!/usr/bin/env python3
"""Exact minimum set cover.

Input format: T, then per test case: U M, followed by M lines each
"k i1 i2 ... ik" giving the elements (0-based) of one subset.
Output: minimum number of subsets covering {0..U-1}, or -1 if
impossible, one answer per line.

Reads /input/*.in (writing /output/<name>.out for each) when such
files exist, otherwise reads stdin and writes stdout.

Method: branch-and-bound. A greedy cover gives the initial upper
bound; a packing bound (a set of uncovered elements no two of which
share a subset, so each needs a distinct subset) plus a size bound
give lower bounds for pruning. Branching picks the uncovered element
covered by the fewest subsets and tries each of those subsets.
"""
import glob
import os
import sys

sys.setrecursionlimit(1000000)


def popcount(x):
    return x.bit_count()


def greedy_cover(uncovered, masks):
    """Greedy set cover of `uncovered`; returns count or None."""
    count = 0
    while uncovered:
        best_mask, best_gain = 0, 0
        for mask in masks:
            gain = popcount(mask & uncovered)
            if gain > best_gain:
                best_mask, best_gain = mask, gain
        if best_gain == 0:
            return None
        uncovered &= ~best_mask
        count += 1
    return count


def solve_case(universe_size, raw_masks):
    if universe_size == 0:
        return 0
    full = (1 << universe_size) - 1

    # Drop empty/duplicate subsets and any subset dominated by another
    # (a dominated subset can always be swapped for its dominator).
    masks = sorted({m & full for m in raw_masks if m & full},
                   key=popcount, reverse=True)
    kept = []
    for mask in masks:
        if not any(mask | other == other for other in kept):
            kept.append(mask)
    masks = kept

    union = 0
    for mask in masks:
        union |= mask
    if union != full:
        return -1

    # Subsets covering each element, and each element's neighbourhood
    # (union of subsets containing it) for the packing bound.
    covering = [[] for _ in range(universe_size)]
    neighbourhood = [0] * universe_size
    for idx, mask in enumerate(masks):
        m = mask
        while m:
            bit = m & -m
            elem = bit.bit_length() - 1
            covering[elem].append(idx)
            neighbourhood[elem] |= mask
            m ^= bit

    best = greedy_cover(full, masks)
    if best is None:  # cannot happen after the union check
        return -1

    # Tighten the upper bound with multi-start randomised greedy runs
    # (deterministic xorshift PRNG, so results are reproducible). A
    # better incumbent prunes the search tree hard, and often the
    # randomised greedy already finds the optimum.
    state = 0x9E3779B9

    def rand():
        nonlocal state
        state ^= (state << 13) & 0xFFFFFFFF
        state ^= state >> 17
        state ^= (state << 5) & 0xFFFFFFFF
        return state / 4294967296.0

    trials = 300 if len(masks) <= 200 else 40
    for _ in range(trials):
        if best <= 1:
            break
        uncovered, count = full, 0
        while uncovered and count + 1 < best:
            pick, pick_score = 0, -1.0
            for mask in masks:
                gain = popcount(mask & uncovered)
                if gain:
                    score = gain * (0.65 + 0.7 * rand())
                    if score > pick_score:
                        pick, pick_score = mask, score
            if not pick:
                break
            uncovered &= ~pick
            count += 1
        if not uncovered and count < best:
            best = count

    # Element orders tried by the packing bound: fewest covering
    # subsets first tends to pack more elements.
    by_rarity = sorted(range(universe_size), key=lambda e: len(covering[e]))
    orders = [by_rarity, list(range(universe_size))]

    def lower_bound(uncovered):
        # Size bound: even the largest gain per subset is limited.
        max_gain = max(popcount(mask & uncovered) for mask in masks)
        bound = -(-popcount(uncovered) // max_gain)
        # Packing bound.
        for order in orders:
            remaining = uncovered
            packed = 0
            for elem in order:
                if remaining >> elem & 1:
                    packed += 1
                    remaining &= ~neighbourhood[elem]
                    if not remaining:
                        break
            if packed > bound:
                bound = packed
        return bound

    seen = {}  # uncovered mask -> fewest subsets used to reach it

    def search(uncovered, chosen):
        nonlocal best
        if not uncovered:
            if chosen < best:
                best = chosen
            return
        if chosen + lower_bound(uncovered) >= best:
            return
        if seen.get(uncovered, 1 << 30) <= chosen:
            return
        seen[uncovered] = chosen

        # Branch on the uncovered element with fewest covering subsets.
        branch_elem, branch_sets = -1, None
        rest = uncovered
        while rest:
            bit = rest & -rest
            elem = bit.bit_length() - 1
            if branch_sets is None or len(covering[elem]) < len(branch_sets):
                branch_elem, branch_sets = elem, covering[elem]
                if len(branch_sets) <= 1:
                    break
            rest ^= bit

        candidates = sorted(
            branch_sets,
            key=lambda i: popcount(masks[i] & uncovered),
            reverse=True,
        )
        for idx in candidates:
            search(uncovered & ~masks[idx], chosen + 1)

    search(full, 0)
    return best


def solve_text(text):
    nums = iter(text.split())
    try:
        cases = int(next(nums))
    except StopIteration:
        return ""
    answers = []
    for _ in range(cases):
        try:
            universe_size = int(next(nums))
            subset_count = int(next(nums))
        except StopIteration:
            break
        masks = []
        for _ in range(subset_count):
            try:
                k = int(next(nums))
            except StopIteration:
                k = 0
            mask = 0
            for _ in range(k):
                try:
                    elem = int(next(nums))
                except StopIteration:
                    break
                if 0 <= elem < universe_size:
                    mask |= 1 << elem
            masks.append(mask)
        answers.append(str(solve_case(universe_size, masks)))
    return "\n".join(answers) + ("\n" if answers else "")


def main():
    inputs = sorted(glob.glob("/input/*.in"))
    if inputs:
        os.makedirs("/output", exist_ok=True)
        for path in inputs:
            with open(path, "r", encoding="utf-8") as fh:
                result = solve_text(fh.read())
            name = os.path.splitext(os.path.basename(path))[0]
            with open(os.path.join("/output", name + ".out"), "w",
                      encoding="utf-8") as fh:
                fh.write(result)
    else:
        sys.stdout.write(solve_text(sys.stdin.read()))


if __name__ == "__main__":
    main()
