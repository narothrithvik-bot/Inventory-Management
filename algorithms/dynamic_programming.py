"""0/1 Knapsack using the classic DP table + backtracking reconstruction."""
import time
from algorithms.greedy import _summary


def zero_one_knapsack(products, capacity, scale=10):
    """Weights are scaled (x10 -> 0.1 kg precision) so the DP table can use integer columns."""
    start = time.perf_counter()
    n, W = len(products), int(capacity * scale)
    w = [int(round(p["Weight"] * scale)) for p in products]
    v = [p["Profit"] for p in products]
    dp = [[0.0] * (W + 1) for _ in range(n + 1)]      # dp[i][c]: best profit, first i items, capacity c
    for i in range(1, n + 1):
        for c in range(W + 1):
            dp[i][c] = dp[i - 1][c]                                   # skip item i
            if w[i - 1] <= c:                                         # or take it if it fits
                dp[i][c] = max(dp[i][c], dp[i - 1][c - w[i - 1]] + v[i - 1])
    selected, c = [], W                                # backtrack to recover chosen items
    for i in range(n, 0, -1):
        if dp[i][c] != dp[i - 1][c]:
            p = products[i - 1]
            selected.append({"ID": p["ID"], "Name": p["Name"], "Fraction": 1.0,
                             "Weight": p["Weight"], "Profit": p["Profit"]})
            c -= w[i - 1]
    selected.reverse()
    return _summary("Dynamic Programming (0/1)", selected, capacity, start)
