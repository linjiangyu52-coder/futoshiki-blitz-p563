# Futoshiki Blitz solver -- "every deduction keeps its receipt".
#
# Domains are bitmasks mutated in place; each narrowing is pushed onto a
# trail stack, so backtracking is popping receipts and restoring bits --
# no domain copying anywhere in the search.
#
# Deductions, all recorded the same way:
#   * an assigned value leaves every row/column peer;
#   * a < b caps a below b's maximum and floors b above a's minimum
#     (seeded once by longest inequality chains: a cell with a chain of
#     L cells below it can be no smaller than L+1, and dually above);
#   * a value with only one home left in a row or column moves in
#     (hidden single), checked whenever the queue drains.
# Branching is MRV -- smallest domain above one, values ascending.
# Reads a batch from stdin, or /input/*.in -> /output/*.out when present.

import os
import sys
from collections import deque


class Solver:
    def __init__(self, n, grid, less):
        self.n = n
        self.full = (1 << n) - 1
        self.dom = [self.full] * (n * n)
        self.units = []
        for r in range(n):
            self.units.append([r * n + c for c in range(n)])
        for c in range(n):
            self.units.append([r * n + c for r in range(n)])
        self.peers = [[] for _ in range(n * n)]
        for unit in self.units:
            for i in unit:
                self.peers[i].extend(j for j in unit if j != i)
        self.less = [[] for _ in range(n * n)]     # cells greater than i
        self.greater = [[] for _ in range(n * n)]  # cells smaller than i
        for r1, c1, r2, c2 in less:
            a, b = r1 * n + c1, r2 * n + c2
            self.less[a].append(b)
            self.greater[b].append(a)
        self.trail = []
        self.queue = deque()
        self.inqueue = bytearray(n * n)
        self._seed_chain_bounds()
        for r in range(n):
            for c in range(n):
                if grid[r][c]:
                    self._restrict(r * n + c, 1 << (grid[r][c] - 1))

    def _seed_chain_bounds(self):
        """Longest chain below/above each cell bounds its value directly."""
        n = self.n
        below = [0] * (n * n)  # longest chain of smaller cells under i
        above = [0] * (n * n)  # longest chain of greater cells over i
        # Relax to a fixed point; chains are at most n-1 long in any
        # solvable puzzle, so n passes always suffice.
        for _ in range(n):
            changed = False
            for i in range(n * n):
                for j in self.less[i]:  # i < j
                    if below[j] < below[i] + 1:
                        below[j] = below[i] + 1
                        changed = True
                    if above[i] < above[j] + 1:
                        above[i] = above[j] + 1
                        changed = True
            if not changed:
                break
        for i in range(n * n):
            lo, hi = below[i] + 1, n - above[i]
            if lo > 1 or hi < n:
                mask = ((1 << hi) - 1) ^ ((1 << (lo - 1)) - 1)
                self._restrict(i, mask)

    def _restrict(self, i, mask):
        """Intersect domain i with mask, leaving a receipt on the trail."""
        new = self.dom[i] & mask
        if new == self.dom[i]:
            return True
        if new == 0:
            return False
        self.trail.append((i, self.dom[i]))
        self.dom[i] = new
        if not self.inqueue[i]:
            self.inqueue[i] = 1
            self.queue.append(i)
        return True

    def _propagate(self):
        while True:
            while self.queue:
                i = self.queue.popleft()
                self.inqueue[i] = 0
                d = self.dom[i]
                if d & (d - 1) == 0:  # assigned: peers lose the value
                    keep = self.full ^ d
                    for p in self.peers[i]:
                        if self.dom[p] & d and not self._restrict(p, keep):
                            return False
                lo = (d & -d).bit_length()  # smallest value still open
                hi = d.bit_length()         # largest value still open
                above = self.full ^ ((1 << lo) - 1)  # values > lo
                for j in self.less[i]:
                    if not self._restrict(j, above):
                        return False
                below = (1 << (hi - 1)) - 1           # values < hi
                for k in self.greater[i]:
                    if not self._restrict(k, below):
                        return False
            if not self._hidden_singles():
                return False
            if not self.queue:
                return True

    def _hidden_singles(self):
        """A value with one home left in a unit is assigned there."""
        for unit in self.units:
            placed = 0
            for i in unit:
                d = self.dom[i]
                if d & (d - 1) == 0:
                    placed |= d
            for v in range(self.n):
                bit = 1 << v
                if placed & bit:
                    continue
                home, homes = -1, 0
                for i in unit:
                    if self.dom[i] & bit:
                        home, homes = i, homes + 1
                        if homes > 1:
                            break
                if homes == 0:
                    return False
                if homes == 1 and not self._restrict(home, bit):
                    return False
        return True

    def _undo(self, mark):
        while len(self.trail) > mark:
            i, old = self.trail.pop()
            self.dom[i] = old
        self.queue.clear()
        self.inqueue = bytearray(self.n * self.n)

    def solve(self):
        if not self._propagate():
            return None
        return self._search()

    def _search(self):
        best, best_size = -1, self.n + 1
        for i, d in enumerate(self.dom):
            size = d.bit_count()
            if 1 < size < best_size:
                best, best_size = i, size
                if size == 2:
                    break
        if best < 0:
            n = self.n
            return [[self.dom[r * n + c].bit_length() for c in range(n)]
                    for r in range(n)]
        mark = len(self.trail)
        d = self.dom[best]
        while d:
            bit = d & -d
            d ^= bit
            if self._restrict(best, bit) and self._propagate():
                got = self._search()
                if got is not None:
                    return got
            self._undo(mark)
        return None


def solve_batch(nums):
    it = iter(nums)
    t = next(it, 0)
    lines = []
    for _ in range(t):
        n, k = next(it), next(it)
        grid = [[next(it) for _ in range(n)] for _ in range(n)]
        less = [(next(it), next(it), next(it), next(it)) for _ in range(k)]
        for row in Solver(n, grid, less).solve():
            lines.append(" ".join(map(str, row)))
    return "\n".join(lines) + ("\n" if lines else "")


def main():
    if os.path.isdir("/input"):
        files = sorted(f for f in os.listdir("/input") if f.endswith(".in"))
        if files:
            os.makedirs("/output", exist_ok=True)
            for f in files:
                with open(os.path.join("/input", f)) as fh:
                    nums = list(map(int, fh.read().split()))
                with open(os.path.join("/output", f[:-3] + ".out"), "w") as fh:
                    fh.write(solve_batch(nums))
            return
    nums = list(map(int, sys.stdin.read().split()))
    if nums:
        sys.stdout.write(solve_batch(nums))


if __name__ == "__main__":
    main()
