import sys, os, glob
sys.setrecursionlimit(10000)

def solve_one(U, masks):
    full = (1 << U) - 1
    # dedup, drop empty
    masks = list({m for m in masks if m})
    union = 0
    for m in masks:
        union |= m
    if union != full:
        return -1
    # drop dominated masks (subset of another)
    masks.sort(key=lambda m: -bin(m).count('1'))
    kept = []
    for m in masks:
        dominated = False
        for k in kept:
            if m & ~k == 0:
                dominated = True
                break
        if not dominated:
            kept.append(m)
    masks = kept
    # essential-ish greedy upper bound, several tie-breaks
    def greedy(order):
        uncovered = full
        cnt = 0
        while uncovered:
            best_m = 0
            best_gain = -1
            for m in order:
                g = bin(m & uncovered).count('1')
                if g > best_gain:
                    best_gain = g
                    best_m = m
            uncovered &= ~best_m
            cnt += 1
        return cnt
    best = greedy(masks)
    best = min(best, greedy(masks[::-1]))
    if best <= 1:
        return best
    # element -> masks covering it
    elem_masks = [[] for _ in range(U)]
    for m in masks:
        mm = m
        while mm:
            lsb = mm & -mm
            e = lsb.bit_length() - 1
            elem_masks[e].append(m)
            mm ^= lsb
    # For packing lower bound: conflict[e] = union of masks covering e
    conflict = [0] * U
    for e in range(U):
        c = 0
        for m in elem_masks[e]:
            c |= m
        conflict[e] = c
    max_size = max(bin(m).count('1') for m in masks)
    seen = {}

    def lower_bound(uncovered):
        # ceil(popcount / max_size)
        pc = bin(uncovered).count('1')
        lb = (pc + max_size - 1) // max_size
        # packing: greedily pick elements no single mask covers two of
        rest = uncovered
        pack = 0
        while rest:
            lsb = rest & -rest
            e = lsb.bit_length() - 1
            pack += 1
            rest &= ~conflict[e]
        if pack > lb:
            lb = pack
        return lb

    def dfs(uncovered, depth):
        nonlocal best
        if uncovered == 0:
            if depth < best:
                best = depth
            return
        if depth + lower_bound(uncovered) >= best:
            return
        prev = seen.get(uncovered)
        if prev is not None and prev <= depth:
            return
        seen[uncovered] = depth
        # choose uncovered element with fewest covering masks
        rest = uncovered
        chosen = None
        chosen_count = 10 ** 9
        while rest:
            lsb = rest & -rest
            e = lsb.bit_length() - 1
            c = len(elem_masks[e])
            if c < chosen_count:
                chosen_count = c
                chosen = e
                if c <= 2:
                    break
            rest ^= lsb
        cands = sorted(elem_masks[chosen],
                       key=lambda m: -bin(m & uncovered).count('1'))
        for m in cands:
            dfs(uncovered & ~m, depth + 1)

    dfs(full, 0)
    return best

def main():
    inp = sorted(glob.glob('/input/*.in'))
    raw = open(inp[0],'rb').read() if inp else sys.stdin.buffer.read()
    data = list(map(int, raw.split()))
    if not data:
        return
    it = iter(data)
    t = next(it)
    out = []
    for _ in range(t):
        try:
            U = next(it); M = next(it)
        except StopIteration:
            break
        masks = []
        for _ in range(M):
            k = next(it)
            mask = 0
            for _ in range(k):
                mask |= 1 << next(it)
            masks.append(mask)
        out.append(str(solve_one(U, masks)))
    text = "\n".join(out) + ("\n" if out else "")
    if inp:
        os.makedirs('/output', exist_ok=True)
        open('/output/' + os.path.basename(inp[0])[:-3] + '.out', 'w').write(text)
    else:
        sys.stdout.write(text)

if __name__ == "__main__":
    main()
