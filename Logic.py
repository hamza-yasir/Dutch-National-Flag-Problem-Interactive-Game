"""
Dutch National Flag - Game Logic
All algorithm implementations, game state, and validation.
"""

import random
import copy


# ─── Constants ────────────────────────────────────────────────────────────────

N = 12
COLORS = ['R', 'W', 'B']
COLOR_ORDER = {'R': 0, 'W': 1, 'B': 2}


# ─── Game State ───────────────────────────────────────────────────────────────

class GameState:
    def __init__(self):
        self.seed = None
        self.base_array = []
        self.arr = []
        self.moves = 0
        self.selected = None
        self.generate_new()

    def generate_new(self):
        self.seed = random.randint(1, 999999)
        random.seed(self.seed)
        self.base_array = [random.choice(COLORS) for _ in range(N)]
        self.reset()

    def reset(self):
        self.arr = copy.deepcopy(self.base_array)
        self.moves = 0
        self.selected = None

    def swap(self, i, j):
        if i != j:
            self.arr[i], self.arr[j] = self.arr[j], self.arr[i]
            self.moves += 1

    def is_solved(self):
        i = 0
        while i < len(self.arr) and self.arr[i] == 'R':
            i += 1
        while i < len(self.arr) and self.arr[i] == 'W':
            i += 1
        while i < len(self.arr) and self.arr[i] == 'B':
            i += 1
        return i == len(self.arr)

    def optimal_moves(self):
        return calculate_greedy_steps(copy.deepcopy(self.base_array))

    def efficiency(self):
        opt = self.optimal_moves()
        if self.moves == 0:
            return 100
        return min(100, int((opt / self.moves) * 100))


# ─── Algorithm: Greedy (Three-Pointer) ───────────────────────────────────────

class GreedySolver:
    def __init__(self, arr):
        self.arr = copy.deepcopy(arr)
        self.low = 0
        self.mid = 0
        self.high = len(arr) - 1
        self.steps = 0
        self.done = False
        self.pointers = {'low': 0, 'mid': 0, 'high': len(arr) - 1}

    def step(self):
        if self.mid > self.high:
            self.done = True
            return False

        if self.arr[self.mid] == 'R':
            self.arr[self.low], self.arr[self.mid] = self.arr[self.mid], self.arr[self.low]
            self.low += 1
            self.mid += 1
        elif self.arr[self.mid] == 'W':
            self.mid += 1
        else:
            self.arr[self.mid], self.arr[self.high] = self.arr[self.high], self.arr[self.mid]
            self.high -= 1

        self.steps += 1
        self.pointers = {'low': self.low, 'mid': self.mid, 'high': self.high}

        if self.mid > self.high:
            self.done = True

        return True


# ─── Algorithm: Brute Force (Bubble Sort style) ───────────────────────────────

class BruteForceSolver:
    def __init__(self, arr):
        self.arr = copy.deepcopy(arr)
        self.i = 0
        self.j = 0
        self.n = len(arr)
        self.steps = 0
        self.done = False

    def step(self):
        while self.i < self.n:
            if self.j >= self.n - 1:
                self.j = 0
                self.i += 1
                continue

            if COLOR_ORDER[self.arr[self.j]] > COLOR_ORDER[self.arr[self.j + 1]]:
                self.arr[self.j], self.arr[self.j + 1] = self.arr[self.j + 1], self.arr[self.j]

            self.j += 1
            self.steps += 1
            return True

        self.done = True
        return False


# ─── Algorithm: Divide & Conquer ─────────────────────────────────────────────

class DivideConquerSolver:
    def __init__(self, arr):
        self.arr = copy.deepcopy(arr)
        self.moves = []
        self.index = 0
        self.steps = 0
        self.done = False
        self._collect_moves(copy.deepcopy(arr), 0, len(arr) - 1)

    def _collect_moves(self, a, left, right):
        if left >= right:
            return
        mid = (left + right) // 2
        self._collect_moves(a, left, mid)
        self._collect_moves(a, mid + 1, right)

        i = left
        l = left
        while i <= right:
            if a[i] == 'R':
                a[i], a[l] = a[l], a[i]
                self.moves.append((i, l))
                l += 1
            i += 1

        i = l
        while i <= right:
            if a[i] == 'W':
                a[i], a[l] = a[l], a[i]
                self.moves.append((i, l))
                l += 1
            i += 1

    def step(self):
        if self.index >= len(self.moves):
            self.done = True
            return False

        i, j = self.moves[self.index]
        self.arr[i], self.arr[j] = self.arr[j], self.arr[i]
        self.index += 1
        self.steps += 1

        if self.index >= len(self.moves):
            self.done = True

        return True


# ─── Helpers ──────────────────────────────────────────────────────────────────

def calculate_greedy_steps(a):
    low, mid, high = 0, 0, len(a) - 1
    steps = 0
    while mid <= high:
        if a[mid] == 'R':
            a[low], a[mid] = a[mid], a[low]
            low += 1
            mid += 1
        elif a[mid] == 'W':
            mid += 1
        else:
            a[mid], a[high] = a[high], a[mid]
            high -= 1
        steps += 1
    return steps


ALGO_INFO = {
    "Greedy": {
        "time": "Θ(n)",
        "space": "O(1)",
        "desc": "Three-pointer single pass. Optimal approach."
    },
    "Brute Force": {
        "time": "O(n²)",
        "space": "O(1)",
        "desc": "Bubble sort style. Many unnecessary swaps."
    },
    "Divide & Conquer": {
        "time": "Θ(n log n)",
        "space": "O(log n)",
        "desc": "Recursive halving then merge. More overhead."
    }
}